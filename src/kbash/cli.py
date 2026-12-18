"""CLI do kbash: ``kbash app.lua`` abre a janela; ``kbash check app.lua`` valida.

Códigos de saída: ``0`` sucesso · ``2`` erro (script inválido, GUI indisponível).
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from .core.errors import KbashError

EXIT_OK = 0
EXIT_INVALID = 2

_COMMANDS = frozenset({"run", "check"})


def embedded_script() -> Path | None:
    """O app empacotado no AppImage (``$APPDIR/payload/script.lua``), se houver."""
    appdir = os.environ.get("APPDIR", "")
    if not appdir:
        return None
    candidate = Path(appdir) / "payload" / "script.lua"
    return candidate if candidate.is_file() else None


def _check(script: Path) -> int:
    from .lua.check import check_lua

    if not script.is_file():
        print(f"{script}: arquivo não encontrado", file=sys.stderr)
        return EXIT_INVALID
    if script.suffix.lower() != ".lua":
        print(f"{script}: esperado arquivo .lua", file=sys.stderr)
        return EXIT_INVALID
    return check_lua(script, sys.stdout)


def _open(script: Path) -> int:
    if not script.is_file():
        print(f"{script}: arquivo não encontrado", file=sys.stderr)
        return EXIT_INVALID
    if script.suffix.lower() != ".lua":
        print(f"{script}: esperado arquivo .lua", file=sys.stderr)
        return EXIT_INVALID
    try:
        from .gui.lua_app import launch_lua
    except ImportError as exc:
        print(f"GUI indisponível: {exc}", file=sys.stderr)
        return EXIT_INVALID
    return launch_lua(script)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kbash", description="kbash — runtime de UI para apps em Lua")
    sub = parser.add_subparsers(dest="command")
    run = sub.add_parser("run", help="abre um app Lua na janela")
    run.add_argument("script", help="caminho do app (.lua)")
    check = sub.add_parser("check", help="carrega o app, desenha a tela uma vez e mostra erros")
    check.add_argument("script")
    return parser


def _is_shortcut_arg(raw: list[str]) -> bool:
    """``True`` se os argumentos são o atalho `kbash app.lua` (um script, sem flag)."""
    return (
        len(raw) == 1
        and not raw[0].startswith("-")
        and raw[0] not in _COMMANDS
    )


def main(argv: Sequence[str] | None = None) -> int:
    raw = list(argv) if argv is not None else sys.argv[1:]
    # atalho: `kbash app.lua` é o mesmo que `kbash run app.lua`.
    if _is_shortcut_arg(raw):
        raw = ["run", *raw]
    parser = build_parser()
    args = parser.parse_args(raw)
    try:
        if args.command == "check":
            return _check(Path(args.script))
        if args.command == "run":
            return _open(Path(args.script))
        embedded = embedded_script()
        if embedded is None:
            parser.print_usage(sys.stderr)
            print("kbash: informe um app .lua (ex.: kbash app.lua)", file=sys.stderr)
            return EXIT_INVALID
        return _open(embedded)
    except KbashError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return EXIT_INVALID
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
