-- Todos os widgets e diálogos, um de cada.
app("Widgets", "Tudo o que a tela sabe mostrar")

estado = { mostrar_extra = false, resposta = "", volume = 30 }

local function dialogos()
  local nome = ask("Seu nome", "ana")
  if not nome then return end
  local senha = ask_password("Senha")
  local nota = ask_number("Nota", 7)
  local dia = ask_date("Dia")
  local hora = ask_time("Hora")
  local arquivo = ask_file("Arquivo")
  local texto = ask_text("Observação")
  local cor = pick("Cor", { "azul", "verde" })
  local frutas = pick_many("Frutas", { "uva", "figo" })
  show_text("Resumo", table.concat({
    "nome: " .. nome, "senha: " .. (senha and "(definida)" or "-"), "nota: " .. tostring(nota),
    "dia: " .. tostring(dia), "hora: " .. tostring(hora), "arquivo: " .. tostring(arquivo),
    "texto: " .. tostring(texto), "cor: " .. tostring(cor),
    "frutas: " .. (frutas and table.concat(frutas, ", ") or "-"),
  }, "\n"))
  estado.resposta = "Olá, " .. nome
end

local function progresso()
  window_start(3, "Trabalhando")
  for i = 1, 3 do
    os.execute("sleep 1")
    window_update(i, "Passo " .. i)
  end
  window_done()
  log("pronto")
  notify("Terminou")
end

function tela()
  return {
    paragraph { "Os campos abaixo gravam direto na tabela estado." },
    link_button { "Documentação do Lua", url = "https://www.lua.org/manual/5.1/" },
    group { "Campos",
      input          { "Texto", bind = "texto", help = "uma linha" },
      input_password { "Senha", bind = "senha" },
      input_text     { "Texto longo", bind = "longo" },
      input_number   { "Número", bind = "numero", min = 1, max = 10, default = 5 },
      input_path     { "Pasta", bind = "pasta", default = "~" },
      input_file     { "Arquivo", bind = "arquivo" },
      input_date     { "Data", bind = "data" },
      input_time     { "Hora", bind = "hora" },
      choice         { "Escolha", { "um", "dois" }, bind = "escolha", default = "um" },
      multi          { "Várias", { "a", "b", "c" }, bind = "varias" },
      slider         { "Volume", bind = "volume", min = 0, max = 100 },
    },
    group { "Ações",
      toggle { "Mostrar texto extra", bind = "mostrar_extra" },
      estado.mostrar_extra and text { "Volume atual: " .. estado.volume },
      button { "Testar diálogos", run = dialogos },
      button { "Testar progresso", run = progresso },
      estado.resposta ~= "" and text { estado.resposta },
    },
  }
end
