"""Contrato de interação: o app pede (:class:`Prompt`) e recebe (:class:`Answer`) de um provedor.

O core não desenha interfaces; a GUI implementa :class:`Ui` com diálogos QML (``gui/ui_qt.py``).
Python puro: ``core/`` nunca importa Qt.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol, runtime_checkable

__all__ = ["CANCEL_SENTINEL", "OK_SENTINEL", "Answer", "NoneUi", "Prompt", "Ui"]

#: Sentinelas para o QML responder "cancelado" sem ambiguidade com texto.
CANCEL_SENTINEL = object()
OK_SENTINEL = object()

Status = Literal["ok", "cancel"]


@dataclass(frozen=True)
class Prompt:
    """Uma pergunta para o usuário (espelha ``PromptRequest`` do §7.3)."""

    id: str
    kind: Literal["confirm", "input", "choice", "number", "date", "time", "file", "text", "textbox"]
    text: str = ""
    label: str = ""
    secret: bool = False
    default: Any = None
    choices: tuple[str, ...] = ()
    multi: bool = False
    step_id: str | None = None
    #: §8.4: faixa de `number` (`""` = sem limite).
    minimum: str = ""
    maximum: str = ""

    @property
    def title(self) -> str:
        return self.text or self.label


@dataclass(frozen=True)
class Answer:
    """Resposta do usuário, no formato esperado pelo transporte (§8.3)."""

    status: Status = "ok"
    value: Any = ""
    cancelled: bool = field(default=False, compare=False)

    @classmethod
    def ok(cls, value: Any) -> Answer:
        return cls(status="ok", value=value)

    @classmethod
    def cancel(cls) -> Answer:
        return cls(status="cancel", value="", cancelled=True)

    @property
    def accepted(self) -> bool:
        return self.status == "ok"


@runtime_checkable
class Ui(Protocol):
    """Contrato mínimo de um provedor de interação (§8.5)."""

    name: str

    def ask(self, prompt: Prompt) -> Answer: ...

    def notify(self, text: str, level: str = "info") -> None: ...

    def close(self) -> None: ...


# ---------------------------------------------------------------------------
# Implementações puras
# ---------------------------------------------------------------------------


class NoneUi:
    """Sem interface: cancela os prompts pendentes (§7.4)."""

    name = "none"

    def ask(self, prompt: Prompt) -> Answer:
        return Answer.cancel()

    def notify(self, text: str, level: str = "info") -> None:
        print(f"• {text}", file=sys.stderr if level in ("warn", "error") else sys.stdout)

    def close(self) -> None:
        return None
