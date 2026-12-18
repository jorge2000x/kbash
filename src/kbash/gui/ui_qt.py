"""Provedor de UI da GUI: os diálogos QML.

``ask()`` é chamado pela thread do IPC e **bloqueia lá**, nunca na thread da GUI
: o pedido é entregue como sinal Qt, o QML mostra o diálogo e chama
:meth:`QtUi.resolve` quando o usuário responde.
"""

from __future__ import annotations

import threading
from typing import Any

from PySide6.QtCore import QObject, Signal, Slot

from ..core.ui import CANCEL_SENTINEL, Answer, Prompt

__all__ = ["QtUi"]

#: Tempo máximo que um prompt espera resposta antes de virar ``cancel``.
TIMEOUT = 3600.0


class QtUi(QObject):
    """Implementa :class:`~kbash.core.ui.Ui` sobre o QML."""

    promptRequested = Signal("QVariantMap")
    notifyRaised = Signal(str, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._pending: dict[str, tuple[threading.Event, list[Answer]]] = {}
        self._lock = threading.RLock()

    # -- Ui ------------------------------------------------------------
    def ask(self, prompt: Prompt) -> Answer:
        done = threading.Event()
        slot: list[Answer] = []
        with self._lock:
            self._pending[prompt.id] = (done, slot)
        try:
            self.promptRequested.emit({
                "id": prompt.id,
                "kind": prompt.kind,
                "text": prompt.text,
                "label": prompt.label,
                "default": prompt.default if prompt.default is not None else "",
                "choices": list(prompt.choices),
                "multi": bool(prompt.multi),
                "secret": bool(prompt.secret),
                "minimum": prompt.minimum,
                "maximum": prompt.maximum,
                "acceptText": prompt.accept_text,
                "rejectText": prompt.reject_text,
                "danger": prompt.danger,
            })
        except RuntimeError:  # objeto já destruído
            self._forget(prompt.id)
            return Answer.cancel()
        if not done.wait(TIMEOUT):
            self._forget(prompt.id)
            return Answer.cancel()
        self._forget(prompt.id)
        return slot[0] if slot else Answer.cancel()

    def notify(self, text: str, level: str = "info") -> None:
        self.notifyRaised.emit(text, level)

    def close(self) -> None:
        """cancela tudo que estiver esperando resposta."""
        with self._lock:
            pending = list(self._pending.items())
            self._pending.clear()
        for _request_id, (done, slot) in pending:
            slot.append(Answer.cancel())
            done.set()

    # -- resposta do QML -----------------------------------------------
    @Slot(str, "QVariant")
    def resolve(self, request_id: str, value: Any) -> None:
        with self._lock:
            entry = self._pending.pop(request_id, None)
        if entry is None:
            return
        done, slot = entry
        slot.append(_to_answer(value))
        done.set()

    def _forget(self, request_id: str) -> None:
        with self._lock:
            self._pending.pop(request_id, None)


def _from_qml(value: Any) -> Any:
    """QML entrega arrays JS como QJSValue: converte para tipos Python."""
    to_variant = getattr(value, "toVariant", None)
    if callable(to_variant):
        try:
            return to_variant()
        except (RuntimeError, ValueError):
            return value
    return value


def _to_answer(value: Any) -> Answer:
    value = _from_qml(value)
    if value is CANCEL_SENTINEL:
        return Answer.cancel()
    if isinstance(value, bool):
        return Answer.ok(value)
    if isinstance(value, (list, tuple)):
        return Answer.ok(tuple(str(item) for item in value))
    return Answer.ok("" if value is None else str(value))
