-- Sober Optimizer: exemplos/sober.lua como app de uma tela.
app("Sober Optimizer", "Configura o Sober (Roblox): perfis prontos ou ajuste fino")

local HOME = os.getenv("HOME") or "~"
local CONFIG = HOME .. "/.var/app/org.vinegarhq.Sober/config/sober/config.json"

local CABECALHO = [[
// !!! STOP !!!
// This file is not meant to be edited by hand unless you know what you are doing. You are encouraged to use the settings menu instead (Right click Sober in your apps menu, then hit "Settings")
// You can prevent Sober from launching by improperly formatting this file's JSON, or possibly mess up the Roblox engine by toggling certain flags intended for Roblox engineers.
// Incase you mess up, you can reset this file by deleting it. It will be recreated the next time you launch Sober.
// -------------------------------------------
// Documentation is available at https://vinegarhq.org/Sober/Configuration/index.html - We encourage you to read it before toggling anything.
]]

local PERFIS = {
  ["Recommended"] = {graficos = "performance", frm = 3, rpc = true,  join = true,  gamemode = true, gamepad = false},
  ["Maximum FPS"] = {graficos = "performance", frm = 1, rpc = false, join = false, gamemode = true, gamepad = false},
  ["Quality"]     = {graficos = "balanced",             rpc = true,  join = true,  gamemode = true, gamepad = false},
}

estado = { perfil = "Recommended", backup = true }

local function aspas(s) return "'" .. s:gsub("'", "'\\''") .. "'" end

local function rodar(comando)
  if os.execute(comando) ~= 0 then fail("comando falhou: " .. comando) end
end

local function novo()
  if estado.perfil ~= "Custom" then return PERFIS[estado.perfil] end
  return {graficos = estado.graficos, rpc = estado.rpc, join = estado.rpc and estado.join,
          gamemode = estado.gamemode, gamepad = estado.gamepad,
          frm = estado.usar_frm and tonumber(estado.nivel_frm) or nil}
end

local function resumo(n)
  return table.concat({
    "Graphics mode: " .. tostring(n.graficos),
    "FRM Override: " .. tostring(n.frm or "disabled"),
    "Discord RPC: " .. tostring(n.rpc),
    "Join Button: " .. tostring(n.join),
    "GameMode: " .. tostring(n.gamemode),
    "Gamepad: " .. tostring(n.gamepad),
  }, "\n")
end

local function json(n)
  local fflag = '"FFlagExample": true'
  if n.frm then fflag = '"DFIntDebugFRMQualityLevelOverride": ' .. math.floor(n.frm) end
  return CABECALHO .. table.concat({
    '{',
    '    "allow_gamepad_permission": ' .. tostring(n.gamepad) .. ',',
    '    "close_on_leave": false,',
    '    "discord_rpc_enabled": ' .. tostring(n.rpc) .. ',',
    '    "discord_rpc_show_join_button": ' .. tostring(n.join) .. ',',
    '    "enable_gamemode": ' .. tostring(n.gamemode) .. ',',
    '    "enable_hidpi": false,',
    '    "fflags": {',
    '        ' .. fflag,
    '    },',
    '    "graphics_optimization_mode": "' .. n.graficos .. '",',
    '    "server_location_indicator_enabled": false,',
    '    "touch_mode": "off",',
    '    "use_console_experience": false,',
    '    "use_libsecret": false,',
    '    "use_opengl": false',
    '}',
  }, "\n") .. "\n"
end

local function fazer_backup()
  local arquivo = io.open(CONFIG)
  if not arquivo then return log("sem config anterior: nada para copiar") end
  arquivo:close()
  rodar("mkdir -p " .. aspas(estado.pasta_backup))
  local destino = estado.pasta_backup .. "/sober-config.json.backup-" .. os.date("%Y%m%d-%H%M%S")
  rodar("cp -- " .. aspas(CONFIG) .. " " .. aspas(destino))
  log("backup criado em " .. destino)
end

local function salvar()
  local n = novo()
  if not confirm(resumo(n) .. "\n\nSalvar configuração?", true) then return end

  if estado.backup then fazer_backup() end
  rodar("mkdir -p " .. aspas(CONFIG:match("(.*)/")))
  local arquivo = assert(io.open(CONFIG, "w"))
  assert(arquivo:write(json(n)))
  assert(arquivo:close())
  log("salvo em " .. CONFIG)
  notify("Configuração do Sober salva")
end

function tela()
  local custom = estado.perfil == "Custom"
  return {
    choice { "Perfil", {"Recommended", "Maximum FPS", "Quality", "Custom"}, bind = "perfil",
             help = "Custom abre o ajuste fino" },
    custom and group { "Ajuste fino",
      choice { "Gráficos", {"performance", "balanced"}, bind = "graficos", default = "balanced" },
      toggle { "Override de FRM", bind = "usar_frm" },
      estado.usar_frm and input_number { "Nível do FRM", bind = "nivel_frm", min = 1, max = 21,
                                         default = 3, help = "1 = mais FPS, 21 = mais qualidade" },
      toggle { "Discord RPC", bind = "rpc" },
      estado.rpc and toggle { "Botão join", bind = "join" },
      toggle { "GameMode", bind = "gamemode", default = true },
      toggle { "Gamepad", bind = "gamepad" },
    },
    group { "Aplicar",
      toggle { "Backup antes de salvar", bind = "backup" },
      estado.backup and input_path { "Pasta do backup", bind = "pasta_backup", default = "~" },
      button { "Salvar", run = salvar },
    },
  }
end
