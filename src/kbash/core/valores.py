"""Validação de valores de campo: número, data, hora e link (usada pela GUI e pelo Lua)."""

from __future__ import annotations

import datetime
import math
import re

__all__ = [
    "LINK_SCHEMES",
    "is_allowed_link",
    "is_ascii_digits",
    "is_valid_date",
    "is_valid_number",
    "is_valid_time",
]

#: esquemas aceitos em links (``link_button``).
LINK_SCHEMES = ("http", "https")
#: ``date`` vai em ISO (``AAAA-MM-DD``); ``fromisoformat`` sozinho aceita também ``AAAAMMDD``.
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
#: ``time`` vai em ``HH:MM`` (24h).
TIME_RE = re.compile(r"^\d{2}:\d{2}$")


#: §4.3: inteiro ou decimal com sinal e expoente opcionais, só dígitos ASCII.
_NUMERO_RE = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def is_valid_number(value: str) -> bool:
    """§4.3: `number`/`slider` aceitam inteiro ou decimal finito (sem ``nan``, ``inf`` nem ``_``)."""
    texto = value.strip()
    if _NUMERO_RE.fullmatch(texto) is None:
        return False
    return math.isfinite(float(texto))


def is_ascii_digits(value: str) -> bool:
    """Só dígitos ``0``-``9``. ``str.isdigit()`` também aceita ``²`` e ``٣``, que ``int()``
    não converte da mesma forma (``²`` levanta ``ValueError``)."""
    return re.fullmatch(r"[0-9]+", value) is not None


def is_valid_date(value: str) -> bool:
    """§4.3: `date` exige ISO válido (`AAAA-MM-DD`, com mês/dia reais)."""
    text = value.strip()
    if not DATE_RE.match(text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def is_valid_time(value: str) -> bool:
    """§4.3: `time` exige `HH:MM` válido (00-23:00-59)."""
    text = value.strip()
    if not TIME_RE.match(text):
        return False
    try:
        datetime.time.fromisoformat(text)
    except ValueError:
        return False
    return True


def is_allowed_link(url: str) -> bool:
    """§4.3: ``link`` só abre ``http://`` ou ``https://`` com host e sem espaços/controles."""
    text = url.strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    # pragma: no mutate — `< 33` é equivalente: o espaço (32) já saiu acima
    if any(ord(ch) < 32 for ch in text):  # pragma: no mutate
        return False
    scheme, sep, rest = text.partition("://")
    return bool(sep) and scheme.lower() in LINK_SCHEMES and bool(rest.partition("/")[0])
