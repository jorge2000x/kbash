"""Validação de valores de campo (``core/valores.py``): número, data, hora e link."""

from __future__ import annotations

import pytest

from kbash.core.valores import is_allowed_link, is_ascii_digits, is_valid_date, is_valid_number, is_valid_time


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


@pytest.mark.parametrize("texto", ["0", "7", "0123456789", "000"])
def test_so_digitos_ascii_aceita(texto: str) -> None:
    assert is_ascii_digits(texto) is True


@pytest.mark.parametrize("texto", ["", "²", "٣", "\uff11\uff12", "1a", "a1", "1 2", "-1", "1.5", "12\n"])
def test_so_digitos_ascii_recusa(texto: str) -> None:
    assert is_ascii_digits(texto) is False


@pytest.mark.parametrize("url", ["HTTP://a.com", "HtTpS://a.com/x", "http://a", "https://a.com:8080/p", "http://a.com/x://y"])
def test_link_aceita_esquema_em_qualquer_caixa_e_host_com_porta(url: str) -> None:
    assert is_allowed_link(url) is True


@pytest.mark.parametrize(
    "url",
    [
        "http:///x",
        "https://",
        "https:///",
        "https:///a/b",
        "http:a.com",
        "://a.com",
        "httpx://a.com",
        "xhttp://a.com",
        "http//a.com",
    ],
)
def test_link_exige_esquema_separador_e_host(url: str) -> None:
    assert is_allowed_link(url) is False


@pytest.mark.parametrize("url", ["https://a.com/x y", "https://a .com", "https://a.com/\x01", "https://a.com/\x00"])
def test_link_recusa_espaco_e_controle_no_meio(url: str) -> None:
    assert is_allowed_link(url) is False


def test_link_ignora_espacos_nas_pontas_mas_nao_o_vazio() -> None:
    assert is_allowed_link("\t https://a.com \n") is True
    assert is_allowed_link("   ") is False


@pytest.mark.parametrize("url", [
    "http://evil.com\\foo",           # backslash
    "https://127.0.0.1:0/",           # porta 0
    "http://example.com:99999",       # porta inválida
    "http://@example.com",            # @ sem username
    "https://example.com\x85",        # controle C1 no final
])
def test_link_rejeita_casos_de_borda(url: str) -> None:
    assert is_allowed_link(url) is False
