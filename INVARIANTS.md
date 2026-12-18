# Invariantes

Uma por linha, em português simples. Entre colchetes, o teste ou contrato que a verifica.

## Diferença de telas (`lua/diff.py`)

- Aplicar as operações de `operations(antiga, nova)` à lista antiga dá a lista nova. [contrato `ensure` de `operations`; tests/test_lua_app.py::test_operacoes_transformam_a_lista_antiga_na_nova]
- Duas listas iguais só geram atualizações, nunca inserção nem remoção. [tests/test_lua_app.py::test_lista_igual_so_atualiza]

## Valores (`core/valores.py`)

- Número aceito é inteiro ou decimal finito com dígitos ASCII; `nan`, `inf`, `_` e dígitos Unicode são recusados. [tests/test_valores.py]
- Data só é válida no formato `AAAA-MM-DD` com mês e dia reais; hora, em `HH:MM` de 00:00 a 23:59. [tests/test_valores.py]
- Link só é aceito com `http`/`https`, host, e sem espaço nem controle. [tests/test_valores.py]

## App Lua (`lua/app.py`)

- Widgets saem na ordem de `tela()`; `nil` e `false` no meio da tabela não cortam a lista. [tests/test_lua_app.py::test_nil_e_false_no_meio_nao_cortam_a_tela]
- Chaves de widget são únicas, mesmo com rótulos iguais, e não mudam quando outro widget aparece antes. [tests/test_lua_app.py::test_chaves_unicas_mesmo_com_rotulos_iguais]
- Valor inválido mostra erro no campo e não altera `estado`. [tests/test_lua_app.py::test_valor_invalido_mostra_erro]
- `tela()` não abre diálogos. [tests/test_lua_app.py::test_tela_nao_pode_perguntar]
- Erro num botão não derruba o app, e `os.exit` não encerra o processo. [tests/test_lua_app.py::test_erro_no_botao_vira_excecao_e_o_app_continua, test_os_exit_nao_derruba_o_programa]
- Cancelar o progresso interrompe o botão. [tests/test_lua_app.py::test_progresso_cancelado_interrompe]

## Janela (`gui/lua_app.py`)

- O foco e o texto de um campo sobrevivem ao redesenho. [tests/test_lua_gui.py]
