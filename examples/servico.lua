-- Ver o estado de um serviço do usuário e reiniciar.
-- Do runtime vem só a tela; os comandos são Lua e shell.
app("Serviços", "Estado de um serviço do systemd (usuário)")

estado = { nome = "syncthing", situacao = "" }

local function aspas(s) return "'" .. s:gsub("'", "'\\''") .. "'" end

local function saida(comando)
  local cano = io.popen(comando .. " 2>&1")
  if not cano then return "" end
  local texto = cano:read("*a")
  cano:close()
  return (texto:gsub("%s+$", ""))
end

function consultar()
  if estado.nome == "" then
    estado.situacao = "informe o nome do serviço"
    return
  end
  estado.situacao = saida("systemctl --user is-active " .. aspas(estado.nome))
end

function reiniciar()
  if not confirm("Reiniciar " .. estado.nome .. "?") then return end
  local erro = saida("systemctl --user restart " .. aspas(estado.nome))
  if erro ~= "" then log_error(erro) else notify("Reiniciado") end
  consultar()
end

function tela()
  return {
    input  { "Serviço", bind = "nome" },
    button { "Ver estado", run = consultar },
    estado.situacao ~= "" and text { "Estado: " .. estado.situacao },
    estado.situacao ~= "" and button { "Reiniciar", run = reiniciar },
  }
end
