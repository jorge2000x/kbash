"""Serviços de desktop da janela: seletor de arquivos (portal XDG), links, área de transferência.

Usado pelo ``lua.qml`` através de :class:`~kbash.gui.lua_app.LuaBridge`. Tudo roda na thread da GUI.
"""

from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, QUrl, Signal, Slot
from PySide6.QtDBus import QDBusConnection, QDBusMessage, QDBusPendingCallWatcher
from PySide6.QtGui import QDesktopServices, QGuiApplication

from ..core.valores import erro_de_entrada, is_allowed_link

__all__ = ["Desktop"]

PORTAL_SERVICE = "org.freedesktop.portal.Desktop"
PORTAL_PATH = "/org/freedesktop/portal/desktop"
PORTAL_FILE_CHOOSER = "org.freedesktop.portal.FileChooser"
PORTAL_REQUEST = "org.freedesktop.portal.Request"
#: o portal manda o código como ``uint32``; um slot ``int`` não receberia o sinal.
RESPONSE_SLOT = "1_on_portal_response(uint,QVariantMap)"
#: se o portal nunca responder, o pedido não pode travar os próximos.
PORTAL_TIMEOUT_MS = 120_000
UNAVAILABLE = "seleção de arquivos indisponível (portal)"


class Desktop(QObject):
    """Seletor de arquivos nativo, link no navegador, clipboard e validação de respostas."""

    notifyRaised = Signal(str, str)
    #: (token, caminhos); vazio = cancelado ou falha
    filePicked = Signal(str, "QStringList")

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._token: str | None = None  # um pedido por vez: o diálogo do portal é modal
        self._connection: tuple[str, str, str, str] | None = None
        self._watchdog = QTimer(self)
        self._watchdog.setSingleShot(True)
        self._watchdog.setInterval(PORTAL_TIMEOUT_MS)
        self._watchdog.timeout.connect(self._on_timeout)

    @Slot(str, str, str, str, result=str)
    def validateAnswer(self, kind: str, value: str, minimum: str, maximum: str) -> str:
        """Erro de uma resposta number/date/time; ``""`` se válida (o diálogo só fecha com valor bom)."""
        if kind not in ("number", "date", "time"):
            return "tipo de resposta desconhecido"
        return erro_de_entrada(kind, value, minimum, maximum)

    @Slot(str, result=bool)
    def openLink(self, url: str) -> bool:
        """Abre o endereço no navegador padrão. Só ``http``/``https``."""
        if not is_allowed_link(url):
            self.notifyRaised.emit(f"link recusado (só http/https): {url}", "error")
            return False
        opened = bool(QDesktopServices.openUrl(QUrl(url.strip())))
        if not opened:
            self.notifyRaised.emit("não foi possível abrir o link no navegador", "warn")
        return opened

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        QGuiApplication.clipboard().setText(text)

    @Slot(str, str)
    def pickFolder(self, token: str, title: str) -> None:
        self._open(token, title, {"directory": True})

    @Slot(str, str, bool)
    def pickOpenFile(self, token: str, title: str, multiple: bool) -> None:
        # sem filtro: o QtDBus não expressa o ``a(sa(su))`` do portal a partir de Python
        self._open(token, title, {"multiple": bool(multiple)})

    def _open(self, token: str, title: str, options: dict[str, object]) -> None:
        """Chama o portal sem bloquear a GUI e espera o sinal ``Response``."""
        if self._token is not None:
            # Já há um pedido pendente. Em vez de só avisar (o QML ficaria
            # esperando para sempre pela resposta deste token), cancela o
            # novo pedido explicitamente.
            self.notifyRaised.emit("já há uma seleção de arquivo aberta", "warn")
            self.filePicked.emit(token, [])
            return
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected() or not bus.interface().isServiceRegistered(PORTAL_SERVICE).value():
            self.notifyRaised.emit(UNAVAILABLE, "warn")
            self.filePicked.emit(token, [])
            return
        message = QDBusMessage.createMethodCall(PORTAL_SERVICE, PORTAL_PATH, PORTAL_FILE_CHOOSER, "OpenFile")
        message.setArguments(["", title, options])
        watcher = QDBusPendingCallWatcher(bus.asyncCall(message), self)
        watcher.finished.connect(self._on_call_done)
        self._token = token
        self._watchdog.start()

    def _on_call_done(self, watcher: QDBusPendingCallWatcher) -> None:
        """A chamada devolve o caminho do pedido; assina o ``Response`` dele."""
        watcher.deleteLater()
        reply = watcher.reply()
        arguments = reply.arguments() if reply.type() == QDBusMessage.MessageType.ReplyMessage else []
        handle = arguments[0] if arguments else None
        path = handle.path() if hasattr(handle, "path") else str(handle or "")
        connection = ("", path, PORTAL_REQUEST, "Response")
        if self._token is None:
            return
        if not path or not QDBusConnection.sessionBus().connect(*connection, self, RESPONSE_SLOT):
            self._finish([], UNAVAILABLE)
            return
        self._connection = connection

    @Slot("uint", "QVariantMap")
    def _on_portal_response(self, response: int, results: dict) -> None:
        """``0`` = ok com ``uris``; qualquer outro código é cancelamento."""
        uris = results.get("uris", []) if response == 0 else []
        self._finish([QUrl(str(uri)).toLocalFile() or str(uri) for uri in uris])

    def _on_timeout(self) -> None:
        self._finish([], "a janela de seleção não respondeu; tente de novo")

    def _finish(self, paths: list[str], warning: str = "") -> None:
        self._watchdog.stop()
        if self._connection is not None:
            QDBusConnection.sessionBus().disconnect(*self._connection, self, RESPONSE_SLOT)
            self._connection = None
        token, self._token = self._token, None
        if token is None:
            return
        if warning:
            self.notifyRaised.emit(warning, "warn")
        self.filePicked.emit(token, paths)
