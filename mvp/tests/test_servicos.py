import pytest
import servicos as s


def test_ficha_nasce_pendente():
    assert s.estado_inicial() == s.PENDENTE


@pytest.mark.parametrize("tipo,direcao,cliente,dest,valor", [
    ("MUDANCA", "GYN_BSB", 1, "Loja X", 50),
    ("COLETA", "GYN_SP", 1, "Loja X", 50),
    ("COLETA", "GYN_BSB", None, "Loja X", 50),
    ("COLETA", "GYN_BSB", 1, "   ", 50),
    ("COLETA", "GYN_BSB", 1, "Loja X", 0),
    ("COLETA", "GYN_BSB", 1, "Loja X", -10),
])
def test_ficha_invalida(tipo, direcao, cliente, dest, valor):
    with pytest.raises(s.RegraNegocioError):
        s.validar_ficha(tipo, direcao, cliente, dest, valor)


def test_ficha_valida():
    s.validar_ficha("ENTREGA", "BSB_GYN", 1, "Mercado Central", 120.0)


def test_numeracao_por_direcao():
    assert s.proximo_numero(None) == 1
    assert s.proximo_numero(41) == 42
