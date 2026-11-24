"""Fluxo ponta a ponta (Incrementos 1 e 2): interface -> regra -> banco, com persistência."""
from conftest import CSRF, SENHA_ADMIN, entrar
from models import Ficha, HistoricoStatus, db


def test_sem_login_vai_para_tela_de_login(novo_cliente_http):
    r = novo_cliente_http().get("/fichas")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_emitir_e_listar_ficha(app, admin):
    admin.post("/clientes", data={"nome": "Comercial Alfa", "cidade": "Goiânia", "csrf_token": CSRF})
    r = admin.post("/fichas/nova", data={"tipo": "COLETA", "direcao": "GYN_BSB", "cliente_id": 1,
                                         "destinatario": "Loja Beta", "cidade": "Brasília",
                                         "valor_frete": "150", "csrf_token": CSRF})
    assert r.status_code == 302
    lista = admin.get("/fichas").get_data(as_text=True)
    assert "Loja Beta" in lista and "PENDENTE" in lista
    with app.app_context():
        f = Ficha.query.one()
        assert f.numero == 1
        assert HistoricoStatus.query.filter_by(ficha_id=f.id).one().para == "PENDENTE"


def test_numeracao_independente_por_direcao(app, admin):
    admin.post("/clientes", data={"nome": "Alfa", "csrf_token": CSRF})
    for direcao in ("GYN_BSB", "GYN_BSB", "BSB_GYN"):
        admin.post("/fichas/nova", data={"tipo": "ENTREGA", "direcao": direcao, "cliente_id": 1,
                                         "destinatario": "X", "valor_frete": "10", "csrf_token": CSRF})
    with app.app_context():
        assert sorted((f.direcao, f.numero) for f in Ficha.query.all()) == [
            ("BSB_GYN", 1), ("GYN_BSB", 1), ("GYN_BSB", 2)]


def test_ficha_invalida_nao_e_gravada(app, admin):
    admin.post("/clientes", data={"nome": "Comercial Alfa", "csrf_token": CSRF})
    r = admin.post("/fichas/nova", data={"tipo": "COLETA", "direcao": "GYN_BSB", "cliente_id": 1,
                                         "destinatario": "Loja", "valor_frete": "0", "csrf_token": CSRF})
    assert "maior que zero" in r.get_data(as_text=True)
    with app.app_context():
        assert Ficha.query.count() == 0


def test_fluxo_completo_com_rota_e_baixa(app, admin, cenario, novo_cliente_http):
    coleta = cenario["coleta"]
    # admin vincula a coleta à rota e a coloca EM_ROTA
    admin.post(f"/fichas/{coleta}/rota", data={"rota_id": cenario["rota"], "csrf_token": CSRF})
    admin.post(f"/fichas/{coleta}/status", data={"destino": "EM_ROTA", "csrf_token": CSRF})
    # motorista da rota registra a coleta
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", "SenhaCampo2026")
    m1.post(f"/fichas/{coleta}/status", data={"destino": "COLETADO", "csrf_token": CSRF})
    # admin dá baixa no frete
    admin.post(f"/fichas/{coleta}/baixa", data={"csrf_token": CSRF})
    with app.app_context():
        f = db.session.get(Ficha, coleta)
        assert f.status == "COLETADO" and f.frete_pago and f.finalizado_em is not None
        assert [h.para for h in f.historico] == ["EM_ROTA", "COLETADO"]


def test_dado_persiste_apos_reiniciar(tmp_path, monkeypatch):
    monkeypatch.setenv("CARREX_ADMIN_SENHA", SENHA_ADMIN)
    from app import create_app
    from models import db
    uri = f"sqlite:///{tmp_path / 'p.db'}"
    app1 = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": uri})
    c1 = app1.test_client()
    with c1.session_transaction() as s: s["csrf"] = CSRF
    entrar(c1)
    c1.post("/clientes", data={"nome": "Persistente Ltda", "csrf_token": CSRF})
    with app1.app_context():
        db.session.remove(); db.engine.dispose()
    app2 = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": uri})
    c2 = app2.test_client()
    with c2.session_transaction() as s: s["csrf"] = CSRF
    entrar(c2)
    assert "Persistente Ltda" in c2.get("/clientes").get_data(as_text=True)
