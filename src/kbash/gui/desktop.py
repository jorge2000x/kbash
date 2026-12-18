"""Serviços de desktop da janela: seletor de arquivos (portal), links, área de transferência.

Usado pelo ``lua.qml`` através de :class:`~kbash.gui.lua_app.LuaBridge`. Tudo roda na thread da GUI.
"""

from __future__ import annotations


from PySide6.QtCore import QObject, QTimer, Signal, Slot

from ..core.valores import is_allowed_link
from ..core.validacao import erro_de_entrada

__all__ = ["Desktop"]

#: §10.1 — portal de arquivos no session bus (constantes separadas
#: para os testes apontarem um serviço mockado sem UI).
PORTAL_SERVICE = "org.freedesktop.portal.Desktop"
PORTAL_PATH = "/org/freedesktop/portal/desktop"
PORTAL_IFACE = "org.freedesktop.portal.FileChooser"
PORTAL_REQUEST_IFACE = "org.freedesktop.portal.Request"
#: tempo máximo esperando a resposta do portal antes de liberar o pedido
PORTAL_TIMEOUT_MS = 120_000
#: Slot string no formato do Qt (`1 + nome + tipos normalizados`).
#: Medido: `uint` faz o connect retornar False; `int` casa
#: (o QtDBus converte o uint32 do signal na entrega).
#: O portal manda o código como `uint32` (`u`). Um slot `int` não recebe
#: esse sinal: o Qt não entrega e nada aparece no log (bug de cancelar).
PORTAL_RESPONSE_SLOT = "1_on_portal_response(uint,QVariantMap)"


def _portal_service_available() -> bool:
    """Session bus conectado com o portal registrado? (§10.1)"""
    from PySide6.QtDBus import QDBusConnection

    try:
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected():
            return False
        registered = bus.interface().isServiceRegistered(PORTAL_SERVICE)
        return bool(registered.value())
    except Exception:
        return False


def _log_portal(message: str) -> None:
    """Diagnóstico do portal no stderr (cai no log de erro do AppImage)."""
    import sys

    print(f"kbash portal: {message}", file=sys.stderr, flush=True)



class Desktop(QObject):
    """Seletor de arquivos nativo (portal), link no navegador, clipboard e validação de respostas."""

    notifyRaised = Signal(str, str)
    #: (token, caminhos); vazio = cancelado/falha
    filePicked = Signal(str, "QStringList")

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        # um pedido por vez (o diálogo do portal é modal)
        self._portal_token: str | None = None
        self._portal_conn: tuple | None = None
        # se o portal nunca responder, o pedido não pode travar os próximos
        self._portal_watchdog = QTimer(self)
        self._portal_watchdog.setSingleShot(True)
        self._portal_watchdog.setInterval(PORTAL_TIMEOUT_MS)
        self._portal_watchdog.timeout.connect(self._on_portal_timeout)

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
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        opened = bool(QDesktopServices.openUrl(QUrl(url.strip())))
        if not opened:
            self.notifyRaised.emit("não foi possível abrir o link no navegador", "warn")
        return opened

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        from PySide6.QtGui import QGuiApplication

        app = QGuiApplication.instance()
        if app is not None:
            app.clipboard().setText(text)

    # -- portal de arquivos (§10.1) ----------------------------------
    @Slot(str, str)
    def pickFolder(self, token: str, title: str) -> None:
        """Abre o seletor de pastas nativo (portal `OpenFile` + `directory`)."""
        self._portal_open("folder", token, title, {"directory": True})

    @Slot(str, str, bool)
    def pickOpenFile(self, token: str, title: str, multiple: bool) -> None:
        """Abre o seletor de arquivos nativo (portal `OpenFile`, sem filtro:
        o QtDBus não expressa a estrutura aninhada `a(sa(su))` a partir
        de Python, então o portal mostra todos os arquivos)."""
        self._portal_open("open", token, title, {"multiple": bool(multiple)})

    @Slot(str, str, str)
    def pickSaveFile(self, token: str, title: str, name: str) -> None:
        """Abre o salvamento nativo (portal `SaveFile`)."""
        self._portal_open("save", token, title, {"current_name": str(name or "")})
    def _portal_open(self, kind: str, token: str, title: str, options: dict[str, object]) -> None:
        """Chama o portal de forma assíncrona e assina a resposta.

        Falha graciosamente (aviso + resultado vazio). O `call`
        bloqueante congelaria a thread da GUI enquanto o backend
        do portal inicializa; `asyncCall` + watcher não.
        """
        from PySide6.QtDBus import (
            QDBusConnection,
            QDBusMessage,
            QDBusPendingCallWatcher,
        )

        if self._portal_token is not None:
            # antes ignorava em silêncio, e o botão parecia quebrado
            self.notifyRaised.emit("já há uma seleção de arquivo aberta", "warn")
            _log_portal(f"pedido {token!r} ignorado: {self._portal_token!r} ainda pendente")
            return

        def fail() -> None:
            _log_portal(f"portal indisponível para {token!r}")
            self.notifyRaised.emit("seleção de arquivos indisponível (portal)", "warn")
            self.filePicked.emit(token, [])

        try:
            bus = QDBusConnection.sessionBus()
            if not _portal_service_available():
                fail()
                return
        except Exception:
            fail()
            return
        method = {"folder": "OpenFile", "open": "OpenFile", "save": "SaveFile"}.get(kind, "OpenFile")
        try:
            # mensagem montada à mão: QDBusInterface.asyncCall desta
            # build só aceita o nome do método, sem argumentos
            message = QDBusMessage.createMethodCall(PORTAL_SERVICE, PORTAL_PATH, PORTAL_IFACE, method)
            message.setArguments(["", str(title), dict(options)])
            watcher = QDBusPendingCallWatcher(bus.asyncCall(message), self)
        except Exception:
            fail()
            return
        self._portal_token = token
        self._portal_watchdog.start()
        _log_portal(f"pedido {token!r} enviado ({method})")
        watcher.finished.connect(self._on_portal_call_done)

    def _on_portal_call_done(self, watcher: object) -> None:
        """Resposta (handle) da chamada ao portal; assina o `Response`."""
        from PySide6.QtDBus import QDBusConnection, QDBusMessage

        watcher.deleteLater()
        token = self._portal_token
        if token is None:
            return
        fail = False
        handle_path = ""
        try:
            reply = watcher.reply()
            if reply.type() != QDBusMessage.MessageType.ReplyMessage or not reply.arguments():
                fail = True
            else:
                handle = reply.arguments()[0]
                handle_path = handle.path() if hasattr(handle, "path") else str(handle)
        except Exception:
            fail = True
        if fail or not handle_path:
            _log_portal(f"resposta inválida do portal para {token!r}")
            self._portal_watchdog.stop()
            self._portal_token = None
            self.notifyRaised.emit("seleção de arquivos indisponível (portal)", "warn")
            self.filePicked.emit(token, [])
            return
        try:
            bus = QDBusConnection.sessionBus()
            connected = bus.connect("", handle_path, PORTAL_REQUEST_IFACE,
                                    "Response", self, PORTAL_RESPONSE_SLOT)
        except Exception:
            connected = False
        if not connected:
            _log_portal(f"não consegui assinar Response em {handle_path}")
            self._portal_watchdog.stop()
            self._portal_token = None
            self.notifyRaised.emit("seleção de arquivos indisponível (portal)", "warn")
            self.filePicked.emit(token, [])
            return
        self._portal_conn = ("", handle_path, PORTAL_REQUEST_IFACE, "Response")

    @Slot("uint", "QVariantMap")
    def _on_portal_response(self, response: int, results: dict) -> None:
        """Resposta do portal: `0` = ok com `uris`; o resto é cancelado."""
        from PySide6.QtCore import QUrl

        self._portal_watchdog.stop()
        token, self._portal_token = self._portal_token, None
        conn, self._portal_conn = self._portal_conn, None
        _log_portal(f"resposta {response} para {token!r}")
        if conn is not None:
            try:
                from PySide6.QtDBus import QDBusConnection

                QDBusConnection.sessionBus().disconnect(*conn, self, PORTAL_RESPONSE_SLOT)
            except (RuntimeError, TypeError) as exc:  # já desconectado: só registra
                _log_portal(f"desconexão do portal ignorada: {exc}")
        if token is None:
            return
        paths: list[str] = []
        if response == 0 and isinstance(results, dict):
            uris = results.get("uris", [])
            if isinstance(uris, (list, tuple)):
                for uri in uris:
                    text = str(uri)
                    local = QUrl(text).toLocalFile()
                    paths.append(local if local else text)
        self.filePicked.emit(token, paths)

    def _on_portal_timeout(self) -> None:
        """O portal não respondeu no prazo: libera o pedido para o próximo clique."""
        token, self._portal_token = self._portal_token, None
        conn, self._portal_conn = self._portal_conn, None
        _log_portal(f"sem resposta do portal em {PORTAL_TIMEOUT_MS // 1000}s para {token!r}")
        if conn is not None:
            try:
                from PySide6.QtDBus import QDBusConnection

                QDBusConnection.sessionBus().disconnect(*conn, self, PORTAL_RESPONSE_SLOT)
            except (RuntimeError, TypeError) as exc:  # já desconectado: só registra
                _log_portal(f"desconexão do portal ignorada: {exc}")
        if token is None:
            return
        self.notifyRaised.emit("a janela de seleção não respondeu; tente de novo", "warn")
        self.filePicked.emit(token, [])
