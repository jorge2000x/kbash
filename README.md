# kbash

Runtime de interface gráfica (Qt 6 / QML / Kirigami) para scripts **Lua** no Linux.
A lógica do app e os comandos do sistema ficam no script Lua; o `kbash` cuida da janela, dos campos, dos diálogos e da barra de progresso.

## Uso

```bash
kbash app.lua         # abre a janela (atalho para `run`)
kbash run app.lua     # abre a janela
kbash check app.lua   # valida o script e renderiza tela() uma vez (exit 0 ou 2)
```

Sem argumentos, se `$APPDIR/payload/script.lua` existir (AppImage com app embutido), ele é aberto automaticamente. Caso contrário, o programa imprime o uso em `stderr` e sai com código `2`.

Códigos de saída: `0` sucesso · `2` script inválido, uso incorreto ou GUI indisponível · `130` interrompido (`KeyboardInterrupt`).

## Requisitos

- Linux com Python `>= 3.11`
- `lupa>=2.6` (LuaJIT 2.1, semântica Lua 5.1)
- PySide6 e módulo QML `org.kde.kirigami` **do sistema** (o PySide6 instalado via pip em `~/.local` é removido do `sys.path` na partida por `_startup.py`; use `RT_ALLOW_USER_SITE=1` para desativar)
- Opcional: módulo `org.kde.breeze` (sem ele, o estilo cai para `Basic`)

## Exemplos

Em `examples/`:
- `widgets.lua`: demonstra todos os widgets, diálogos e janela de progresso.
- `servico.lua` e `sober.lua`: exemplos práticos de uso.

## Desenvolvimento e testes

```bash
pip install -e ".[dev]"
tools/verificar.sh               # ruff, pyright (core), pytest (sem GUI), crosshair e mutmut
PULAR_MUTMUT=1 tools/verificar.sh
tools/testes-extras.sh           # métricas radon e testes de GUI (QT_QPA_PLATFORM=offscreen)
```

## Estrutura

```text
src/kbash/
  main.py / _startup.py  entrada e bloqueio do PySide6/shiboken6 do user site
  cli.py                 run, check, atalho `kbash app.lua` e AppImage embutido
  core/                  Python puro (sem Qt): contratos, erros, Prompt/Answer/Ui, valores
  lua/                   LuaApp, widgets, diálogos, diff por chave e check
  gui/                   PySide6/QML: ponte com thread de trabalho, portal XDG e controles Kirigami
```

## Documentação

- `docs/LUA.md`: API completa para quem escreve apps em Lua.
- `SPEC.md`: arquitetura, decisões técnicas e limitações conhecidas.
- `INVARIANTS.md`: propriedades verificadas pelos testes.
- `AGENTS.md`: guia curto para desenvolvimento no repositório.

## Licença

GNU GPL v3 — veja o arquivo `LICENSE`.
