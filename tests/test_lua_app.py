"""App Lua declarativo: a função ``tela()`` devolve a tela como tabela (sem Qt).

Invariantes:
* a tela é o retorno de ``tela()``; itens ``nil``/``false`` são ignorados, inclusive no meio;
* ``bind`` liga o widget a ``estado.<nome>`` nos dois sentidos, com o tipo do widget;
* botão roda a função e a tela seguinte reflete o estado novo;
* diálogo cancelado devolve ``nil``/``false``; ``tela()`` não pode perguntar;
* erro no script vira ``LuaAppError``, nunca derruba o app.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from kbash.core.ui import Answer, Prompt
from kbash.lua.app import LuaApp, LuaAppError
from kbash.lua.diff import apply_operations, operations

RAIZ = Path(__file__).resolve().parents[1]


class FakeUi:
    name = "fake"

    def __init__(self, *answers: Answer) -> None:
        self.answers = list(answers)
        self.prompts: list[Prompt] = []

    def ask(self, prompt: Prompt) -> Answer:
        self.prompts.append(prompt)
        return self.answers.pop(0) if self.answers else Answer.cancel()

    def notify(self, text: str, level: str = "info") -> None:
        pass

    def close(self) -> None:
        pass


def carrega(tmp_path: Path, codigo: str, *answers: Answer) -> tuple[LuaApp, list]:
    eventos: list = []
    app = LuaApp(FakeUi(*answers), lambda kind, data: eventos.append((kind, data)))
    script = tmp_path / "app.lua"
    script.write_text(codigo, encoding="utf-8")
    app.load(script)
    return app, eventos


def por_tipo(app: LuaApp, tipo: str) -> list:
    return [w for w in app.render() if w.type == tipo]


def test_titulo_e_widgets_na_ordem(tmp_path):
    app, _ = carrega(tmp_path, """
        app("Meu app", "faz coisas")
        function tela()
          return { text { "oi" }, input { "Nome", bind = "nome" }, button { "Ir", run = function() end } }
        end
    """)
    assert (app.title, app.description) == ("Meu app", "faz coisas")
    assert [(w.type, w.label) for w in app.render()] == [
        ("paragraph", "oi"), ("string", "Nome"), ("button", "Ir")]


def test_nil_e_false_no_meio_nao_cortam_a_tela(tmp_path):
    app, _ = carrega(tmp_path, """
        function tela()
          return { text { "a" }, nil, false, text { "b" }, false, text { "c" } }
        end
    """)
    assert [w.label for w in app.render()] == ["a", "b", "c"]


def test_bind_inicializa_e_atualiza_com_o_tipo_certo(tmp_path):
    app, _ = carrega(tmp_path, """
        estado = { nome = "ana" }
        function tela()
          return {
            input { "Nome", bind = "nome" },
            toggle { "Ligado", bind = "ligado" },
            input_number { "N", bind = "n", default = 3, min = 1, max = 9 },
            multi { "M", {"x", "y"}, bind = "m" },
            -- no 1º desenho os valores ainda são nil: o runtime chama tela() de novo
            text { type(estado.ligado) .. " " .. type(estado.n) .. " " .. #(estado.m or {}) },
          }
        end
    """)
    widgets = app.render()
    assert [w.value for w in widgets[:4]] == ["ana", "0", "3", ""]
    assert widgets[4].label == "boolean number 0"
    keys = [w.key for w in widgets]
    app.set_value(keys[1], "1")
    app.set_value(keys[2], "7")
    app.set_value(keys[3], "x,y")
    assert app.render()[4].label == "boolean number 2"
    assert [w.value for w in app.render()[1:4]] == ["1", "7", "x,y"]


@pytest.mark.parametrize(("tipo", "valor", "default_valido"), [
    ("input_number", "abc", "5"), ("input_date", "2026-13-01", "2026-01-01"),
    ("input_time", "25:00", "12:00")])
def test_valor_invalido_mostra_erro(tmp_path, tipo, valor, default_valido):
    script = f'function tela() return {{ {tipo} {{ "c", bind = "v", default = "{default_valido}" }} }} end'
    app, _ = carrega(tmp_path, script)
    widget = app.render()[0]
    assert widget.error == ""
    app.set_value(widget.key, valor)
    assert app.render()[0].error != ""
    # O valor inválido NÃO deve chegar ao estado (invariante do SPEC.md §3).
    assert app._state()["v"] == default_valido


def test_valor_invalido_numero_com_default_numerico_nao_altera_estado(tmp_path):
    """Para input_number com default numérico (não string), valor inválido não altera estado."""
    app, _ = carrega(tmp_path, 'function tela() return { input_number { "N", bind = "v", default = 5 } } end')
    widget = app.render()[0]
    assert widget.error == ""
    app.set_value(widget.key, "abc")
    assert app.render()[0].error != ""
    # O default era número 5; o valor inválido não deve alterar estado.
    assert app._state()["v"] == 5


def test_choices_ordena_inteiros_numericamente(tmp_path):
    """_choices com 10+ opções inteiras ordena numericamente, não lexicograficamente."""
    from kbash.lua.dialogs import _choices
    app, _ = carrega(tmp_path, "function tela() return {} end")
    # Simula uma tabela Lua com chaves 1..12
    tbl = app._runtime.table()
    for i in range(1, 13):
        tbl[i] = f"op{i}"
    result = _choices(tbl)
    assert list(result) == [f"op{i}" for i in range(1, 13)]


def test_botao_roda_e_a_tela_reflete(tmp_path):
    app, eventos = carrega(tmp_path, """
        estado = { n = 0 }
        function somar() estado.n = estado.n + 1; log("somou") end
        function tela()
          return {
            button { "Somar", run = somar },
            text { "n=" .. estado.n },
            estado.n > 0 and button { "Zerar", run = function() estado.n = 0 end },
          }
        end
    """)
    assert len(app.render()) == 2
    app.click(app.render()[0].key)
    assert [w.label for w in app.render()] == ["Somar", "n=1", "Zerar"]
    assert ("log", {"text": "somou", "level": "info"}) in eventos


def test_grupo_vira_titulo_seguido_dos_filhos(tmp_path):
    app, _ = carrega(tmp_path, """
        function tela() return { group { "Rede", text { "a" }, false, text { "b" } } } end
    """)
    assert [(w.type, w.label) for w in app.render()] == [
        ("group", "Rede"), ("paragraph", "a"), ("paragraph", "b")]


def test_chaves_unicas_mesmo_com_rotulos_iguais(tmp_path):
    app, _ = carrega(tmp_path, 'function tela() return { text { "a" }, text { "a" } } end')
    keys = [w.key for w in app.render()]
    assert len(set(keys)) == 2


def test_chave_de_campo_nao_muda_quando_outro_aparece_antes(tmp_path):
    app, _ = carrega(tmp_path, """
        function tela()
          return { toggle { "t", bind = "t" }, estado and estado.t and text { "x" },
                   input { "Nome", bind = "nome" } }
        end
    """)
    antes = por_tipo(app, "string")[0].key
    app.set_value(app.render()[0].key, "1")
    assert por_tipo(app, "string")[0].key == antes
    assert len(app.render()) == 3


def test_dialogos_e_cancelamento(tmp_path):
    app, _ = carrega(tmp_path, """
        estado = {}
        function ir()
          estado.a = tostring(confirm("ok?"))
          estado.b = tostring(ask("nome"))
          estado.c = tostring(confirm("de novo?"))
        end
        function tela()
          local s = tostring(estado.a) .. tostring(estado.b) .. tostring(estado.c)
          return { button { "Ir", run = ir }, text { s } }
        end
    """, Answer.ok(True), Answer.ok("zé"))
    app.click(app.render()[0].key)
    assert app.render()[1].label == "truezéfalse"


def test_tela_nao_pode_perguntar(tmp_path):
    app, _ = carrega(tmp_path, 'function tela() confirm("x"); return {} end')
    with pytest.raises(LuaAppError, match="tela"):
        app.render()


def test_erro_no_botao_vira_excecao_e_o_app_continua(tmp_path):
    app, _ = carrega(tmp_path, """
        function tela() return { button { "Ir", run = function() fail("deu ruim") end } } end
    """)
    with pytest.raises(LuaAppError, match="deu ruim"):
        app.click(app.render()[0].key)
    assert app.render()[0].label == "Ir"


@pytest.mark.parametrize("codigo", ["isto não é lua", "x = 1"])
def test_script_invalido(tmp_path, codigo):
    with pytest.raises(LuaAppError):
        carrega(tmp_path, codigo)


def test_os_exit_nao_derruba_o_programa(tmp_path):
    with pytest.raises(LuaAppError, match=r"os\.exit"):
        carrega(tmp_path, "os.exit(1)")


def test_progresso_cancelado_interrompe(tmp_path):
    app, _ = carrega(tmp_path, """
        function tela() return { button { "Ir", run = function() window_start(2, "a") end } } end
    """)
    app.cancel()
    with pytest.raises(LuaAppError, match="cancelado"):
        app.click(app.render()[0].key)


@pytest.mark.parametrize("nome", sorted(p.name for p in (RAIZ / "examples").glob("*.lua")))
def test_exemplos_carregam_e_desenham(nome):
    app = LuaApp(FakeUi(), lambda kind, data: None)
    app.load(RAIZ / "examples" / nome)
    assert app.render()


def test_ciclo_em_tabela_lua_detectado(tmp_path):
    """Tabela autorreferente em tela() lança LuaAppError (depth limit)."""
    app, _ = carrega(tmp_path, """
        function tela()
          local t = {}
          t[1] = t  -- autorreferência
          return t
        end
    """)
    with pytest.raises(LuaAppError, match="profundidade"):
        app.render()


def test_bind_vazio_lanca_erro(tmp_path):
    """Campo com bind = '' ou bind só espaços lança LuaAppError."""
    app, _ = carrega(tmp_path, 'function tela() return { input { "Nome", bind = "" } } end')
    with pytest.raises(LuaAppError, match="bind"):
        app.render()


def test_slider_invalido_mostra_erro_e_nao_altera_estado(tmp_path):
    """Slider com valor inválido não altera estado."""
    script = 'function tela() return { slider { "V", bind = "v", min = 0, max = 100, default = 50 } } end'
    app, _ = carrega(tmp_path, script)
    widget = app.render()[0]
    assert widget.error == ""
    app.set_value(widget.key, "abc")
    assert app.render()[0].error != ""
    assert app._state()["v"] == 50


chaves = st.lists(st.text(alphabet="abcdef", min_size=1, max_size=2), unique=True, max_size=12)


@given(chaves, chaves)
def test_operacoes_transformam_a_lista_antiga_na_nova(antiga, nova):
    assert apply_operations(antiga, nova, operations(antiga, nova)) == nova


@given(chaves)
def test_lista_igual_so_atualiza(lista):
    assert all(op == "update" for op, _ in operations(lista, lista))
