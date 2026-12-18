"""Base da GUI: aplicação Qt, estilo, tema e carga do QML (só Kirigami).

Sem o módulo ``org.kde.kirigami`` no sistema, o runtime erra alto com diagnóstico.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .. import __version__


__all__ = [
    "KIRIGAMI_VERSION",
    "QML_IMPORT_NAME",
    "icone_do_bundle",
    "kirigami_available",
    "new_application",
    "qml_dir",
]

QML_IMPORT_NAME = "kbash"
#: O Kirigami se importa SEM versão (`import org.kde.kirigami as Kirigami`):
#: `3.0` não existe nas builds testadas (KF6 6.30 expõe até `2.20`).
KIRIGAMI_VERSION = ""
#: Única implementação dos controles.
KIT = "kirigami"


def _breeze_disponivel() -> bool:
    """O módulo QML org.kde.breeze está num caminho de import? (não carrega nada)."""
    caminhos = [c for c in os.environ.get("QML2_IMPORT_PATH", "").split(os.pathsep) if c]
    # Adiciona caminhos padrão para diferentes arquiteturas
    caminhos += [
        "/usr/lib/x86_64-linux-gnu/qt6/qml",
        "/usr/lib/aarch64-linux-gnu/qt6/qml",
        "/usr/lib64/qt6/qml",
        "/usr/lib/qt6/qml",
    ]
    # Tenta obter o caminho via QLibraryInfo se PySide6 estiver disponível
    try:
        from PySide6.QtCore import QLibraryInfo
        qml_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.QmlImportsPath)
        if qml_path:
            caminhos.append(qml_path)
    except ImportError:
        pass
    return any((Path(c) / "org" / "kde" / "breeze" / "qmldir").is_file() for c in caminhos)


def _style() -> str:
    """Breeze (org.kde.breeze, o estilo QQC2) para parecer KDE nativo.

    Respeita QT_QUICK_CONTROLS_STYLE se já estiver definido e não vazio.
    Sem o módulo Breeze, cai para Basic em vez de deixar o QML quebrar.
    """
    style = os.environ.get("QT_QUICK_CONTROLS_STYLE", "")
    if style:
        return style
    return "org.kde.breeze" if _breeze_disponivel() else "Basic"

#: Piso da fonte base, em pt. Sem o tema de plataforma do KDE, o Qt cai em
#: ~9 pt (12 px) e os botões/títulos do Kirigami ficam pequenos. Se o sistema
#: der mais que isso, prevalece o do sistema.
FONTE_MINIMA_PT = 11.0


def _fonte_base(app: Any) -> None:
    """Aplica o piso de fonte base (ver FONTE_MINIMA_PT)."""
    fonte = app.font()
    tamanho = fonte.pointSizeF()
    if tamanho > 0 and tamanho < FONTE_MINIMA_PT:
        fonte.setPointSizeF(FONTE_MINIMA_PT)
        app.setFont(fonte)


_PROBE = """
import QtQuick
import org.kde.kirigami as Kirigami
QtObject { property color probe: Kirigami.Theme.textColor }
"""


def qml_dir() -> Path:
    return Path(__file__).resolve().parent / "qml"


ICONE_RELATIVO_AO_BUNDLE = Path("usr/share/icons/hicolor/scalable/apps/kbash.svg")


def icone_do_bundle(environ: Mapping[str, str] | None = None) -> Path | None:
    """Caminho do ícone SVG embutido no AppImage, ou None fora dele ou sem o arquivo."""
    env = os.environ if environ is None else environ
    appdir = env.get("APPDIR", "")
    if not appdir:
        return None
    arquivo = Path(appdir) / ICONE_RELATIVO_AO_BUNDLE
    return arquivo if arquivo.is_file() else None


def kirigami_available(engine: Any = None, version: str = KIRIGAMI_VERSION) -> bool:
    """``True`` se o módulo ``org.kde.kirigami`` carrega nesta máquina.

    Faz um *probe* de verdade: compila e instancia um ``QtObject`` que importa
    o Kirigami. Precisa de QGuiApplication (com QCoreApplication o processo
    aborta) e do PySide6 da distro (o do pip não carrega o Kirigami do sistema).
    """
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtCore import QUrl
    from PySide6.QtQml import QQmlComponent, QQmlEngine

    if QGuiApplication.instance() is None:
        raise RuntimeError("kirigami_available precisa de QGuiApplication viva")
    local_engine = None
    try:
        if engine is None:
            local_engine = QQmlEngine()
        probe = QQmlComponent(engine or local_engine)
        probe_text = (
            _PROBE if not version
            else _PROBE.replace(
                "import org.kde.kirigami as Kirigami",
                f"import org.kde.kirigami {version} as Kirigami",
            )
        )
        probe.setData(probe_text.encode("utf-8"), QUrl("qrc:/rt-probe.qml"))
        if probe.isError():
            import sys as _sys
            print(f"kirigami probe error: {probe.errorString()}", file=_sys.stderr)
            return False
        result = probe.create()
        if result is None:
            import sys as _sys
            print(f"kirigami probe create failed: {probe.errorString()}", file=_sys.stderr)
        return result is not None
    finally:
        del local_engine


def new_application(name: str) -> tuple[Any, Any]:
    """``QGuiApplication`` + engine com estilo, ícone e fonte; exige o Kirigami."""
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtQml import QQmlApplicationEngine

    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", _style())
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    app.setApplicationName(name)
    app.setApplicationDisplayName("kbash")
    app.setOrganizationName("kbash")
    app.setApplicationVersion(__version__)
    icone = icone_do_bundle()
    app.setWindowIcon(QIcon(str(icone)) if icone is not None else QIcon.fromTheme("system-software-install"))
    _fonte_base(app)
    engine = QQmlApplicationEngine()
    # só existe a fachada Kirigami; sem o módulo no sistema, erro alto
    # antes de criar a ponte (que já ligaria timer e threads).
    if not kirigami_available(engine):
        raise RuntimeError(
            "Kirigami indisponível. Verifique o log acima para o erro real do QML. "
            + _qt_diagnostics()
        )
    return app, engine


def load_ui(engine: Any, bridge: Any, main: str) -> list[Any]:
    """Aponta os import paths, expõe ``bridge`` e ``theme`` e carrega o QML ``main``."""
    from PySide6.QtCore import QUrl

    # qml/kirigami — os controles (módulo kbash)
    engine.addImportPath(str(qml_dir() / KIT))
    theme = _create_theme(engine, KIT)
    engine.rootContext().setContextProperty("theme", theme)
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.load(QUrl.fromLocalFile(str(qml_dir() / main)))
    return engine.rootObjects()


def _create_theme(engine: Any, kit: str) -> Any:
    """Carrega o Theme.qml dos controles.

    Define parent = engine ANTES de retornar, para que o theme não seja
    coletado pelo GC quando este component (QQmlComponent) sair de escopo.
    """
    from PySide6.QtCore import QUrl
    from PySide6.QtQml import QQmlComponent

    component = QQmlComponent(engine, QUrl.fromLocalFile(str(qml_dir() / kit / "kbash" / "Theme.qml")))
    theme = component.create()
    if theme is None:
        raise RuntimeError(f"não foi possível carregar {kit}/kbash/Theme.qml: {component.errorString()}")
    theme.setParent(engine)
    return theme


def _qt_diagnostics() -> str:
    """Diz qual PySide6/Qt está em uso — o culpado usual é o do pip."""
    try:
        import PySide6
        from PySide6.QtCore import qVersion
    except ImportError as exc:
        return f"diagnóstico: PySide6 não importável ({exc})"
    return (
        f"diagnóstico: PySide6 em {PySide6.__file__}, Qt {qVersion()} "
        "(precisa ser o da distro para carregar o Kirigami do sistema)"
    )

