# Arquitetura (`SPEC.md`)

O `kbash` é um runtime fino de interface Qt 6 / QML / Kirigami para scripts Lua no Linux. Ele não implementa linguagem nova, executor de shell, PTY nem elevação de privilégios.

## Camadas

```text
src/kbash/
  core/   Python puro (sem Qt): valores, Prompt/Answer/Ui, KbashError, contratos
  lua/    Python puro (sem Qt): LuaApp, widgets, diálogos, diff por chave, check
  gui/    PySide6/QML: LuaBridge, WidgetModel, Desktop (portal XDG), QtUi e QML Kirigami
  cli.py  CLI: run, check, atalho `kbash app.lua` e payload de AppImage
```

Regras de fronteira:
1. `core/` e `lua/` nunca importam Qt.
2. Todo código Lua roda em uma única thread de trabalho (`kbash-lua`) dentro de `LuaBridge`. A thread da GUI só recebe sinais enfileirados e aplica o diff no `WidgetModel`.
3. `os.exit` é substituído por erro Lua; `print` é redirecionado para o log da tela.
4. Os controles QML em `gui/qml/kirigami/kbash/` usam `import org.kde.kirigami` **sem versão**.

## Fluxo de execução e redesenho

1. `LuaBridge` inicia a thread de trabalho e enfileira `LuaApp.load(script)`.
2. Após cada job (`load`, `set_value` ou `click`), `_run_job()` chama `LuaApp.render()` e emite o sinal `done` com a lista de `Widget`, metadados e erro (se houver).
3. `WidgetModel.replace()` aplica as operações calculadas por `lua/diff.py::operations(old, new)` para inserir, remover ou atualizar linhas no lugar, preservando foco e texto dos campos ativos.
4. As chaves de widget seguem `tipo:bind` (ou `tipo:rótulo` para itens sem `bind`); colisões recebem sufixo `#2`, `#3`, etc.

## Validação (`core/valores.py`)

- `number` / `slider`: inteiro ou decimal finito apenas com dígitos ASCII (`nan`, `inf`, `_` e dígitos Unicode são recusados).
- `date`: `AAAA-MM-DD` real via `datetime.date.fromisoformat`.
- `time`: `HH:MM` de `00:00` a `23:59` via `datetime.time.fromisoformat`.
- `link`: apenas `http://` ou `https://` com hostname válido via `urllib.parse.urlsplit`, sem espaços e sem caracteres de controle ASCII/C1.

## Empacotamento e CI

- `tools/build-appimage.sh` gera o AppImage com Python, PySide6, lupa, Kirigami e Breeze. `PAYLOAD=app.lua` define o script embutido em `payload/script.lua` (padrão: `examples/sober.lua`).
- `tools/verificar.sh` executa `ruff`, `pyright` (escopo: `src/kbash/core`), `pytest` (exceto GUI), `crosshair` (`kbash.lua.diff.operations`) e `mutmut` (`core/valores.py` e `lua/diff.py`).
- `tools/testes-extras.sh` executa `tools/metricas.py` (radon) e `tests/test_lua_gui.py`.

## CLI

| Comando | Ação |
|---|---|
| `kbash app.lua` / `kbash run app.lua` | Abre a janela |
| `kbash check app.lua` | Carrega o script e chama `tela()` uma vez |
| `kbash` (sem argumentos) | Abre `$APPDIR/payload/script.lua` se existir; caso contrário sai com `2` |

Códigos de saída: `0` ok · `2` erro de entrada/app/GUI · `130` interrompido.
