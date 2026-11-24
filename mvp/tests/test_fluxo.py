"""Fluxo ponta a ponta do Incremento 1: login -> cliente -> ficha -> lista, com persistência."""
import pytest
from app import create_app
from models import db, Ficha


@pytest.fixture
def cliente_http(tmp_path):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 't.db'}"})
    return app, app.test_client()


def entrar(c):
    return c.post("/login", data={"email": "admin@carrex.local", "senha": "1234"})


def test_sem_login_vai_para_tela_de_login(cliente_http):
    _, c = cliente_http
    r = c.get("/fichas")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_emitir_e_listar_ficha(cliente_http):
    app, c = cliente_http
    entrar(c)
    c.post("/clientes", data={"nome": "Comercial Alfa", "cidade": "Goiânia"})
    r = c.post("/fichas/nova", data={"tipo": "COLETA", "direcao": "GYN_BSB", "cliente_id": 1,
                                     "destinatario": "Loja Beta", "cidade": "Brasília", "valor_frete": "150"})
    assert r.status_code == 302
    lista = c.get("/fichas").get_data(as_text=True)
    assert "Loja Beta" in lista and "PENDENTE" in lista
    with app.app_context():
        assert Ficha.query.one().numero == 1


def test_ficha_invalida_nao_e_gravada(cliente_http):
    app, c = cliente_http
    entrar(c)
    c.post("/clientes", data={"nome": "Comercial Alfa"})
    r = c.post("/fichas/nova", data={"tipo": "COLETA", "direcao": "GYN_BSB", "cliente_id": 1,
                                     "destinatario": "Loja", "valor_frete": "0"})
    assert "maior que zero" in r.get_data(as_text=True)
    with app.app_context():
        assert Ficha.query.count() == 0


def test_dado_persiste_apos_reiniciar(tmp_path):
    uri = f"sqlite:///{tmp_path / 'p.db'}"
    app1 = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": uri})
    c1 = app1.test_client()
    entrar(c1)
    c1.post("/clientes", data={"nome": "Persistente Ltda"})
    with app1.app_context():
        db.session.remove()
    app2 = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": uri})
    c2 = app2.test_client()
    entrar(c2)
    assert "Persistente Ltda" in c2.get("/clientes").get_data(as_text=True)
