"""Erro base do runtime: a CLI mostra a mensagem e sai com código 2."""

from __future__ import annotations

__all__ = ["KbashError"]


class KbashError(Exception):
    """Base de todos os erros do runtime."""
