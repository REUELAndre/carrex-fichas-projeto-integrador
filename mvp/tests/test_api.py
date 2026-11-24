"""Incremento 3 / H4: a API v1 entrega JSON com as mesmas regras das telas."""
from conftest import CSRF, SENHA_PADRAO, entrar
from models import Ficha, db


def patch(c, ficha_id, status, token=CSRF):
    return c.patch(f"/api/v1/fichas/{ficha_id}/status", json={"status": status},
                   headers={"X-CSRF-Token": token} if token else {})


def test_anonimo_recebe_401_em_json(novo_cliente_http):
    r = novo_cliente_http().get("/api/v1/fichas")
    assert r.status_code == 401 and r.is_json


def test_admin_lista_todas(admin, cenario):
    dados = admin.get("/api/v1/fichas").get_json()
    assert {f["destinatario"] for f in dados} == {"Loja Gama", "Depósito Delta"}


def test_json_nao_vaza_telefone(admin, cenario):
    f = admin.get(f"/api/v1/fichas/{cenario['entrega']}").get_json()
    assert "destinatario_telefone" not in f and "99999" not in str(f)


def test_filtro_por_status(admin, cenario):
    assert [f["status"] for f in admin.get("/api/v1/fichas?status=PENDENTE").get_json()] == ["PENDENTE"]
    assert admin.get("/api/v1/fichas?status=VOANDO").status_code == 400


def test_motorista_ve_so_a_propria_rota(cenario, novo_cliente_http):
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", SENHA_PADRAO)
    m2 = novo_cliente_http(); entrar(m2, "m2@carrex.local", SENHA_PADRAO)
    assert len(m1.get("/api/v1/fichas").get_json()) == 1
    assert m2.get("/api/v1/fichas").get_json() == []
    assert m2.get(f"/api/v1/fichas/{cenario['entrega']}").status_code == 403


def test_motorista_entrega_pela_api_e_persiste(app, cenario, novo_cliente_http):
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", SENHA_PADRAO)
    r = patch(m1, cenario["entrega"], "ENTREGUE")
    assert r.status_code == 200 and r.get_json()["status"] == "ENTREGUE"
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]).status == "ENTREGUE"


def test_motorista_nao_cancela_pela_api(cenario, novo_cliente_http):
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", SENHA_PADRAO)
    assert patch(m1, cenario["entrega"], "CANCELADO").status_code == 403


def test_transicao_invalida_da_409(admin, cenario):
    patch(admin, cenario["entrega"], "ENTREGUE")
    r = patch(admin, cenario["entrega"], "EM_ROTA")
    assert r.status_code == 409 and "não permitida" in r.get_json()["erro"]


def test_patch_sem_csrf_e_barrado(admin, cenario):
    assert patch(admin, cenario["entrega"], "ENTREGUE", token=None).status_code == 403


def test_ficha_inexistente_404(admin):
    assert admin.get("/api/v1/fichas/9999").status_code == 404


def test_resumo_alimenta_o_painel(admin, cenario):
    patch(admin, cenario["entrega"], "ENTREGUE")
    r = admin.get("/api/v1/resumo").get_json()
    assert r["total"] == 2 and r["por_estado"]["ENTREGUE"] == 1 and r["frete_a_receber"] == 150.0


def test_cliente_na_api_ve_so_as_suas(cenario, novo_cliente_http):
    c = novo_cliente_http(); entrar(c, "alfa@cliente.local", SENHA_PADRAO)
    assert [f["destinatario"] for f in c.get("/api/v1/fichas").get_json()] == ["Loja Gama"]
    assert patch(c, cenario["entrega"], "ENTREGUE").status_code == 403


def test_painel_carrega_sem_script_inline(admin):
    html = admin.get("/painel").get_data(as_text=True)
    assert "painel.js" in html and "<script>" not in html  # compatível com CSP script-src 'self'
