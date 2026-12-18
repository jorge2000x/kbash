"""Contrato de interação: o app pede (:class:`Prompt`) e recebe (:class:`Answer`) de um provedor.

O core não desenha interfaces; a GUI implementa :class:`Ui` com diálogos QML (``gui/ui_qt.py``).
Python puro: ``core/`` nunca importa Qt.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any, Literal, Protocol

__all__ = ["CANCEL_SENTINEL", "Answer", "NoneUi", "Prompt", "Ui"]

#: Sentinela para o QML responder "cancelado" sem ambiguidade com texto.
CANCEL_SENTINEL = object()

Status = Literal["ok", "cancel"]


@dataclass(frozen=True)
class Prompt:
    """Uma pergunta para o usuário (espelha ``PromptRequest``)."""

    id: str
    kind: Literal["confirm", "input", "choice", "number", "date", "time", "file", "text", "textbox", "form"]
    text: str = ""
    label: str = ""
    secret: bool = False
    default: Any = None
    choices: tuple[str, ...] = ()
    multi: bool = False
    #: faixa de `number` (`""` = sem limite).
    minimum: str = ""
    maximum: str = ""
    #: Para confirm: textos customizados dos botões e modo danger.
    accept_text: str = ""
    reject_text: str = ""
    danger: bool = False

    @property
    def title(self) -> str:
        return self.text or self.label


@dataclass(frozen=True)
class Answer:
    """Resposta do usuário, no formato esperado pelo transporte."""

    status: Status = "ok"
    value: Any = ""

    @classmethod
    def ok(cls, value: Any) -> Answer:
        return cls(status="ok", value=value)

    @classmethod
    def cancel(cls) -> Answer:
        return cls(status="cancel", value="")

    @property
    def cancelled(self) -> bool:
        return self.status == "cancel"

    @property
    def accepted(self) -> bool:
        return self.status == "ok"


class Ui(Protocol):
    """Contrato mínimo de um provedor de interação."""

    def ask(self, prompt: Prompt) -> Answer: ...

    def notify(self, text: str, level: str = "info") -> None: ...


class NoneUi:
    """Sem interface (``kbash check``): cancela os prompts e imprime os avisos."""

    def ask(self, prompt: Prompt) -> Answer:
        return Answer.cancel()

    def notify(self, text: str, level: str = "info") -> None:
        print(f"• {text}", file=sys.stderr if level in ("warn", "error") else sys.stdout)
