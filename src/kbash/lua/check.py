"""``kbash check`` para apps Lua: carrega o script e desenha a tela uma vez."""

from __future__ import annotations

from pathlib import Path
from typing import TextIO

from ..core.contratos import ensure
from ..core.ui import NoneUi
from .app import LuaApp, LuaAppError


@ensure(lambda result: result in (0, 2), "0 = ok, 2 = inválido (§12)")
def check_lua(target: Path, out: TextIO) -> int:
    """O topo do script e ``tela()`` rodam; nenhum botão é acionado."""
    try:
        app = LuaApp(NoneUi(), lambda kind, data: None)
        app.load(target)
        widgets = app.render()
    except LuaAppError as exc:
        print(f"{target}: inválido: {exc}", file=out)
        return 2
    print(f"{target}: ok — app Lua, {len(widgets)} widget(s)", file=out)
    return 0
