"""Janela de um app Lua: liga :class:`~kbash.lua.app.LuaApp` ao ``lua.qml``.

Todo código Lua roda numa única thread de trabalho: um comando demorado não
trava a janela, e os diálogos esperam nela. A thread da GUI só aplica a tela
pronta no modelo. Os controles são os mesmos da GUI de scripts
(``OptionField``, ``PromptDialog``), por isso a ponte usa os mesmos nomes.
"""

from __future__ import annotations

import queue
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
    Qt,
    Signal,
    Slot,
)

from ..core.contratos import require
from ..lua.app import LuaApp, LuaAppError
from ..lua.diff import operations
from ..lua.widgets import Widget
from .app import _qt_diagnostics, load_ui, new_application
from .desktop import Desktop
from .ui_qt import QtUi

__all__ = ["LuaBridge", "WidgetModel", "create_lua_engine", "launch_lua"]

#: Linhas de ``log()`` mantidas na tela.
OUTPUT_LINES = 500

_ROLES = ("key", "type", "label", "value", "choices", "minimum", "maximum", "step",
          "help", "filters", "multiple", "url", "error", "tone", "title", "entries",
          "variant", "icon", "tooltip", "enabled", "confirm", "readonly", "placeholder",
          "style", "mode", "tabs", "columns", "rows", "steps_list", "source", "indeterminate",
          "items", "collapsed", "details", "action_text")

Index = QModelIndex | QPersistentModelIndex


def _role_value(widget: Widget, name: str) -> Any:
    value = getattr(widget, name)
    if isinstance(value, tuple):
        return [_role_value_item(v) for v in value]
    return value


def _role_value_item(value: Any) -> Any:
    if isinstance(value, tuple):
        return [_role_value_item(v) for v in value]
    if isinstance(value, list):
        return [_role_value_item(v) for v in value]
    return value


class WidgetModel(QAbstractListModel):
    """Linhas da tela. Atualiza no lugar para o campo não perder o foco."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._widgets: list[Widget] = []

    def rowCount(self, parent: Index = QModelIndex()) -> int:  # noqa: B008 — assinatura do Qt
        return 0 if parent.isValid() else len(self._widgets)

    def roleNames(self) -> dict[int, QByteArray]:
        return {
            Qt.ItemDataRole.UserRole + n: QByteArray(name.encode())
            for n, name in enumerate(_ROLES)
        }

    def data(self, index: Index, role: int = Qt.ItemDataRole.DisplayRole) -> Any:
        offset = role - Qt.ItemDataRole.UserRole
        if not index.isValid() or not 0 <= offset < len(_ROLES):
            return None
        return _role_value(self._widgets[index.row()], _ROLES[offset])

    @require(lambda widgets: len({w.key for w in widgets}) == len(widgets), "chaves únicas")
    def replace(self, widgets: list[Widget]) -> None:
        """Passa a mostrar ``widgets``, mexendo só no que mudou."""
        old = [widget.key for widget in self._widgets]
        for op, row in operations(old, [widget.key for widget in widgets]):
            if op == "remove":
                self.beginRemoveRows(QModelIndex(), row, row)
                del self._widgets[row]
                self.endRemoveRows()
            elif op == "insert":
                self.beginInsertRows(QModelIndex(), row, row)
                self._widgets.insert(row, widgets[row])
                self.endInsertRows()
            else:
                self._update(row, widgets[row])

    def _update(self, row: int, widget: Widget) -> None:
        previous = self._widgets[row]
        roles = [
            Qt.ItemDataRole.UserRole + n
            for n, name in enumerate(_ROLES)
            if getattr(previous, name) != getattr(widget, name)
        ]
        self._widgets[row] = widget
        if roles:
            index = self.index(row)
            self.dataChanged.emit(index, index, roles)


class LuaBridge(QObject):
    """Objeto ``bridge`` do ``lua.qml``."""

    promptRequested = Signal("QVariantMap")
    notifyRaised = Signal(str, str)
    filePicked = Signal(str, "QStringList")
    infoChanged = Signal()
    busyChanged = Signal()
    errorChanged = Signal()
    outputChanged = Signal()
    progressWinVisibleChanged = Signal()
    progressWinChanged = Signal()
    sectionsChanged = Signal()
    #: da thread do Lua para a da GUI
    _fromLua = Signal(str, "QVariant")

    def __init__(self, script: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._script = script
        self.ui = QtUi(self)
        self.ui.promptRequested.connect(self.promptRequested)
        self.ui.notifyRaised.connect(self.notifyRaised)
        # portal de arquivos, links, área de transferência e validação
        self._desktop = Desktop(self)
        self._desktop.filePicked.connect(self.filePicked)
        self._desktop.notifyRaised.connect(self.notifyRaised)
        self._model = WidgetModel(self)
        self._footer_model = WidgetModel(self)
        self._sections: list[dict[str, Any]] = []
        self._info = {"title": script.stem, "description": ""}
        self._busy = False
        self._error = ""
        self._output: list[str] = []
        self._window = {"visible": False, "value": 0.0, "maximum": 100.0, "text": ""}
        self._closed = False
        self._fromLua.connect(self._on_lua, Qt.ConnectionType.QueuedConnection)
        self._app = LuaApp(self.ui, self._emit)
        self._jobs: queue.Queue[Callable[[], None] | None] = queue.Queue()
        self._thread = threading.Thread(target=self._work, name="kbash-lua", daemon=True)
        # A thread NÃO é iniciada aqui — só após o QML carregar com sucesso
        # (ver create_lua_engine). Se o QML falhar, a thread não acessa
        # objetos destruídos.

    def start(self) -> None:
        """Inicia a thread de trabalho. Chamado após load_ui bem-sucedido."""
        self._thread.start()
        self._submit(lambda: self._app.load(self._script), busy=True)

    # -- thread do Lua ---------------------------------------------------
    def _emit(self, kind: str, data: Any) -> None:
        self._fromLua.emit(kind, data)

    def _work(self) -> None:
        while (job := self._jobs.get()) is not None:
            self._run_job(job)

    def _run_job(self, job: Callable[[], None]) -> None:
        error = ""
        try:
            job()
        except LuaAppError as exc:
            error = str(exc)
        self._app.resume()
        screen = None
        sections_data = None
        try:
            if not self._closed:
                screen = self._app.render()
                sections_data = self._build_sections_data()
        except LuaAppError as exc:
            error = error or str(exc)
        self._emit("done", {
            "screen": screen, "error": error,
            "title": self._app.title, "description": self._app.description,
            "sections": sections_data,
        })

    def _build_sections_data(self) -> list[dict[str, Any]]:
        """Constrói dados das sections (chamado na thread Lua)."""
        result = []
        for section in self._app.sections():
            group = section["group"]
            widgets = section["widgets"]
            result.append({
                "groupLabel": group.label if group else "",
                "groupKey": group.key if group else "",
                "widgets": [
                    {
                        "key": w.key,
                        "type": w.type,
                        "label": w.label,
                        "value": w.value,
                        "choices": list(w.choices),
                        "minimum": w.minimum,
                        "maximum": w.maximum,
                        "step": w.step,
                        "help": w.help,
                        "filters": list(w.filters),
                        "multiple": w.multiple,
                        "url": w.url,
                        "error": w.error,
                        "tone": w.tone,
                        "title": w.title,
                        "entries": [list(e) for e in w.entries],
                        "variant": w.variant,
                        "icon": w.icon,
                        "tooltip": w.tooltip,
                        "enabled": w.enabled,
                        "confirm": w.confirm,
                        "readonly": w.readonly,
                        "placeholder": w.placeholder,
                        "style": w.style,
                        "mode": w.mode,
                        "tabs": [[t[0], list(t[1])] for t in w.tabs],
                        "columns": list(w.columns),
                        "rows": [list(r) for r in w.rows],
                        "steps_list": list(w.steps_list),
                        "source": w.source,
                        "indeterminate": w.indeterminate,
                        "items": [[i[0], i[1]] for i in w.items],
                        "collapsed": w.collapsed,
                        "details": w.details,
                        "action_text": w.action_text,
                    }
                    for w in widgets
                ],
            })
        return result

    def _submit(self, job: Callable[[], None], *, busy: bool) -> None:
        if busy:
            self._set_busy(True)
        self._jobs.put(job)

    # -- thread da GUI ---------------------------------------------------
    @Slot(str, "QVariant")
    def _on_lua(self, kind: str, data: Any) -> None:
        if kind == "done":
            self._on_done(data)
        elif kind == "log":
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            self._output = [*self._output, f"[{timestamp}] {data['text']}"][-OUTPUT_LINES:]
            self.outputChanged.emit()
        elif kind == "notify":
            self.notifyRaised.emit(data["text"], data["level"])
        elif kind == "progress":
            self._on_progress(data)
        elif kind == "flush":
            # Flush é emitido da thread Lua; o re-render acontece no próximo _run_job
            # (via _on_done). Não chamamos self._app.render() aqui (thread safety).
            pass

    def _on_progress(self, data: dict[str, Any]) -> None:
        visible = data["op"] != "done"
        changed = visible != self._window["visible"]
        if visible:
            # No "start", o texto é sempre sobrescrito (mesmo que vazio) —
            # evita vazar o texto da operação anterior.
            text = data["text"] if data["op"] == "start" else (data["text"] or self._window["text"])
            self._window.update(value=data["value"], maximum=data["maximum"], text=text)
        self._window["visible"] = visible
        if changed:
            self.progressWinVisibleChanged.emit()
        self.progressWinChanged.emit()

    def _on_done(self, data: dict[str, Any]) -> None:
        if data["screen"] is not None:
            self._model.replace(data["screen"])
            self._footer_model.replace(self._app.footer_widgets())
        if data.get("sections") is not None:
            self._sections = data["sections"]
            self.sectionsChanged.emit()
        self._info = {"title": data["title"], "description": data["description"]}
        self.infoChanged.emit()
        self._error = data["error"]
        self.errorChanged.emit()
        if self._window["visible"]:  # o script terminou sem window_done
            self._on_progress({"op": "done"})
        self._set_busy(False)

    def _set_busy(self, busy: bool) -> None:
        if busy != self._busy:
            self._busy = busy
            self.busyChanged.emit()

    # -- chamadas do QML --------------------------------------------------
    @Slot(str, str)
    def setOption(self, key: str, value: str) -> None:
        self._submit(lambda: self._app.set_value(key, value), busy=False)

    @Slot(str)
    def click(self, key: str) -> None:
        if not self._busy:
            self._submit(lambda: self._app.click(key), busy=True)

    @Slot()
    def cancel(self) -> None:
        """Fecha diálogos pendentes e interrompe no próximo passo de progresso."""
        self._app.cancel()
        self.ui.close()

    @Slot(str, "QVariant")
    def answer(self, request_id: str, value: Any) -> None:
        self.ui.resolve(request_id, value)

    @Slot(str)
    def cancelPrompt(self, request_id: str) -> None:
        from ..core.ui import CANCEL_SENTINEL

        self.ui.resolve(request_id, CANCEL_SENTINEL)

    @Slot(str, str, str, str, result=str)
    def validateAnswer(self, kind: str, value: str, minimum: str, maximum: str) -> str:
        return str(self._desktop.validateAnswer(kind, value, minimum, maximum))

    @Slot(str, str)
    def pickFolder(self, token: str, title: str) -> None:
        self._desktop.pickFolder(token, title)

    @Slot(str, str, bool, str, str)
    def pickOpenFile(self, token: str, title: str, multiple: bool, mode: str, filters: str) -> None:
        self._desktop.pickOpenFile(token, title, multiple, mode, filters)

    @Slot(str, result=bool)
    def openLink(self, url: str) -> bool:
        return bool(self._desktop.openLink(url))

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        self._desktop.copyToClipboard(text)

    @Slot()
    def clearOutput(self) -> None:
        self._output = []
        self.outputChanged.emit()

    def shutdown(self) -> None:
        if self._closed:
            return
        self._closed = True
        self.cancel()
        self._jobs.put(None)
        self._thread.join(timeout=2)

    # -- propriedades ------------------------------------------------------
    def _get_title(self) -> str:
        return self._info["title"]

    def _get_description(self) -> str:
        return self._info["description"]

    def _get_widgets(self) -> QObject:
        return self._model

    def _get_footer_widgets(self) -> QObject:
        return self._footer_model

    def _get_sections(self) -> list[dict[str, Any]]:
        return self._sections

    def _get_app_icon(self) -> str:
        return self._app._app_icon or "application-x-executable"

    def _get_app_width(self) -> int:
        return self._app._app_width or 720

    def _get_app_height(self) -> int:
        return self._app._app_height or 700

    def _get_app_menu(self) -> list[list[str]]:
        return [[label, action] for label, action in self._app._app_menu]

    @Slot(str)
    def menuAction(self, action_id: str) -> None:
        """Executa uma ação do menu (enfileira na thread Lua)."""
        self._submit(lambda: self._app.run_menu_action(action_id), busy=True)

    scriptName = Property(str, _get_title, notify=infoChanged)
    scriptDescription = Property(str, _get_description, notify=infoChanged)
    scriptIcon = Property(str, _get_app_icon, notify=infoChanged)
    def _get_icon_file(self) -> str:
        icon = self._app._app_icon
        return icon if icon and icon.startswith("/") else ""

    scriptIconFile = Property(str, _get_icon_file, notify=infoChanged)
    appWidth = Property(int, _get_app_width, notify=infoChanged)
    appHeight = Property(int, _get_app_height, notify=infoChanged)
    appMenu = Property("QVariantList", _get_app_menu, notify=infoChanged)
    sections = Property("QVariantList", _get_sections, notify=sectionsChanged)
    widgets = Property(QObject, _get_widgets, constant=True)
    footerWidgets = Property(QObject, _get_footer_widgets, constant=True)
    busy = Property(bool, lambda self: self._busy, notify=busyChanged)
    errorText = Property(str, lambda self: self._error, notify=errorChanged)
    output = Property(str, lambda self: "\n".join(self._output), notify=outputChanged)
    progressWinVisible = Property(
        bool, lambda self: self._window["visible"], notify=progressWinVisibleChanged)
    progressWinText = Property(str, lambda self: self._window["text"], notify=progressWinChanged)
    progressWinValue = Property(
        float, lambda self: self._window["value"], notify=progressWinChanged)
    progressWinMaximum = Property(
        float, lambda self: self._window["maximum"], notify=progressWinChanged)


def create_lua_engine(script: Path) -> tuple[Any, Any, LuaBridge]:
    """Monta a aplicação e a janela. Usado também nos testes."""
    if script.suffix.lower() != ".lua":
        raise LuaAppError(f"app Lua esperado (.lua), recebido: {script.name}")
    app, engine = new_application(script.stem)
    bridge = LuaBridge(script.resolve())
    if not load_ui(engine, bridge, "lua.qml"):
        raise RuntimeError("falha ao carregar o QML principal")
    bridge.start()
    return app, engine, bridge


@require(lambda script: isinstance(script, Path), "caminho do script")
def launch_lua(script: Path) -> int:
    try:
        app, _engine, bridge = create_lua_engine(script)
    except RuntimeError as exc:
        print(f"erro de interface: {exc}", file=sys.stderr)
        print(_qt_diagnostics(), file=sys.stderr)
        return 2
    app.aboutToQuit.connect(bridge.shutdown)
    return int(app.exec())
