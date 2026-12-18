"""Ajustes de interpretador na partida do `kbash` (antes de qualquer import Qt)."""

from __future__ import annotations

import os
import site
import sys
from pathlib import Path

__all__ = ["hide_user_site"]

#: Pacotes que conflitam: o PySide6 do pip não carrega o Qt/Kirigami do sistema.
_CONFLICTING = ("PySide6", "shiboken6")


def _has_conflicting_package(path: str) -> bool:
    """``True`` se o diretório contém PySide6 ou shiboken6 (pacotes do pip)."""
    p = Path(path)
    return any((p / pkg).exists() or (p / pkg.lower()).exists() for pkg in _CONFLICTING)


def hide_user_site() -> bool:
    """Remove do `sys.path` só os pacotes do pip que conflitam com os da distro.

    O PySide6 do pip mora em `~/.local` e **não enxerga** os módulos QML do
    sistema (Kirigami, estilo Breeze): o plugin C++ dele exige o Qt da distro.
    Remover TODO o user site quebra pacotes legítimos do usuário; em vez disso,
    remove só os diretórios que contêm PySide6/shiboken6.

    Devolve `True` se removeu algo. `RT_ALLOW_USER_SITE=1` desliga a trava.
    Idempotente.
    """
    allow = os.environ.get("RT_ALLOW_USER_SITE", "").lower()
    if allow in ("1", "true", "yes"):
        return False
    raw_base = site.getuserbase()
    if not raw_base:
        return False
    try:
        user_base = os.path.realpath(raw_base)
    except (AttributeError, OSError, ValueError):
        return False
    before = len(sys.path)
    kept = []
    for entry in sys.path:
        if not entry:
            kept.append(entry)  # mantém cwd ("") no sys.path
            continue
        try:
            real = os.path.realpath(entry)
        except (OSError, ValueError):
            kept.append(entry)
            continue
        in_user_site = real == user_base or real.startswith(user_base + os.sep)
        if in_user_site and _has_conflicting_package(real):
            continue
        kept.append(entry)
    sys.path[:] = kept
    return len(sys.path) != before
