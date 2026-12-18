"""Diálogos, avisos e progresso que o script chama."""

from __future__ import annotations

import itertools
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from lupa.luajit21 import lua_type

from ..core.contratos import require
from ..core.errors import KbashError
from ..core.ui import Prompt
from .widgets import _text

if TYPE_CHECKING:
    from .app import LuaApp

_PROMPT_IDS = itertools.count(1)


class Dialogs:
    """Funções globais do Lua que falam com o usuário."""

    def __init__(self, app: LuaApp) -> None:
        self.app = app
        self._window_max = 100.0

    def functions(self) -> dict[str, Callable[..., Any]]:
        asks = {
            "ask": "input", "ask_number": "number", "ask_date": "date", "ask_time": "time",
            "ask_file": "file", "ask_text": "text",
        }
        result: dict[str, Callable[..., Any]] = {
            name: self._asker(kind) for name, kind in asks.items()
        }
        result.update(
            ask_password=self._password,
            confirm=self._confirm,
            pick=self._pick,
            pick_many=self._pick_many,
            show_text=self._show_text,
            ask_form=self._ask_form,
            notify=self._notify,
            log=self._logger("info"),
            warn=self._logger("warn"),
            log_error=self._logger("error"),
            fail=self._fail,
            window_start=self._window_start,
            window_update=self._window_update,
            window_done=self._window_done,
        )
        return result

    @require(lambda kind: kind != "", "tipo do diálogo")
    def ask(self, kind: str, label: str, **extra: Any) -> Any:
        """Abre o diálogo e espera; ``None`` se o usuário cancelar."""
        self.app.check_can_ask()
        prompt = Prompt(id=f"lua-{next(_PROMPT_IDS)}", kind=kind, label=label, text=label, **extra)  # type: ignore[arg-type]  # kind vem de `functions`
        answer = self.app.ui.ask(prompt)
        return answer.value if answer.accepted else None

    def _asker(self, kind: str) -> Callable[..., Any]:
        def asker(label: Any, default: Any = None) -> Any:
            return self.ask(kind, str(label), default=None if default is None else str(default))

        return asker

    def _password(self, label: Any) -> Any:
        return self.ask("input", str(label), secret=True)

    def _confirm(self, text: Any, default: Any = None, options: Any = None) -> bool:
        # options é uma tabela Lua opcional: { title=..., accept_text=..., reject_text=..., danger=... }
        title = None
        accept_text = None
        reject_text = None
        danger = False
        if options is not None and lua_type(options) == "table":
            title = options["title"]
            accept_text = options["accept_text"]
            reject_text = options["reject_text"]
            danger = bool(options["danger"]) if options["danger"] is not None else False
        label = _text(title) if title is not None else str(text)
        extra: dict[str, Any] = {"default": bool(default)}
        if accept_text is not None:
            extra["accept_text"] = _text(accept_text)
        if reject_text is not None:
            extra["reject_text"] = _text(reject_text)
        if danger:
            extra["danger"] = True
        return self.ask("confirm", label, **extra) in (True, "yes")

    def _pick(self, label: Any, choices: Any) -> Any:
        return self.ask("choice", str(label), choices=_choices(choices))

    def _pick_many(self, label: Any, choices: Any) -> Any:
        value = self.ask("choice", str(label), choices=_choices(choices), multi=True)
        return None if value is None else self.app.to_lua(list(value))

    def _show_text(self, title: Any, text: Any) -> None:
        self.app.check_can_ask()
        self.app.ui.ask(Prompt(id=f"lua-{next(_PROMPT_IDS)}", kind="textbox",
                               label=str(title), text=str(text), default=str(text)))

    def _ask_form(self, title: Any, fields: Any) -> Any:
        """Diálogo com múltiplos campos. Retorna tabela com os valores ou None se cancelar.

        Usage: ask_form("Título", { input { "Nome", bind = "nome" }, ... })
        """
        self.app.check_can_ask()
        if lua_type(fields) != "table":
            return None
        # Constrói a lista de campos para o QML
        form_fields = []
        for i in sorted(k for k in fields if isinstance(k, int) and not isinstance(k, bool)):
            field = fields[i]
            if lua_type(field) != "table":
                continue
            kind = _text(field["__widget"]) or "input"
            label = _text(field[1]) if field[1] is not None else ""
            bind = _text(field["bind"]) or f"field_{i}"
            default = field["default"]
            form_fields.append({
                "kind": kind,
                "label": label,
                "bind": bind,
                "default": _text(default) if default is not None else "",
            })
        if not form_fields:
            return None
        prompt = Prompt(
            id=f"lua-{next(_PROMPT_IDS)}",
            kind="form",
            label=str(title),
            text=str(title),
        )
        # Armazena os campos no prompt via choices (usado como payload)
        object.__setattr__(prompt, "choices", tuple(form_fields))
        answer = self.app.ui.ask(prompt)
        if not answer.accepted:
            return None
        # Converte a resposta de volta para tabela Lua
        result = self.app._runtime.table()
        values = answer.value if isinstance(answer.value, (list, tuple)) else []
        for i, field in enumerate(form_fields):
            value = values[i] if i < len(values) else ""
            result[field["bind"]] = value
        return result

    def _notify(self, text: Any, level: Any = None) -> None:
        self.app.emit("notify", {"text": str(text), "level": str(level or "info")})

    def _logger(self, level: str) -> Callable[[Any], None]:
        def logger(text: Any) -> None:
            self.app.emit("log", {"text": str(text), "level": level})

        return logger

    def _fail(self, text: Any) -> None:
        raise KbashError(str(text))

    def _progress(self, op: str, value: float, text: Any) -> None:
        self.app.check_running()
        self.app.emit("progress", {"op": op, "value": value, "maximum": self._window_max,
                                   "text": "" if text is None else str(text)})

    def _window_start(self, maximum: Any, text: Any = None) -> None:
        self._window_max = float(maximum) if maximum else 100.0
        self._progress("start", 0.0, text)

    def _window_update(self, value: Any, text: Any = None) -> None:
        self._progress("update", float(value), text)

    def _window_done(self) -> None:
        self.app.emit("progress", {"op": "done", "value": 0.0, "maximum": 0.0, "text": ""})


def _choices(table: Any) -> tuple[str, ...]:
    # Se não for uma tabela Lua, devolve lista vazia (em vez de AttributeError).
    if lua_type(table) != "table":
        return ()
    # Ordena inteiros numericamente (1, 2, ..., 10) e demais chaves por string.
    # Chaves mistas (int + str) não são comparáveis em Python 3.
    def _sort_key(k: Any) -> tuple[int, Any]:
        # bool é subclass de int em Python; excluimos antes.
        if isinstance(k, int) and not isinstance(k, bool):
            return (0, k)
        return (1, str(k))
    return tuple(str(table[key]) for key in sorted(table.keys(), key=_sort_key))
