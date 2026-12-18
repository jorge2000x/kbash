# kbash

Runtime que dá só a **interface** (Qt 6 / QML / Kirigami). A lógica do app é um
script **Lua**, e os comandos do sistema são chamados pelo shell dentro dele.
Você declara a tela (campos, botões, grupos) numa função `tela()` e o runtime
desenha, valida e redesenha quando o estado muda.

- `docs/LUA.md`: a API completa (widgets, diálogos, estado, shell).
- `examples/`: `widgets.lua` (todos os widgets), `servico.lua`, `sober.lua`.

Uso:

    kbash examples/widgets.lua            # abre a janela
    kbash run examples/widgets.lua        # o mesmo
    kbash check examples/widgets.lua      # só valida (exit 0 ou 2)

O AppImage pode embutir um app (`payload/script.lua`): sem argumentos, abre esse app.

Testes: `pytest` (a GUI roda com `QT_QPA_PLATFORM=offscreen` e exige o Kirigami).
Portão completo: `tools/verificar.sh`.

Documentação: `docs/LUA.md` (API), `SPEC.md` (arquitetura e regras), `AGENTS.md`/`CLAUDE.md`
(desenvolvimento) e `INVARIANTS.md` (o que os testes garantem).
