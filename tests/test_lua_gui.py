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
