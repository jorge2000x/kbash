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
    "alert": "alert",
    "status": "status",
    "summary": "summary",
    "code": "code",
    "footer_button": "footer_button",
    "tabs": "tabs",
    "table": "table",
    "steps": "steps",
    "divider": "divider",
    "image": "image",
    "progress": "progress",
    "list": "list",
    "section": "section",
    "status_page": "status_page",
}

FIELD_TYPES = frozenset(
    ("string", "password", "text", "number", "path", "file", "date", "time",
     "bool", "choice", "multi", "slider")
)

#: Tipos visuais (não são campos editáveis, não têm valor)
VISUAL_TYPES = frozenset(("alert", "status", "summary", "code"))

#: Tipos interativos (têm bind e enviam seleção de volta ao Lua)
INTERACTIVE_TYPES = frozenset(("list", "table", "steps"))

_VALIDATED = frozenset(("number", "slider", "date", "time"))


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
    # Campos para widgets visuais
    tone: str = ""  # alert, status, footer_button
    title: str = ""  # alert, code
    entries: tuple[tuple[str, str], ...] = ()  # summary
    # Campos para botões
    variant: str = ""  # button: default|primary|danger|flat
    icon: str = ""  # button: nome do ícone
    tooltip: str = ""  # button: tooltip
    enabled: bool = True  # button e campos
    confirm: str = ""  # button: mensagem de confirmação
    # Campos para inputs
    readonly: bool = False  # campos de input
    placeholder: str = ""  # campos de input
    # Campos para choice/multi/input_file
    style: str = ""  # choice: dropdown|radio|segmented; multi: checkbox|chips
    mode: str = ""  # input_file: open|save|folder
    # Campos para tabs, table, steps
    tabs: tuple[tuple[str, tuple[dict[str, Any], ...]], ...] = ()  # tabs: [(title, [widget_dicts]), ...]
    columns: tuple[str, ...] = ()  # table: nomes das colunas
    rows: tuple[tuple[str, ...], ...] = ()  # table: linhas de dados
    steps_list: tuple[str, ...] = ()  # steps: lista de títulos das etapas
    # Campos para image, progress
    source: str = ""  # image: caminho da imagem
    indeterminate: bool = False  # progress: modo indeterminado
    # Campos para list
    items: tuple[tuple[str, str], ...] = ()  # list: [(label, data), ...]
    # Campos para section, status_page
    collapsed: bool = False  # section: inicialmente recolhido
    details: str = ""  # status_page: detalhes expandidos
    action_text: str = ""  # status_page: texto do botão de ação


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


def _float_to_str(value: Any) -> str:
    """Converte float inteiro para string sem parte decimal (ex.: 5.0 → "5")."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _text(value: Any) -> str:
    if value is None:
        return ""
    return _float_to_str(value)


@require(lambda kind: kind in FIELD_TYPES, "só campos têm valor")
def to_field(kind: str, value: Any, multiple: bool = False) -> str:
    """Valor de ``estado`` → texto do campo (bool vira ``1``/``0``, lista usa vírgulas).

    Para ``file`` com ``multiple=True``, usa ``\n`` como separador.
    """
    if kind == "bool":
        return "1" if value else "0"
    if value is None:
        return ""
    if kind == "multi":
        return ",".join(str(item) for item in value) if isinstance(value, list) else str(value)
    if kind == "file" and multiple and isinstance(value, list):
        return "\n".join(str(item) for item in value)
    return _float_to_str(value)


@require(lambda kind: kind in FIELD_TYPES, "só campos têm valor")
def from_field(kind: str, text: str, multiple: bool = False) -> Any:
    """Texto do campo → valor Python. Número incompleto continua texto (e mostra erro).

    Para ``file`` com ``multiple=True``, usa ``\n`` como separador (caminhos
    Linux raramente contêm newline).
    """
    if kind == "bool":
        return text == "1"
    if kind == "multi":
        return [item for item in text.split(",") if item]
    if kind == "file" and multiple:
        return [item for item in text.split("\n") if item]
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
