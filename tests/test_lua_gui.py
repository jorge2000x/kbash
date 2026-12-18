"""Janela dos apps Lua (``lua.qml``). Precisa do Kirigami; sem ele, é pulado."""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
pytest.importorskip("PySide6", reason="GUI exige PySide6")

from PySide6.QtCore import QCoreApplication, QMetaObject, QObject
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickItem, QQuickWindow  # noqa: F401 — registra o tipo da janela

from kbash.gui.lua_app import create_lua_engine

SCRIPT = """
estado = { ligado = false, nome = "ana", cor = "" }
function tela()
  return {
    input  { "Nome", bind = "nome" },
    toggle { "Ligado", bind = "ligado" },
    estado.ligado and text { "ligado!" },
    button { "Ligar", run = function() estado.ligado = true; log("liguei") end },
    button { "Cor", run = function() estado.cor = tostring(pick("Cor", {"azul", "verde"})) end },
    button { "Falhar", run = function() fail("deu ruim") end },
    button { "Progresso", run = function() window_start(2, "a"); window_update(1, "b") end },
    text { "cor: " .. estado.cor },
  }
end
"""


def espera(app, condicao, segundos=10.0):
    fim = time.monotonic() + segundos
    while time.monotonic() < fim:
        app.processEvents()
        if condicao():
            return
        time.sleep(0.01)
    raise AssertionError("condição não aconteceu a tempo")


@pytest.fixture
def janela(tmp_path: Path):
    script = tmp_path / "app.lua"
    script.write_text(SCRIPT, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication; rode este arquivo sozinho")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
    yield app, engine.rootObjects()[0], bridge
    bridge.shutdown()
    engine.deleteLater()


def linhas(bridge) -> dict[str, str]:
    model = bridge.widgets
    nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
    return {
        model.data(model.index(i), nomes["key"]): model.data(model.index(i), nomes["label"])
        for i in range(model.rowCount())
    }


def achar(item: QQuickItem, nome: str) -> QQuickItem | None:
    """Os delegates do Repeater são filhos visuais, não filhos de QObject."""
    if item.objectName() == nome:
        return item
    for filho in item.childItems():
        achado = achar(filho, nome)
        if achado is not None:
            return achado
    return None


def por_nome(janela, nome: str) -> QObject:
    tela = janela.findChild(QObject, "tela")  # evita o cabeçalho (Kirigami.Icon não é navegável pelo Python)
    assert tela is not None
    achado = achar(tela, nome)
    assert achado is not None, nome
    return achado


def controle(campo: QQuickItem, propriedade: str) -> list[QQuickItem]:
    achados = []
    for filho in campo.childItems():
        if filho.isVisible() and filho.metaObject().indexOfProperty(propriedade) >= 0:
            achados.append(filho)
        achados += controle(filho, propriedade)
    return achados


def test_botao_muda_o_estado_e_o_controle_acompanha(janela):
    app, win, bridge = janela
    chave = por_nome(win, "field:bool:ligado")
    interruptor = controle(chave, "checked")[0]
    assert interruptor.property("checked") is False
    QMetaObject.invokeMethod(por_nome(win, "button:Ligar"), "clicked")
    espera(app, lambda: "paragraph:ligado!" in linhas(bridge) and not bridge.busy)
    assert interruptor.property("checked") is True
    assert bridge.output == "liguei"


def test_redesenho_mantem_o_campo_e_o_foco(janela):
    app, win, bridge = janela
    campo = controle(por_nome(win, "field:string:nome"), "cursorPosition")[0]
    campo.forceActiveFocus()
    campo.setProperty("text", "bia")
    bridge.setOption("string:nome", "bia")
    bridge.setOption("bool:ligado", "1")
    espera(app, lambda: "paragraph:ligado!" in linhas(bridge))
    assert controle(por_nome(win, "field:string:nome"), "cursorPosition")[0] == campo
    assert campo.hasActiveFocus()
    assert campo.property("text") == "bia"


def test_dialogo_responde_ao_script(janela):
    app, _, bridge = janela
    pedidos: list[str] = []
    bridge.promptRequested.connect(lambda ident, *resto: pedidos.append(ident))
    bridge.click("button:Cor")
    espera(app, lambda: pedidos)
    assert bridge.busy
    bridge.answer(pedidos[0], "verde")
    espera(app, lambda: not bridge.busy)
    assert "cor: verde" in linhas(bridge).values()


def test_erro_do_script_aparece_na_tela(janela):
    app, _, bridge = janela
    bridge.click("button:Falhar")
    espera(app, lambda: not bridge.busy and bridge.errorText)
    assert "deu ruim" in bridge.errorText
    bridge.click("button:Ligar")
    espera(app, lambda: not bridge.busy and not bridge.errorText)


def test_janela_de_progresso_fecha_quando_o_script_termina(janela):
    app, _, bridge = janela
    vistos: list[bool] = []
    bridge.progressWinVisibleChanged.connect(lambda: vistos.append(bridge.progressWinVisible))
    bridge.click("button:Progresso")
    espera(app, lambda: not bridge.busy and len(vistos) == 2)
    assert vistos == [True, False]


# --- Novos widgets visuais ---

SCRIPT_VISUAIS = """
function tela()
  return {
    alert { "Atenção!", tone = "warning", title = "Aviso" },
    status { "Serviço", value = "ativo", tone = "positive" },
    summary { { "Perfil", "Recommended" }, { "Backup", "Sim" } },
    code { "comando --flag", title = "Comando" },
  }
end
"""


def test_widgets_visuais_renderizam(tmp_path: Path):
    script = tmp_path / "visuais.lua"
    script.write_text(SCRIPT_VISUAIS, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        assert bridge.widgets.rowCount() == 4
        # Verifica que os widgets visuais estão presentes
        model = bridge.widgets
        nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
        tipos = [model.data(model.index(i), nomes["type"]) for i in range(model.rowCount())]
        assert "alert" in tipos
        assert "status" in tipos
        assert "summary" in tipos
        assert "code" in tipos
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_FOOTER = """
function tela()
  return {
    input { "Nome", bind = "nome" },
    footer_button { "Cancelar", tone = "default", run = function() log("cancelou") end },
    footer_button { "Salvar", tone = "primary", run = function() log("salvou") end },
  }
end
"""


def test_footer_button_renderiza_no_rodape(tmp_path: Path):
    script = tmp_path / "footer.lua"
    script.write_text(SCRIPT_FOOTER, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.footerWidgets.rowCount() > 0 and not bridge.busy)
        assert bridge.footerWidgets.rowCount() == 2
        # Verifica que os botões de footer estão no model separado
        model = bridge.footerWidgets
        nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
        labels = [model.data(model.index(i), nomes["label"]) for i in range(model.rowCount())]
        assert "Cancelar" in labels
        assert "Salvar" in labels
        # A tela principal não deve ter os footer buttons
        assert bridge.widgets.rowCount() == 1
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_SLIDER = """
estado = { volume = 50 }
function tela()
  return {
    slider { "Volume", bind = "volume", min = 0, max = 100, step = 10 },
  }
end
"""


def test_slider_renderiza_e_atualiza(tmp_path: Path):
    script = tmp_path / "slider.lua"
    script.write_text(SCRIPT_SLIDER, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        assert bridge.widgets.rowCount() == 1
        # Simula mudança de valor via bridge
        bridge.setOption("slider:volume", "70")
        espera(app, lambda: not bridge.busy)
        # Verifica que o valor foi atualizado no model
        model = bridge.widgets
        nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
        valor = model.data(model.index(0), nomes["value"])
        assert valor == "70"
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_TEXTAREA = """
estado = { descr = "" }
function tela()
  return {
    input_text { "Descrição", bind = "descr" },
  }
end
"""


def test_input_text_multilinha_renderiza(tmp_path: Path):
    script = tmp_path / "textarea.lua"
    script.write_text(SCRIPT_TEXTAREA, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        assert bridge.widgets.rowCount() == 1
        # Simula digitação
        bridge.setOption("text:descr", "linha1\nlinha2")
        espera(app, lambda: not bridge.busy)
        model = bridge.widgets
        nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
        valor = model.data(model.index(0), nomes["value"])
        assert "linha1" in valor
    finally:
        bridge.shutdown()
        engine.deleteLater()


# --- Novos widgets: tabs, table, steps ---

SCRIPT_NOVOS = """
function tela()
  return {
    tabs {
      { "Geral", widgets = { "g1", "g2" } },
      { "Avançado", widgets = { "g3" } },
    },
    table {
      columns = { "Nome", "Status" },
      rows = { { "app1", "ativo" }, { "app2", "inativo" } },
    },
    steps { "Configurar", "Revisar", "Concluir" },
  }
end
"""


def test_tabs_table_steps_renderizam(tmp_path: Path):
    script = tmp_path / "novos.lua"
    script.write_text(SCRIPT_NOVOS, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        assert bridge.widgets.rowCount() == 3
        model = bridge.widgets
        nomes = {bytes(v).decode(): k for k, v in model.roleNames().items()}
        tipos = [model.data(model.index(i), nomes["type"]) for i in range(model.rowCount())]
        assert "tabs" in tipos
        assert "table" in tipos
        assert "steps" in tipos
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_GROUPS = """
function tela()
  return {
    group { "Seção 1" },
    input { "Campo 1", bind = "c1" },
    input { "Campo 2", bind = "c2" },
    group { "Seção 2" },
    input { "Campo 3", bind = "c3" },
  }
end
"""


def test_groups_criam_cards(tmp_path: Path):
    script = tmp_path / "groups.lua"
    script.write_text(SCRIPT_GROUPS, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        # Verifica que getSections retorna 2 sections (2 groups)
        sections = bridge.getSections()
        assert len(sections) == 2
        assert sections[0]["groupLabel"] == "Seção 1"
        assert len(sections[0]["widgets"]) == 2
        assert sections[1]["groupLabel"] == "Seção 2"
        assert len(sections[1]["widgets"]) == 1
    finally:
        bridge.shutdown()
        engine.deleteLater()


# --- Testes amplos ---

SCRIPT_MENU = """
app("Meu App", "Descrição", {
  icon = "preferences-system",
  width = 800,
  height = 600,
  menu = {
    { "Sobre", run = "sobre" },
    { "Abrir logs", run = "logs" },
  },
})
function tela()
  return {
    input { "Nome", bind = "nome" },
  }
end
"""


def test_app_com_opcoes_e_menu(tmp_path: Path):
    script = tmp_path / "menu.lua"
    script.write_text(SCRIPT_MENU, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: not bridge.busy)
        assert bridge.appWidth == 800
        assert bridge.appHeight == 600
        assert bridge.scriptIcon == "preferences-system"
        assert len(bridge.appMenu) == 2
        assert bridge.appMenu[0][0] == "Sobre"
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_ASK_FORM = """
function tela()
  return {
    button { "Abrir Form", run = function()
      local r = ask_form("Preencha", {
        input { "Nome", bind = "nome" },
        input { "Email", bind = "email" },
      })
      if r then log("nome: " .. r.nome) end
    end },
  }
end
"""


def test_ask_form_dialog(tmp_path: Path):
    script = tmp_path / "askform.lua"
    script.write_text(SCRIPT_ASK_FORM, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        # Clica no botão para abrir o form
        pedidos: list = []
        bridge.promptRequested.connect(lambda req: pedidos.append(req))
        bridge.click("button:Abrir Form")
        espera(app, lambda: len(pedidos) > 0)
        # Verifica que o prompt é do tipo form
        assert pedidos[0]["kind"] == "form"
        assert len(pedidos[0]["choices"]) == 2
        # Responde com valores
        bridge.answer(pedidos[0]["id"], ["Ana", "ana@example.com"])
        espera(app, lambda: not bridge.busy)
        assert "nome: Ana" in bridge.output
    finally:
        bridge.shutdown()
        engine.deleteLater()


SCRIPT_CONFIRM_OPTS = """
function tela()
  return {
    button { "Deletar", run = function()
      local ok = confirm("Tem certeza?",
        title = "Atenção",
        accept_text = "Deletar",
        reject_text = "Cancelar",
        danger = true)
      if ok then log("deletou") end
    end },
  }
end
"""


def test_confirm_com_opcoes(tmp_path: Path):
    script = tmp_path / "confirm.lua"
    script.write_text(SCRIPT_CONFIRM_OPTS, encoding="utf-8")
    atual = QCoreApplication.instance()
    if atual is not None and not isinstance(atual, QGuiApplication):
        pytest.skip("outro teste já criou um QCoreApplication")
    try:
        app, engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        pytest.skip(str(exc))
    try:
        espera(app, lambda: bridge.widgets.rowCount() > 0 and not bridge.busy)
        pedidos: list = []
        bridge.promptRequested.connect(lambda req: pedidos.append(req))
        bridge.click("button:Deletar")
        espera(app, lambda: len(pedidos) > 0)
        req = pedidos[0]
        assert req["kind"] == "confirm"
        assert req["acceptText"] == "Deletar"
        assert req["rejectText"] == "Cancelar"
        assert req["danger"] is True
        # Responde sim
        bridge.answer(req["id"], True)
        espera(app, lambda: not bridge.busy)
        assert "deletou" in bridge.output
    finally:
        bridge.shutdown()
        engine.deleteLater()
