"""Unidade 5 — CRUD completo com regra de negócio (criar, listar, atualizar, excluir) na tela e na API."""
import pytest

import servicos as s
from conftest import CSRF, SENHA_PADRAO, entrar
from models import Ficha, HistoricoStatus, db


# ---------------------------------------------------------------- regra pura
def test_so_admin_altera():
    with pytest.raises(s.AcessoNegadoError):
        s.validar_alteracao(s.PENDENTE, "motorista")


@pytest.mark.parametrize("estado", [e for e in s.ESTADOS if e != s.PENDENTE])
def test_so_ficha_pendente_e_alterada(estado):
    with pytest.raises(s.RegraNegocioError):
        s.validar_alteracao(estado, "admin", "excluir")


# ---------------------------------------------------------------- tela
def test_editar_ficha_pendente(app, admin, cenario):
    r = admin.post(f"/fichas/{cenario['coleta']}/editar",
                   data={"tipo": "COLETA", "direcao": "BSB_GYN", "cliente_id": cenario["beta"],
                         "destinatario": "Depósito Delta II", "valor_frete": "95.5", "csrf_token": CSRF})
    assert r.status_code == 302
    with app.app_context():
        f = db.session.get(Ficha, cenario["coleta"])
        assert f.destinatario == "Depósito Delta II" and f.valor_frete == 95.5


def test_editar_trocando_direcao_ganha_numero_novo(app, admin, cenario):
    admin.post(f"/fichas/{cenario['coleta']}/editar",
               data={"tipo": "COLETA", "direcao": "GYN_BSB", "cliente_id": cenario["beta"],
                     "destinatario": "Depósito Delta", "valor_frete": "80", "csrf_token": CSRF})
    with app.app_context():
        f = db.session.get(Ficha, cenario["coleta"])
        assert (f.direcao, f.numero) == ("GYN_BSB", 2)  # a GYN_BSB já tinha a ficha 1


def test_edicao_invalida_nao_grava(app, admin, cenario):
    r = admin.post(f"/fichas/{cenario['coleta']}/editar",
                   data={"tipo": "COLETA", "direcao": "BSB_GYN", "cliente_id": cenario["beta"],
                         "destinatario": "", "valor_frete": "80", "csrf_token": CSRF})
    assert "Destinatário obrigatório" in r.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Ficha, cenario["coleta"]).destinatario == "Depósito Delta"


def test_nao_edita_ficha_em_rota(app, admin, cenario):
    r = admin.post(f"/fichas/{cenario['entrega']}/editar",
                   data={"tipo": "ENTREGA", "direcao": "GYN_BSB", "cliente_id": cenario["alfa"],
                         "destinatario": "Outro", "valor_frete": "1", "csrf_token": CSRF}, follow_redirects=True)
    assert "Use CANCELADO" in r.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]).destinatario == "Loja Gama"


def test_excluir_ficha_pendente_apaga_tambem_historico(app, admin, cenario):
    with app.app_context():
        db.session.add(HistoricoStatus(ficha_id=cenario["coleta"], de=None, para="PENDENTE", usuario_id=1))
        db.session.commit()
    admin.post(f"/fichas/{cenario['coleta']}/excluir", data={"csrf_token": CSRF})
    with app.app_context():
        assert db.session.get(Ficha, cenario["coleta"]) is None
        assert HistoricoStatus.query.filter_by(ficha_id=cenario["coleta"]).count() == 0


def test_nao_exclui_ficha_em_rota(app, admin, cenario):
    admin.post(f"/fichas/{cenario['entrega']}/excluir", data={"csrf_token": CSRF})
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]) is not None


def test_motorista_nao_edita_nem_exclui(app, cenario, novo_cliente_http):
    m = novo_cliente_http(); entrar(m, "m1@carrex.local", SENHA_PADRAO)
    assert m.get(f"/fichas/{cenario['coleta']}/editar").status_code == 403
    assert m.post(f"/fichas/{cenario['coleta']}/excluir", data={"csrf_token": CSRF}).status_code == 403


# ---------------------------------------------------------------- API
def test_api_cria_com_201_e_location(app, admin, cenario):
    r = admin.post("/api/v1/fichas", headers={"X-CSRF-Token": CSRF},
                   json={"tipo": "ENTREGA", "direcao": "GYN_BSB", "cliente_id": cenario["alfa"],
                         "destinatario": "Mercado Sol", "valor_frete": 70})
    assert r.status_code == 201
    corpo = r.get_json()
    assert r.headers["Location"] == f"/api/v1/fichas/{corpo['id']}" and corpo["status"] == "PENDENTE"


def test_api_criacao_invalida_400(admin, cenario):
    r = admin.post("/api/v1/fichas", headers={"X-CSRF-Token": CSRF}, json={"tipo": "ENTREGA"})
    assert r.status_code == 400 and "erro" in r.get_json()


def test_api_motorista_nao_cria(cenario, novo_cliente_http):
    m = novo_cliente_http(); entrar(m, "m1@carrex.local", SENHA_PADRAO)
    assert m.post("/api/v1/fichas", headers={"X-CSRF-Token": CSRF}, json={}).status_code == 403


def test_api_exclui_pendente_204_e_em_rota_409(admin, cenario):
    assert admin.delete(f"/api/v1/fichas/{cenario['coleta']}", headers={"X-CSRF-Token": CSRF}).status_code == 204
    assert admin.get(f"/api/v1/fichas/{cenario['coleta']}").status_code == 404
    assert admin.delete(f"/api/v1/fichas/{cenario['entrega']}", headers={"X-CSRF-Token": CSRF}).status_code == 409


def test_api_delete_sem_csrf_barrado(admin, cenario):
    assert admin.delete(f"/api/v1/fichas/{cenario['coleta']}").status_code == 403
