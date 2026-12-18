# AGENTS.md — regras de desenvolvimento (base: SPEC.md)

Leia `SPEC.md` antes de qualquer tarefa e cite a seção que está implementando.

- Trabalhe **um passo por vez**. Não altere código fora do escopo pedido.
- `core/` e `lua/` **nunca importam Qt** (SPEC.md §2). Python puro, testável sem display.
- Escreva testes junto com o código (em commit próprio, ver `CLAUDE.md`); rode `pytest` antes de concluir.
- Nunca use `shell=True`; monte argumentos como lista.
- Python ≥ 3.11, com type hints em todo código novo.
- O runtime só dá UI: lógica de app e comandos ficam no Lua e no shell. Não recrie parser, executor nem protocolo.
- Se a spec estiver ambígua ou errada, **pare e proponha a mudança** em vez de improvisar.
- Commits pequenos, um por etapa funcional.

## Convenções

- Comandos: `pytest`, `kbash check app.lua`, `tools/verificar.sh` (portão).
- Testes de GUI: `QT_QPA_PLATFORM=offscreen`, com o PySide6 **da distro** (o do pip não carrega o Kirigami do sistema; `PYTHONNOUSERSITE=1`).
- Entry point: `kbash` (`python -m kbash`, que passa pela trava do interpretador em `main.py`).
- Erros do app Lua são `LuaAppError` (subclasse de `KbashError`); a CLI imprime e sai com 2.
- Kirigami: `import org.kde.kirigami` **sem versão**. Nem todo `Kirigami.X` existe: verifique no runtime antes de usar
  (verificados: ApplicationWindow, Page, PasswordField, Dialog, Icon, Heading, InlineMessage, Action, OverlaySheet;
  botões, campos, combos, switches e barras são QtQuick.Controls ou controles próprios).
