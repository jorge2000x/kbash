# Apps Lua

O runtime dá só a tela. Lógica e comandos são Lua (LuaJIT, Lua 5.1) e shell.

```lua
app("Título", "descrição")

estado = { nome = "ana" }          -- o que os campos leem e gravam

function tela()                    -- redesenhada após cada campo ou botão
  return {
    input  { "Nome", bind = "nome" },
    button { "Cumprimentar", run = function() notify("oi " .. estado.nome) end },
  }
end
```

Rodar: `kbash app.lua` (ou `kbash run app.lua`) · validar: `kbash check app.lua` (sai com 0, ou 2 se o app é inválido).

Exemplos em `examples/`: `widgets.lua` (todos os widgets), `servico.lua`, `sober.lua`.

## Widgets

| Widget | Valor em `estado.<bind>` |
|---|---|
| `input`, `input_password`, `input_text`, `input_path`, `input_file`, `input_date`, `input_time` | texto |
| `input_number` (`min`, `max`), `slider` (`min`, `max`, `step`) | número |
| `toggle` | `true`/`false` |
| `choice {"rótulo", {"a","b"}}` | texto |
| `multi {"rótulo", {"a","b"}}` | lista |
| `text`, `paragraph`, `link_button {"rótulo", url=...}` | — |
| `button {"rótulo", run=função}` | — |
| `group {"título", itens...}` | — |

Atributos dos campos: `bind` (obrigatório), `default`, `help`, `changed` (função chamada após a
mudança); em `input_file`, `multiple`. `nil` e `false` dentro da tabela são ignorados.

## Dentro de um botão

`confirm(texto, padrão)` · `ask(rótulo, padrão)` · `ask_password` · `ask_text` · `ask_number` ·
`ask_date` · `ask_time` · `ask_file` · `pick(rótulo, opções)` · `pick_many` · `show_text(título, texto)` ·
`notify(texto)` · `log`/`warn`/`log_error` · `window_start(total, texto)` /
`window_update(valor, texto)` / `window_done()` · `fail(mensagem)`.

Diálogo cancelado devolve `nil` (`confirm`: `false`). `tela()` não pode abrir diálogos.

## Comandos do sistema

O runtime não tem API de shell: use a biblioteca padrão do Lua.

```lua
button { "Ver espaço", run = function()
  local f = io.popen("df -h /home 2>&1")      -- captura a saída
  show_text("Espaço", f:read("*a")); f:close()
  if os.execute("systemctl --user restart foo") ~= 0 then   -- Lua 5.1: devolve o código de saída
    fail("não consegui reiniciar")
  end
end }
```

Os botões rodam numa thread de trabalho: um comando demorado não trava a janela.
`os.exit` é bloqueado (`print` vai para o log da tela).

## Distribuir

`PAYLOAD=app.lua tools/build-appimage.sh` embute o app no AppImage; sem argumentos, ele abre esse app.

## Ainda não funciona

- root (`pkexec`);
- cancelar um comando já em execução (`os.execute` só termina sozinho);
- a saída de comandos não vai para a tela: capture com `io.popen` e use `log`;
- a tela não é redesenhada no meio de um botão;
- abrir `.lua` por seletor de arquivo (use a linha de comando ou um AppImage com o app embutido).
