"""CLI: ``kbash app.lua``, ``kbash check`` e o app embutido no AppImage."""

from __future__ import annotations

from pathlib import Path

import pytest

from kbash.cli import embedded_script, main

APP = 'function tela() return { text { "oi" } } end\n'


def escreve(path: Path, texto: str = APP) -> Path:
    path.write_text(texto, encoding="utf-8")
    return path


def test_embedded_script_so_existe_com_payload(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("APPDIR", raising=False)
    assert embedded_script() is None
    (tmp_path / "payload").mkdir()
    monkeypatch.setenv("APPDIR", str(tmp_path))
    assert embedded_script() is None  # APPDIR sem payload
    escreve(tmp_path / "payload" / "script.lua")
    assert embedded_script() == tmp_path / "payload" / "script.lua"


def test_check_app_valido(tmp_path: Path, capsys) -> None:
    assert main(["check", str(escreve(tmp_path / "a.lua"))]) == 0
    assert "ok — app Lua, 1 widget" in capsys.readouterr().out


def test_check_app_sem_tela_e_invalido(tmp_path: Path, capsys) -> None:
    assert main(["check", str(escreve(tmp_path / "b.lua", "x = 1\n"))]) == 2
    assert "tela()" in capsys.readouterr().out


def test_check_arquivo_inexistente(tmp_path: Path, capsys) -> None:
    assert main(["check", str(tmp_path / "nada.lua")]) == 2
    assert "não encontrado" in capsys.readouterr().out


def test_sem_argumentos_e_sem_payload_mostra_uso(monkeypatch, capsys) -> None:
    monkeypatch.delenv("APPDIR", raising=False)
    assert main([]) == 2
    assert "informe um app" in capsys.readouterr().err


@pytest.mark.parametrize("args", [["run"], ["check"]])
def test_comando_sem_caminho_e_erro_de_uso(args: list[str]) -> None:
    with pytest.raises(SystemExit) as saida:
        main(args)
    assert saida.value.code == 2
