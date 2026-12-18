"""Script de diagnóstico para reproduzir o erro do AppImage."""
import sys
import traceback
from pathlib import Path

sys.path.insert(0, "src")

from kbash.gui.lua_app import create_lua_engine, launch_lua


def main() -> int:
    script = Path("examples/widgets.lua").resolve()
    print(f"=== Carregando: {script} ===")
    try:
        app, engine, bridge = create_lua_engine(script)
        print("=== create_lua_engine OK ===")
        print(f"  app: {app}")
        print(f"  engine: {engine}")
        print(f"  bridge: {bridge}")
        print(f"  rootObjects: {engine.rootObjects()}")
        
        # Tenta acessar propriedades do bridge
        print(f"  bridge.title: {bridge.scriptName}")
        print(f"  bridge.widgets.rowCount: {bridge.widgets.rowCount()}")
        
        print("=== Chamando app.exec() ===")
        app.aboutToQuit.connect(bridge.shutdown)
        return int(app.exec())
    except Exception as exc:
        print(f"=== ERRO: {type(exc).__name__}: {exc} ===")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
