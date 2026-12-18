"""Ajustes de interpretador na partida do `kbash` (antes de qualquer import Qt)."""

from __future__ import annotations

import os
import site
import sys
from pathlib import Path

__all__ = ["hide_user_site"]


def hide_user_site() -> bool:
    """Remove do `sys.path` só os pacotes do pip que conflitam com os da distro.

    O PySide6 do pip mora em `~/.local` e **não enxerga** os módulos QML do
    sistema (Kirigami, estilo Breeze): o plugin C++ dele exige o Qt da distro.
    Remover TODO o user site quebra pacotes legítimos do usuário; em vez disso,
    remove só os diretórios que contêm PySide6/shiboken6.

    Devolve `True` se removeu algo. `RT_ALLOW_USER_SITE=1` desliga a trava.
    Idempotente.
    """
    if os.environ.get("RT_ALLOW_USER_SITE"):
        return False
    try:
        user_base = os.path.realpath(site.getuserbase())
    except (AttributeError, OSError):
        return False
    # Pacotes que conflitam: o PySide6 do pip não carrega o Qt/Kirigami do sistema.
    CONFLICTING = ("PySide6", "shiboken6")
    before = len(sys.path)
    kept = []
    for entry in sys.path:
        real = os.path.realpath(entry or ".")
        if real == user_base or real.startswith(user_base + os.sep):
            # Dentro do user site: só remove se contiver pacote conflitante.
            if any(
                (Path(real) / pkg).exists() or (Path(real) / f"{pkg.lower()}").exists()
                for pkg in CONFLICTING
            ):
                continue
        kept.append(entry)
    sys.path[:] = kept
    return len(sys.path) != before
