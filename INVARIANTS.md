# Invariantes verificados

Lista apenas o que os testes e contratos realmente garantem hoje.

## Diff de telas (`src/kbash/lua/diff.py`)

- Aplicar `operations(antiga, nova)` à lista antiga produz a lista nova. [`@ensure` em `operations`; `tests/test_lua_app.py::test_operacoes_transformam_a_lista_antiga_na_nova`; `crosshair`]
- Duas listas iguais geram apenas operações `update`. [`tests/test_lua_app.py::test_lista_igual_so_atualiza`]

## Valores (`src/kbash/core/valores.py`)

- Números aceitos são inteiros ou decimais finitos com dígitos ASCII (`nan`, `inf`, `_` e dígitos Unicode são recusados). [`tests/test_valores.py`]
- Datas válidas seguem `AAAA-MM-DD` com calendário real; horas válidas seguem `HH:MM` (00:00–23:59). [`tests/test_valores.py`]
- Links aceitam apenas `http`/`https` com hostname válido, sem espaço e sem controles ASCII/C1. [`tests/test_valores.py`]

## App Lua (`src/kbash/lua/app.py`)

- Widgets saem na ordem retornada por `tela()`, e `nil`/`false` no meio da tabela não cortam a lista. [`tests/test_lua_app.py::test_nil_e_false_no_meio_nao_cortam_a_tela`]
- Chaves de widgets são únicas mesmo com rótulos repetidos. [`@ensure` em `render()`; `tests/test_lua_app.py::test_chaves_unicas_mesmo_com_rotulos_iguais`]
- Valor inválido em `number`/`date`/`time` produz `error != ""` no widget E **não altera `estado`** (valores inválidos ficam pendentes fora de `estado`). [`tests/test_lua_app.py::test_valor_invalido_mostra_erro`]
- Chamar diálogo dentro de `tela()` lança `LuaAppError`. [`tests/test_lua_app.py::test_tela_nao_pode_perguntar`]
- Erro em callback de botão vira `LuaAppError` sem encerrar o app, e `os.exit()` é bloqueado. [`tests/test_lua_app.py::test_erro_no_botao_vira_excecao_e_o_app_continua`, `test_os_exit_nao_derruba_o_programa`]
- Cancelar interrompe o botão na próxima chamada de progresso. [`tests/test_lua_app.py::test_progresso_cancelado_interrompe`]

## GUI (`src/kbash/gui/lua_app.py`)

- O foco e o texto em edição sobrevivem ao redesenho por diff. [`tests/test_lua_gui.py`]
