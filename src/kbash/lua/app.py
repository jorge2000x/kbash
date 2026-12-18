"""Carrega o script Lua e transforma o retorno de ``tela()`` em widgets.

O script roda no próprio processo, com o LuaJIT embutido no ``lupa``. Uma
instância não é reentrante: quem usa (a GUI) chama tudo de uma única thread.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from lupa.luajit21 import LuaRuntime, lua_type

from ..core.contratos import ensure, require
from ..core.errors import KbashError
from ..core.ui import Ui
from .dialogs import Dialogs
from .widgets import (
    FIELD_TYPES, INTERACTIVE_TYPES, KINDS, Widget, _text, field_error, from_field,
    initial_value, to_field,
)

Emit = Callable[[str, dict[str, Any]], None]

#: ``os.exit`` mataria a janela; ``print`` vai para o log da tela.
_PRELUDE = """
local say = ...
os.exit = function() error("os.exit não é permitido; feche a janela", 2) end
print = function(...)
  local parts = {}
  for i = 1, select("#", ...) do parts[#parts + 1] = tostring((select(i, ...))) end
  say(table.concat(parts, "\\t"))
end
"""

_WIDGET_FACTORY = """
local kind = ...
return function(t)
  if type(t) ~= "table" then t = {t} end
  t.__widget = kind
  return t
end
"""


class LuaAppError(KbashError):
    """Erro no script do usuário."""


class LuaApp:
    """Estado de um app Lua: título, ``estado`` e a função ``tela()``."""

    def __init__(self, ui: Ui, emit: Emit) -> None:
        self.ui = ui
        self.emit = emit
        self.title = ""
        self.description = ""
        self._app_icon = ""
        self._app_width = 0
        self._app_height = 0
        self._app_menu: list[tuple[str, str]] = []  # [(label, action_id), ...]
        self._menu_actions: dict[str, Any] = {}  # action_id -> função Lua
        # Event é thread-safe: a GUI pode cancelar enquanto a thread de
        # trabalho executa Lua, sem race condition em leitura/escrita.
        self._cancelled = threading.Event()
        self._rendering = False
        self._initialized = False
        self._runtime = LuaRuntime(
            unpack_returned_tuples=True, register_eval=False, register_builtins=False
        )
        self._widgets: dict[str, tuple[Any, Widget]] = {}
        self._footer_widgets: list[Widget] = []
        self._footer_tables: dict[str, Any] = {}  # key -> tabela Lua do footer_button
        self._pending: dict[str, str] = {}  # texto inválido pendente (key -> texto)
        self._dialogs = Dialogs(self)
        self._install()

    # -- carga ----------------------------------------------------------
    @require(lambda path: isinstance(path, Path), "caminho do script")
    def load(self, path: Path) -> None:
        """Executa o script uma vez; ele precisa definir ``tela()``."""
        self.title = path.stem
        try:
            self._runtime.execute(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise LuaAppError(f"não foi possível ler {path}: {exc}") from exc
        except Exception as exc:
            raise LuaAppError(str(exc)) from exc
        if lua_type(self._runtime.globals()["tela"]) != "function":
            raise LuaAppError(f"{path.name}: defina a função tela()")

    def cancel(self) -> None:
        """A próxima chamada de progresso interrompe o script."""
        self._cancelled.set()

    def resume(self) -> None:
        self._cancelled.clear()

    def check_running(self) -> None:
        if self._cancelled.is_set():
            raise LuaAppError("cancelado")

    def check_can_ask(self) -> None:
        if self._rendering:
            raise LuaAppError("tela() não pode abrir diálogos; faça isso no botão")

    # -- tela -------------------------------------------------------------
    @ensure(
        lambda result: len({widget.key for widget in result}) == len(result),
        "chaves únicas",
    )
    def render(self) -> list[Widget]:
        """Chama ``tela()`` e devolve os widgets, na ordem."""
        self._rendering = True
        self._footer_widgets = []
        self._footer_tables = {}
        try:
            self._initialized = False
            found = self._build()
            # um campo ganhou valor inicial: quem leu `estado` neste desenho viu nil
            if self._initialized:
                found = self._build()
        except LuaAppError:
            raise
        except Exception as exc:
            raise LuaAppError(str(exc)) from exc
        finally:
            self._rendering = False
        # Poda entradas pendentes de widgets que saíram da tela.
        self._pending = {k: v for k, v in self._pending.items() if k in found}
        self._widgets = found
        return [widget for _table, widget in found.values()]

    def footer_widgets(self) -> list[Widget]:
        """Widgets do rodapé da janela (tipo ``footer_button``)."""
        return list(self._footer_widgets)

    def sections(self) -> list[dict[str, Any]]:
        """Agrupa widgets em sections por group.

        Retorna lista de {"group": Widget|None, "widgets": list[Widget]}.
        Widgets antes do primeiro group ficam em uma section sem group.
        """
        sections: list[dict[str, Any]] = []
        current_group: Widget | None = None
        current_widgets: list[Widget] = []
        for widget in self.render():
            if widget.type == "group":
                if current_group is not None or current_widgets:
                    sections.append({"group": current_group, "widgets": current_widgets})
                current_group = widget
                current_widgets = []
            else:
                current_widgets.append(widget)
        if current_group is not None or current_widgets:
            sections.append({"group": current_group, "widgets": current_widgets})
        return sections

    def _build(self) -> dict[str, tuple[Any, Widget]]:
        found: dict[str, tuple[Any, Widget]] = {}
        self._walk(self._runtime.globals()["tela"](), found, 0)
        return found

    def _walk(self, tree: Any, found: dict[str, tuple[Any, Widget]], depth: int) -> None:
        if depth > 100:
            raise LuaAppError("profundidade máxima excedida em tela() (ciclo?)")
        for item in _items(tree):
            if lua_type(item) != "table":
                raise LuaAppError(f"tela(): item inesperado ({item!r})")
            if item["__widget"] is None:  # lista dentro de lista (ex.: montada num laço)
                self._walk(item, found, depth + 1)
                continue
            widget = self._widget(item, found)
            if widget.type == "footer_button":
                self._footer_widgets.append(widget)
                self._footer_tables[widget.key] = item
                continue
            if widget.type != "paragraph" or widget.label:
                found[widget.key] = (item, widget)
            if widget.type == "group":
                self._walk_children(item, found, depth + 1)

    def _walk_children(self, group: Any, found: dict[str, tuple[Any, Widget]], depth: int) -> None:
        for index in _indexes(group):
            child = group[index]
            if index > 1 and child is not False:
                self._walk(child, found, depth)

    def _widget(self, table: Any, found: dict[str, tuple[Any, Widget]]) -> Widget:
        kind = str(table["__widget"])
        label = "" if table[1] is None else _text(table[1])
        bind = table["bind"]
        key = _unique(f"{kind}:{bind if bind is not None else label}", found)
        choices = _strings(table["options"] if table["options"] is not None else table[2])
        minimum, maximum = _text(table["min"]), _text(table["max"])
        value = ""
        pending: str | None = None
        if kind in FIELD_TYPES or kind in INTERACTIVE_TYPES:
            if bind is None or not str(bind).strip():
                raise LuaAppError(f'o campo "{label}" precisa de bind = "nome" (não vazio)')
            if any("," in choice for choice in choices) and kind == "multi":
                raise LuaAppError(f'"{label}": opção de multi não pode ter vírgula')
            pending = self._pending.get(key)
            if pending is not None:
                # Valor inválido pendente: renderiza o texto digitado com erro,
                # sem ler de ``estado`` (que não foi alterado).
                value = pending
            else:
                value = to_field(kind, self._read_state(kind, str(bind), table),
                                 multiple=bool(table["multiple"]))
        # Widgets visuais (alert, status, summary, code, footer_button) — sem bind, sem value
        tone = _text(table["tone"])
        title = _text(table["title"])
        entries = ()
        if kind == "footer_button" and not tone:
            tone = "default"
        if kind == "summary":
            raw_entries = table["entries"] if table["entries"] is not None else table[2]
            if lua_type(raw_entries) == "table":
                parsed = []
                for i in _indexes(raw_entries):
                    entry = raw_entries[i]
                    if lua_type(entry) == "table":
                        k = _text(entry[1])
                        v = _text(entry[2])
                        parsed.append((k, v))
                entries = tuple(parsed)
        return Widget(
            key=key,
            type=kind,
            label=label,
            value=value,
            choices=choices if kind in ("choice", "multi") else (),
            minimum=minimum,
            maximum=maximum,
            step=_text(table["step"]),
            help=_text(table["help"]),
            filters=_strings(table["filters"]),
            multiple=bool(table["multiple"]),
            url=_text(table["url"]),
            error=field_error(kind, value, minimum, maximum),
            tone=tone,
            title=title,
            entries=entries,
            variant=_text(table["variant"]),
            icon=_text(table["icon"]),
            tooltip=_text(table["tooltip"]),
            enabled=bool(table["enabled"]) if table["enabled"] is not None else True,
            confirm=_text(table["confirm"]),
            readonly=bool(table["readonly"]) if table["readonly"] is not None else False,
            placeholder=_text(table["placeholder"]),
            style=_text(table["style"]),
            mode=_text(table["mode"]),
            tabs=_parse_tabs(table["tabs"]),
            columns=_strings(table["columns"]),
            rows=_parse_rows(table["rows"]),
            steps_list=_strings(table["steps"]),
            source=_text(table["source"]),
            indeterminate=bool(table["indeterminate"]) if table["indeterminate"] is not None else False,
            items=_parse_list_items(table["items"] if table["items"] is not None else table[2]),
            collapsed=bool(table["collapsed"]) if table["collapsed"] is not None else False,
            details=_text(table["details"]),
            action_text=_text(table["action_text"]),
        )

    # -- estado -----------------------------------------------------------
    def _state(self) -> Any:
        globals_ = self._runtime.globals()
        if lua_type(globals_["estado"]) != "table":
            globals_["estado"] = self._runtime.table()
        return globals_["estado"]

    def _read_state(self, kind: str, bind: str, table: Any) -> Any:
        state = self._state()
        current = state[bind]
        if current is None:
            default = table["default"]
            if lua_type(default) == "table":
                default = list(_strings(default))
            current = initial_value(kind, default, table["min"])
            self._initialized = self._initialized or current is not None
            self._write_state(bind, current)
            return current
        return list(_strings(current)) if lua_type(current) == "table" else current

    def _write_state(self, bind: str, value: Any) -> None:
        self._state()[bind] = self.to_lua(value)

    def to_lua(self, value: Any) -> Any:
        return self._runtime.table_from(value) if isinstance(value, (list, tuple)) else value

    # -- eventos da tela ----------------------------------------------------
    @require(lambda text: isinstance(text, str), "o campo entrega texto")
    def set_value(self, key: str, text: str) -> None:
        """O usuário mudou um campo: grava em ``estado`` e chama ``changed``, se houver.

        Valores inválidos (number/date/time) ficam pendentes (com erro) e NÃO
        chegam ao ``estado`` — o invariante do SPEC.md §3.
        """
        entry = self._widgets.get(key)
        if entry is None or entry[1].type not in FIELD_TYPES:
            return
        table, widget = entry
        bind = str(table["bind"])
        error = field_error(widget.type, text, widget.minimum, widget.maximum)
        if error:
            # Inválido: guarda o texto pendente (para renderizar o erro) e não
            # grava em ``estado`` nem chama ``changed``.
            self._pending[key] = text
            return
        # Válido: limpa o pendente, grava em ``estado`` e chama ``changed``.
        self._pending.pop(key, None)
        self._write_state(bind, from_field(widget.type, text, multiple=widget.multiple))
        state_before = self._snapshot_state()
        try:
            self._call(table["changed"])
        finally:
            self._clear_pending_on_state_change(state_before)

    @require(lambda key: isinstance(key, str), "chave do botão")
    def click(self, key: str) -> None:
        """Roda a função ``run`` do botão.

        Se o script alterar ``estado.<bind>`` externamente, limpa o pending
        desse campo para que a mudança do Lua seja visível.
        """
        entry = self._widgets.get(key)
        if entry is not None and entry[1].type == "button":
            state_before = self._snapshot_state()
            try:
                self._call(entry[0]["run"])
            finally:
                self._clear_pending_on_state_change(state_before)
            return
        # footer_button: busca na tabela de footers
        footer_table = self._footer_tables.get(key)
        if footer_table is not None:
            state_before = self._snapshot_state()
            try:
                self._call(footer_table["run"])
            finally:
                self._clear_pending_on_state_change(state_before)

    def _snapshot_state(self) -> dict:
        """Cópia rasa do estado Lua (listas convertidas para lista Python)."""
        state = self._state()
        if lua_type(state) != "table":
            return {}
        result = {}
        for k in state:
            v = state[k]
            if lua_type(v) == "table":
                result[k] = list(_strings(v))
            else:
                result[k] = v
        return result

    def _clear_pending_on_state_change(self, state_before: dict) -> None:
        """Limpa pendings whose ``bind`` mudou externamente."""
        state = self._state()
        if lua_type(state) != "table":
            return
        for k in list(self._pending.keys()):
            table, _widget = self._widgets.get(k, (None, None))
            if table is not None and table["bind"] is not None:
                bind = str(table["bind"])
                current = state[bind]
                # Normaliza tabela Lua para lista antes de comparar.
                if lua_type(current) == "table":
                    current = list(_strings(current))
                if current != state_before.get(bind):
                    self._pending.pop(k, None)

    def _call(self, function: Any) -> None:
        if function is None:
            return
        try:
            function()
        except LuaAppError:
            raise
        except Exception as exc:
            raise LuaAppError(str(exc)) from exc

    # -- funções visíveis no Lua ---------------------------------------------
    def _set_info(self, title: Any, description: Any = None, options: Any = None) -> None:
        self.title = str(title)
        self.description = "" if description is None else str(description)
        if options is not None and lua_type(options) == "table":
            icon = options["icon"]
            if icon is not None:
                self._app_icon = _text(icon)
            width = options["width"]
            if width is not None:
                self._app_width = int(width)
            height = options["height"]
            if height is not None:
                self._app_height = int(height)
            menu = options["menu"]
            if lua_type(menu) == "table":
                self._app_menu = []
                self._menu_actions = {}
                for i in _indexes(menu):
                    item = menu[i]
                    if lua_type(item) == "table":
                        label = _text(item[1]) or _text(item["label"])
                        action_id = f"menu_{i}"
                        run_fn = item["run"] if item["run"] is not None else item[2]
                        self._app_menu.append((label, action_id))
                        if run_fn is not None:
                            self._menu_actions[action_id] = run_fn

    def _install(self) -> None:
        globals_ = self._runtime.globals()
        self._runtime.execute(_PRELUDE, lambda text: self.emit("log", {"text": text, "level": "info"}))
        for name, kind in KINDS.items():
            globals_[name] = self._runtime.execute(_WIDGET_FACTORY, kind)
        globals_["app"] = self._set_info
        globals_["flush"] = self._flush
        for name, function in self._dialogs.functions().items():
            globals_[name] = function

    def _flush(self) -> None:
        """Força um redesenho da tela durante a execução de um botão."""
        if not self._rendering:
            self.emit("flush", {})

    def run_menu_action(self, action_id: str) -> None:
        """Executa uma ação do menu (chamado da thread Lua)."""
        fn = self._menu_actions.get(action_id)
        if fn is not None:
            state_before = self._snapshot_state()
            try:
                self._call(fn)
            finally:
                self._clear_pending_on_state_change(state_before)


def _indexes(table: Any) -> list[int]:
    """Índices numéricos em ordem: ``nil`` no meio não corta a lista.
    Exclui ``bool`` (que é subclass de ``int`` em Python)."""
    return sorted(key for key in table if isinstance(key, int) and not isinstance(key, bool))


def _items(tree: Any) -> list[Any]:
    if tree is None or tree is False:
        return []
    if lua_type(tree) != "table":
        raise LuaAppError("tela() precisa devolver uma tabela")
    if tree["__widget"] is not None:
        return [tree]
    return [tree[i] for i in _indexes(tree) if tree[i] is not False]


def _parse_tabs(value: Any) -> tuple[tuple[str, tuple[dict[str, Any], ...]], ...]:
    """Parse tabs: [{title = "Aba", widgets = {...}}, ...] → [(title, [widget_dicts]), ...]"""
    if lua_type(value) != "table":
        return ()
    result = []
    for i in _indexes(value):
        tab = value[i]
        if lua_type(tab) != "table":
            continue
        title = _text(tab["title"]) or _text(tab[1])
        widgets = tab["widgets"] if tab["widgets"] is not None else tab[2]
        widget_dicts = []
        if lua_type(widgets) == "table":
            for j in _indexes(widgets):
                w = widgets[j]
                if lua_type(w) == "table" and w["__widget"] is not None:
                    kind = str(w["__widget"])
                    widget_dicts.append({
                        "key": f"tab:{title}:{kind}:{_text(w[1])}",
                        "type": kind,
                        "label": _text(w[1]),
                        "value": _text(w["default"]),
                        "tone": _text(w["tone"]),
                        "title": _text(w["title"]),
                        "variant": _text(w["variant"]),
                        "icon": _text(w["icon"]),
                        "tooltip": _text(w["tooltip"]),
                        "enabled": bool(w["enabled"]) if w["enabled"] is not None else True,
                        "readonly": bool(w["readonly"]) if w["readonly"] is not None else False,
                        "placeholder": _text(w["placeholder"]),
                        "style": _text(w["style"]),
                        "mode": _text(w["mode"]),
                    })
        result.append((title, tuple(widget_dicts)))
    return tuple(result)


def _parse_list_items(value: Any) -> tuple[tuple[str, str], ...]:
    """Parse list items: [{label = "Item", data = "..."}, ...] ou [["Item", "..."], ...]"""
    if lua_type(value) != "table":
        return ()
    result = []
    for i in _indexes(value):
        item = value[i]
        if lua_type(item) == "table":
            if item[1] is not None:
                label = _text(item[1])
                data = _text(item[2]) if item[2] is not None else ""
            else:
                label = _text(item["label"])
                data = _text(item["data"])
            result.append((label, data))
    return tuple(result)


def _parse_rows(value: Any) -> tuple[tuple[str, ...], ...]:
    """Parse rows: [[col1, col2], ...] → [(col1, col2), ...]"""
    if lua_type(value) != "table":
        return ()
    result = []
    for i in _indexes(value):
        row = value[i]
        if lua_type(row) == "table":
            result.append(_strings(row))
    return tuple(result)


def _strings(value: Any) -> tuple[str, ...]:
    if lua_type(value) != "table":
        return ()
    return tuple(_text(value[i]) for i in _indexes(value))


def _unique(key: str, found: dict[str, Any]) -> str:
    candidate, number = key, 1
    while candidate in found:
        number += 1
        candidate = f"{key}#{number}"
    return candidate
