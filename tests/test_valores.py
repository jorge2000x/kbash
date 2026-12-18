"""Validação de valores de campo (``core/valores.py``): número, data, hora e link."""

from __future__ import annotations

import pytest

from kbash.core.valores import is_allowed_link, is_valid_date, is_valid_number, is_valid_time


@pytest.mark.parametrize("texto", ["nan", "inf", "-inf", "1_0", "", "abc"])
def test_is_valid_number_rejeita_o_que_nao_e_decimal_finito(texto: str) -> None:
    assert is_valid_number(texto) is False


@pytest.mark.parametrize("texto", ["0", "-2.5", " 7 ", "1e3", ".5"])
def test_is_valid_number_aceita_decimais_finitos(texto: str) -> None:
    assert is_valid_number(texto) is True


@pytest.mark.parametrize("texto", ["2026-12-31", "2024-02-29", " 2026-01-01 "])
def test_data_valida(texto: str) -> None:
    assert is_valid_date(texto)


@pytest.mark.parametrize("texto", ["", "2026-13-01", "2026-02-30", "20261231", "31/12/2026", "2023-02-29"])
def test_data_invalida(texto: str) -> None:
    assert not is_valid_date(texto)


@pytest.mark.parametrize("texto", ["00:00", "23:59", "08:30"])
def test_hora_valida(texto: str) -> None:
    assert is_valid_time(texto)


@pytest.mark.parametrize("texto", ["", "24:00", "12:60", "8:30", "1230", "12:30:00"])
def test_hora_invalida(texto: str) -> None:
    assert not is_valid_time(texto)


@pytest.mark.parametrize("url", ["http://a.com", "https://a.com/x?y=1", " https://a.com "])
def test_link_aceito(url: str) -> None:
    assert is_allowed_link(url)


@pytest.mark.parametrize(
    "url",
    ["", "ftp://a.com", "file:///etc/passwd", "javascript:alert(1)", "https://", "https://a b.com", "a.com"],
)
def test_link_recusado(url: str) -> None:
    assert not is_allowed_link(url)
