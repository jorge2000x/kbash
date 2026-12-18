"""Validação de valores de campo e respostas de prompt: número, data, hora e link.

Fonte única para a GUI (QML) e para o Lua. Usada por ``core/``, ``lua/`` e ``gui/``.
"""

from __future__ import annotations

import datetime
import math
import re
from urllib.parse import urlsplit

__all__ = [
    "LINK_SCHEMES",
    "erro_de_entrada",
    "is_allowed_link",
    "is_ascii_digits",
    "is_valid_date",
    "is_valid_number",
    "is_valid_time",
]

#: esquemas aceitos em links (``link_button``).
LINK_SCHEMES = ("http", "https")
#: ``date`` vai em ISO (``AAAA-MM-DD``); ``fromisoformat`` sozinho aceita também ``AAAAMMDD``.
#: Usa ``[0-9]`` (não ``\d``) para rejeitar dígitos Unicode e ``\Z`` para não casar ``\n`` final.
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
#: ``time`` vai em ``HH:MM`` (24h). Usa ``[0-9]`` e ``\Z`` pelos mesmos motivos.
TIME_RE = re.compile(r"^[0-9]{2}:[0-9]{2}\Z")


#: inteiro ou decimal com sinal e expoente opcionais, só dígitos ASCII.
_NUMERO_RE = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def is_valid_number(value: str) -> bool:
    """`number`/`slider` aceitam inteiro ou decimal finito (sem ``nan``, ``inf`` nem ``_``)."""
    texto = value.strip()
    if _NUMERO_RE.fullmatch(texto) is None:
        return False
    return math.isfinite(float(texto))


def is_ascii_digits(value: str) -> bool:
    """Só dígitos ``0``-``9``. ``str.isdigit()`` também aceita ``²`` e ``٣``, que ``int()``
    não converte da mesma forma (``²`` levanta ``ValueError``)."""
    return re.fullmatch(r"[0-9]+", value) is not None


def is_valid_date(value: str) -> bool:
    """`date` exige ISO válido (`AAAA-MM-DD`, com mês/dia reais)."""
    text = value.strip()
    if not DATE_RE.match(text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def is_valid_time(value: str) -> bool:
    """`time` exige `HH:MM` válido (00-23:00-59)."""
    text = value.strip()
    if not TIME_RE.match(text):
        return False
    try:
        datetime.time.fromisoformat(text)
    except ValueError:
        return False
    return True


def is_allowed_link(url: str) -> bool:
    """``link`` só abre ``http://`` ou ``https://`` com host e porta válidos, sem controles."""
    # Controles C1 (0x7f-0x9f) nunca são whitespace: rejeita ANTES do strip()
    # para não remover \x85 (NEL) silenciosamente.
    if any(0x7f <= ord(ch) <= 0x9f for ch in url):
        return False
    text = url.strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    # Controles ASCII (0-31) restantes após strip(): rejeita.
    if any(ord(ch) < 32 for ch in text):
        return False
    try:
        parts = urlsplit(text)
        # Acessar .port valida faixa e formato (levanta ValueError se inválida).
        port = parts.port
    except ValueError:
        return False
    return (
        parts.scheme.lower() in LINK_SCHEMES
        and bool(parts.hostname)
        and parts.username is None
        and parts.password is None
        and "@" not in parts.netloc
        and "\\" not in text
        and port != 0
    )


# ---------------------------------------------------------------------------
# Validação de respostas de prompt (number/date/time)
# ---------------------------------------------------------------------------

def erro_de_entrada(kind: str, value: str, minimum: str = "", maximum: str = "") -> str:  # pragma: no mutate
    """Mensagem de erro para a resposta de um prompt ``number``/``date``/``time``; ``""`` se válida.

    Vazio é válido: significa "usar o padrão". Limite não numérico é ignorado.
    Usado pelo terminal (``core/ui.py``) e pelo QML (via ``bridge.validateAnswer``).
    """
    texto = value.strip()
    if kind in ("number", "slider"):
        return _erro_numero(texto, minimum, maximum)
    if kind == "date":
        return "" if texto == "" or is_valid_date(texto) else "formato inválido (use AAAA-MM-DD)"
    if kind == "time":
        return "" if texto == "" or is_valid_time(texto) else "formato inválido (use HH:MM)"
    raise ValueError(f"tipo de prompt sem validação: {kind!r}")


def _erro_numero(texto: str, minimum: str, maximum: str) -> str:
    if texto == "":
        return ""
    if not is_valid_number(texto):
        return "digite um número"
    numero = float(texto)
    if _limite_valido(minimum) and numero < float(minimum):
        return f"mínimo: {minimum}"
    if _limite_valido(maximum) and numero > float(maximum):
        return f"máximo: {maximum}"
    return ""


def _limite_valido(limite: str) -> bool:
    # equivalente (mutante "XXXX"): não é número, então já cai em is_valid_number
    return limite != "" and is_valid_number(limite)  # pragma: no mutate
