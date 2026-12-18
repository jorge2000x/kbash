"""Os widgets que um script pode pôr na tela e a conversão de valores Lua ↔ campo."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from ..core.contratos import require
from ..core.valores import erro_de_entrada, is_valid_number

#: nome em Lua → tipo do widget
KINDS = {
    "input": "string",
    "input_password": "password",
    "input_text": "text",
    "input_number": "number",
    "input_path": "path",
    "input_file": "file",
    "input_date": "date",
    "input_time": "time",
    "toggle": "bool",
    "choice": "choice",
    "multi": "multi",
    "slider": "slider",
    "text": "paragraph",
    "paragraph": "paragraph",
    "link_button": "link",
    "button": "button",
    "group": "group",
}

FIELD_TYPES = frozenset(
    ("string", "password", "text", "number", "path", "file", "date", "time",
     "bool", "choice", "multi", "slider")
)

_VALIDATED = frozenset(("number", "date", "time"))


@dataclass(frozen=True)
class Widget:
    """Uma linha da tela, já em texto, como os controles QML esperam."""

    key: str
    type: str
    label: str
    value: str = ""
    choices: tuple[str, ...] = ()
    minimum: str = ""
    maximum: str = ""
    step: str = ""
    help: str = ""
    filters: tuple[str, ...] = ()
    multiple: bool = False
    url: str = ""
    error: str = ""
    #: Posição do widget dentro de um card de grupo: "none" (fora de grupo),
    # "first" (primeiro filho), "middle" (meio), "last" (último filho).
    # Usado pelo QML para desenhar o fundo de card linha a linha.
    card_position: str = "none"


@require(lambda kind: kind in FIELD_TYPES, "só campos têm valor")
def initial_value(kind: str, default: Any, minimum: Any) -> Any:
    """Valor de ``estado.<bind>`` quando o script ainda não definiu um."""
    if default is not None:
        if kind in ("path", "file"):
            return os.path.expandvars(os.path.expanduser(str(default)))
        return default
    if kind == "bool":
        return False
    if kind == "slider":
        return minimum if minimum is not None else 0
    if kind in ("number", "choice"):
        return None
    return [] if kind == "multi" else ""


@require(lambda kind: kind in FIELD_TYPES, "só campos têm valor")
def to_field(kind: str, value: Any) -> str:
    """Valor de ``estado`` → texto do campo (bool vira ``1``/``0``, lista usa vírgulas)."""
    if kind == "bool":
        return "1" if value else "0"
    if value is None:
        return ""
    if kind == "multi":
        return ",".join(str(item) for item in value) if isinstance(value, list) else str(value)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


@require(lambda kind: kind in FIELD_TYPES, "só campos têm valor")
def from_field(kind: str, text: str) -> Any:
    """Texto do campo → valor Python. Número incompleto continua texto (e mostra erro)."""
    if kind == "bool":
        return text == "1"
    if kind == "multi":
        return [item for item in text.split(",") if item]
    if kind in ("number", "slider"):
        if text.strip() == "":
            return None
        if not is_valid_number(text):
            return text
        number = float(text)
        return int(number) if number.is_integer() else number
    return text


@require(lambda value: isinstance(value, str), "o campo é texto")
def field_error(kind: str, value: str, minimum: str, maximum: str) -> str:
    """Erro de ``number``/``date``/``time``, pela mesma regra dos diálogos."""
    if kind not in _VALIDATED:
        return ""
    return erro_de_entrada(kind, value, minimum, maximum)
