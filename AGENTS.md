# Guia de desenvolvimento (`AGENTS.md`)

Instruções curtas para trabalhar neste repositório (humanos ou agentes).

## Fronteiras

- `src/kbash/core/` e `src/kbash/lua/` **não importam Qt**.
- Não use `shell=True` em Python; passe argumentos como lista.
- Em QML, importe `org.kde.kirigami` **sem versão**.
- Lógica de app e comandos do sistema pertencem ao script Lua, não ao runtime Python.

## Fluxo de mudança

- Faça commits pequenos e escopo focado.
- Separe mudanças de teste (`tests/`) das mudanças de implementação (`src/`) quando for conveniente revisar o comportamento isoladamente.
- Toda função pública nova em `core/` e `lua/` deve ter type hints (Python `>= 3.11`).
- Evite `# type: ignore` sem motivo/código e `except Exception: pass`.
- Se um teste ou invariante divergir do código real, corrija a causa ou documente explicitamente a divergência em vez de mascarar o teste.

## Comandos úteis

```bash
# Validação principal
tools/verificar.sh

# Sem mutmut (mais rápido)
PULAR_MUTMUT=1 tools/verificar.sh

# Métricas e testes de GUI (exige Kirigami do sistema)
QT_QPA_PLATFORM=offscreen PYTHONNOUSERSITE=1 tools/testes-extras.sh

# Testar um script Lua sem abrir janela
kbash check examples/widgets.lua
```
