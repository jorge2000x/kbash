# SPEC — kbash

> Runtime de UI (Qt 6 / QML / Kirigami) para apps escritos em Lua.
> O runtime dá **só a interface**; a lógica é Lua e os comandos do sistema são o shell.

Este documento é a fonte da verdade. A API que o autor de apps usa está em
`docs/LUA.md`. Mudar este arquivo é decisão humana: a IA propõe, não edita por conta própria (§7).

## 1. Objetivos e não-objetivos

**Objetivos**
- Escrever um app com tela (campos, botões, diálogos, progresso) em poucas linhas de Lua.
- Reaproveitar controles nativos (Kirigami/Breeze) sem o autor tocar em QML.
- Distribuir um app como AppImage com o `.lua` embutido.

**Não-objetivos**
- Não é um interpretador de shell nem uma linguagem nova: Lua (LuaJIT 2.1, semântica 5.1) via `lupa`.
- Não há PTY/terminal interativo, root (`pkexec`) nem Windows/macOS (só Linux).
- Não há loja nem editor de apps.

## 2. Arquitetura

```
src/kbash/
  core/   Python puro, nunca importa Qt: valores, validacao, ui (Prompt/Answer/Ui), errors, contratos
  lua/    LuaApp (carrega o script, monta a tela, trata botões), diff, widgets, dialogs, check
  gui/    Qt: lua_app (janela + thread), desktop (portal de arquivos, links), ui_qt, app, QML
  cli.py  run | check | atalho `kbash app.lua`
```

Regras:
1. `core/` não importa Qt e não usa `shell=True`.
2. `lua/` não importa Qt; fala com a GUI pela interface `Ui` e por um callback `emit`.
3. Todo código Lua roda numa **única thread de trabalho** (não reentrante). A thread da GUI só aplica a tela pronta.
4. `os.exit` é bloqueado e `print` vai para o log da tela.
5. Os controles QML ficam em `gui/qml/kirigami/kbash/`; só existe a implementação Kirigami (módulo `org.kde.kirigami` do sistema, sem versão no import).

## 3. Modelo de app

Um app declara `app(título, descrição)`, o estado `estado` e `tela()`, que devolve uma tabela de widgets.
O runtime desenha, grava `estado.<bind>` quando o usuário edita, e chama `tela()` de novo.

- Valores iniciais: no primeiro desenho `estado.<bind>` é `nil`; o runtime grava o padrão e redesenha uma vez.
- A chave de cada widget é `tipo:bind` (ou `tipo:rótulo`), única; repetidas ganham sufixo.
- O redesenho é **por diferença de chaves** (`lua/diff.py`): o modelo insere, remove e atualiza no lugar, e o campo em edição não perde foco nem texto.
- `nil` e `false` na tabela são ignorados. `tela()` não pode abrir diálogos.
- Valores inválidos (número, data, hora) mostram erro no campo e não chegam ao `estado`.
- Botões e `changed` rodam na thread de trabalho e podem abrir diálogos (`confirm`, `ask*`, `pick*`, `show_text`), `notify`, log e janela de progresso.
- Erro Lua num botão vira mensagem na tela e o app continua; erro ao carregar ou em `tela()` mostra a tela de erro.
- Cancelar o progresso interrompe o botão no próximo `window_update`.

## 4. Validação de valores (`core/valores.py`)

- `number`/`slider`: inteiro ou decimal finito, só dígitos ASCII (sem `nan`, `inf`, `_`), dentro de `min`/`max`.
- `date`: `AAAA-MM-DD` real. `time`: `HH:MM` de 00:00 a 23:59.
- Link: só `http`/`https`, com host, sem espaço nem caracteres de controle.

## 5. CLI e códigos de saída

| Comando | Efeito |
|---|---|
| `kbash app.lua` / `kbash run app.lua` | abre a janela |
| `kbash check app.lua` | carrega o script, desenha a tela uma vez e imprime o resumo |
| (sem argumentos) | abre `$APPDIR/payload/script.lua` se existir; senão mostra o uso e sai com 2 |

Códigos: `0` ok · `2` app inválido ou uso errado · `130` interrompido.

## 6. Empacotamento

`tools/build-appimage.sh` gera o AppImage (Python, PySide6, lupa, Kirigami e Breeze embutidos).
`PAYLOAD=app.lua` embute o app em `payload/script.lua`; o padrão é `examples/sober.lua`.
O workflow `appimage.yml` constrói as variantes limpa e embutida e roda uma verificação de fumaça
(`check` dos exemplos e a janela em modo offscreen).

## 7. Desenvolvimento assistido por IA

Regra de ouro: **humano aprova a spec; máquina verifica; IA só implementa.**

- Mudança na spec é proposta ao humano, nunca feita por conta própria.
- Não editar `tests/` nem `INVARIANTS.md` no mesmo commit que `src/`.
- Função pública nova: type hints completos e ao menos um contrato (`require`/`ensure` de `core/contratos.py`) ou uma propriedade Hypothesis.
- Proibido para fazer o portão passar: `# type: ignore` sem código e motivo, `except Exception: pass`, reduzir `max_examples`, desligar propriedade, remover `assert`. Teste que parece errado: parar e explicar.
- Mutante sobrevivente exige teste que o mate; equivalente leva `# pragma: no mutate` com o motivo.

## 8. Verificação

`tools/verificar.sh` roda o que o CI roda e uma tarefa só está pronta com ele verde:

1. `ruff` (repo inteiro);
2. `pyright` em `src/kbash/core`;
3. `pytest` (a GUI roda em `QT_QPA_PLATFORM=offscreen` e é pulada sem Kirigami);
4. `crosshair` nos contratos (`lua.diff.operations`);
5. `mutmut` em `core/valores.py`, `core/validacao.py` e `lua/diff.py`.

`tools/testes-extras.sh` roda as métricas radon (ratchet contra `tools/metricas-baseline.json`) e os testes de GUI.
Os invariantes verificados estão em `INVARIANTS.md`.
