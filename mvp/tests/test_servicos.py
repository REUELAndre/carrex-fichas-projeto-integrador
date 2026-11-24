"""Regra de negócio pura (servicos.py): sem Flask, sem banco."""
import pytest
import servicos as s


# ------------------------------------------------------------ Incremento 1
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


# ------------------------------------------------------------ Incremento 2: máquina de estados
def test_fluxo_feliz_entrega():
    e = s.estado_inicial()
    e = s.transicionar(e, s.EM_ROTA, "admin", tipo="ENTREGA")
    e = s.transicionar(e, s.ENTREGUE, "motorista", tipo="ENTREGA")
    assert e == s.ENTREGUE and s.eh_final(e)


def test_fluxo_com_tentativa_e_base():
    e = s.transicionar(s.EM_ROTA, s.TENTATIVA, "ajudante", tipo="ENTREGA")
    e = s.transicionar(e, s.NA_BASE, "admin", tipo="ENTREGA")
    assert s.transicionar(e, s.RETIRADO_NA_BASE, "admin", tipo="ENTREGA") == s.RETIRADO_NA_BASE


def test_nao_pula_etapa():
    with pytest.raises(s.RegraNegocioError):
        s.transicionar(s.PENDENTE, s.ENTREGUE, "admin", tipo="ENTREGA")


@pytest.mark.parametrize("final", sorted(s.FINAIS))
def test_estado_final_nao_reabre(final):
    for destino in s.ESTADOS:
        with pytest.raises(s.RegraNegocioError):
            s.transicionar(final, destino, "admin", tipo="ENTREGA")


def test_coleta_nao_termina_como_entregue():
    with pytest.raises(s.RegraNegocioError):
        s.transicionar(s.EM_ROTA, s.ENTREGUE, "motorista", tipo="COLETA")
    assert s.transicionar(s.EM_ROTA, s.COLETADO, "motorista", tipo="COLETA") == s.COLETADO


def test_em_rota_exige_rota():
    with pytest.raises(s.RegraNegocioError):
        s.transicionar(s.PENDENTE, s.EM_ROTA, "admin", tipo="ENTREGA", tem_rota=False)


# ------------------------------------------------------------ Incremento 2: acesso por papel
@pytest.mark.parametrize("destino", [s.CANCELADO, s.NA_BASE, s.PENDENTE])
def test_motorista_nao_faz_acao_de_admin(destino):
    with pytest.raises(s.AcessoNegadoError):
        s.transicionar(s.EM_ROTA, destino, "motorista", tipo="ENTREGA")


def test_motorista_de_outra_rota_e_barrado():
    with pytest.raises(s.AcessoNegadoError):
        s.transicionar(s.EM_ROTA, s.ENTREGUE, "motorista", tipo="ENTREGA", eh_da_rota=False)


def test_cliente_nao_muda_estado():
    with pytest.raises(s.AcessoNegadoError):
        s.transicionar(s.EM_ROTA, s.ENTREGUE, "cliente", tipo="ENTREGA")


def test_acoes_disponiveis_por_perfil():
    assert set(s.acoes_disponiveis(s.EM_ROTA, "motorista", tipo="ENTREGA")) == {s.ENTREGUE, s.TENTATIVA, s.PROBLEMA}
    assert s.CANCELADO in s.acoes_disponiveis(s.EM_ROTA, "admin", tipo="ENTREGA")
    assert s.acoes_disponiveis(s.EM_ROTA, "cliente", tipo="ENTREGA") == []
    assert s.acoes_disponiveis(s.ENTREGUE, "admin", tipo="ENTREGA") == []


def test_quem_ve_o_que():
    assert s.pode_ver("admin", eh_da_rota=False, eh_do_cliente=False)
    assert s.pode_ver("motorista", eh_da_rota=True, eh_do_cliente=False)
    assert not s.pode_ver("motorista", eh_da_rota=False, eh_do_cliente=True)
    assert s.pode_ver("cliente", eh_da_rota=False, eh_do_cliente=True)
    assert not s.pode_ver("cliente", eh_da_rota=True, eh_do_cliente=False)
    assert not s.pode_ver("visitante", eh_da_rota=True, eh_do_cliente=True)


def test_baixa_so_em_ficha_concluida_e_por_admin():
    s.validar_baixa(s.ENTREGUE, False, "admin")
    for estado, pago, perfil in [(s.EM_ROTA, False, "admin"), (s.CANCELADO, False, "admin"),
                                 (s.ENTREGUE, True, "admin")]:
        with pytest.raises(s.RegraNegocioError):
            s.validar_baixa(estado, pago, perfil)
    with pytest.raises(s.AcessoNegadoError):
        s.validar_baixa(s.ENTREGUE, False, "motorista")


@pytest.mark.parametrize("senha", ["1234", "curtinha1", "somenteletras", "1234567890"])
def test_senha_fraca_recusada(senha):
    with pytest.raises(s.RegraNegocioError):
        s.validar_senha(senha)


def test_usuario_cliente_precisa_de_cliente():
    with pytest.raises(s.RegraNegocioError):
        s.validar_usuario("Fulano", "f@x.com", "cliente", None)
    s.validar_usuario("Fulano", "f@x.com", "motorista", None)
