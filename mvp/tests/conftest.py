import sys, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import pytest

SENHA_ADMIN = "SenhaAdmin2026"
SENHA_PADRAO = "SenhaCampo2026"
CSRF = "token-de-teste"


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("CARREX_ADMIN_SENHA", SENHA_ADMIN)
    from app import create_app
    return create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'teste.db'}"})


@pytest.fixture
def novo_cliente_http(app):
    """Fábrica de navegadores independentes (cada um com sua sessão e seu token CSRF)."""
    def fabricar():
        c = app.test_client()
        with c.session_transaction() as s:
            s["csrf"] = CSRF
        return c
    return fabricar


def entrar(c, email="admin@carrex.local", senha=SENHA_ADMIN):
    r = c.post("/login", data={"email": email, "senha": senha, "csrf_token": CSRF})
    with c.session_transaction() as s:  # session.clear() no login troca a sessão: repõe o token
        s["csrf"] = CSRF
    return r


@pytest.fixture
def admin(novo_cliente_http):
    c = novo_cliente_http()
    entrar(c)
    return c


@pytest.fixture
def cenario(app):
    """Admin, dois motoristas, um ajudante, um usuário-cliente, uma rota e duas fichas."""
    import seguranca
    from models import db, Usuario, Cliente, Rota, Ficha
    with app.app_context():
        h = seguranca.make_hash(SENHA_PADRAO)
        alfa = Cliente(nome="Comercial Alfa", cidade="Goiânia")
        beta = Cliente(nome="Distribuidora Beta", cidade="Brasília")
        db.session.add_all([alfa, beta]); db.session.flush()
        m1 = Usuario(nome="Motorista Um", email="m1@carrex.local", senha_hash=h, perfil="motorista")
        m2 = Usuario(nome="Motorista Dois", email="m2@carrex.local", senha_hash=h, perfil="motorista")
        aj = Usuario(nome="Ajudante", email="aj@carrex.local", senha_hash=h, perfil="ajudante")
        cli = Usuario(nome="Cliente Alfa", email="alfa@cliente.local", senha_hash=h, perfil="cliente", cliente_id=alfa.id)
        db.session.add_all([m1, m2, aj, cli]); db.session.flush()
        rota = Rota(data=datetime.date.today(), descricao="GYN-BSB manhã", motorista_id=m1.id, ajudante_id=aj.id)
        db.session.add(rota); db.session.flush()
        entrega = Ficha(numero=1, tipo="ENTREGA", direcao="GYN_BSB", status="EM_ROTA", destinatario="Loja Gama",
                        destinatario_telefone="61 99999-0000", valor_frete=150.0, cliente_id=alfa.id, rota_id=rota.id)
        coleta = Ficha(numero=1, tipo="COLETA", direcao="BSB_GYN", status="PENDENTE", destinatario="Depósito Delta",
                       valor_frete=80.0, cliente_id=beta.id)
        db.session.add_all([entrega, coleta]); db.session.commit()
        return {"entrega": entrega.id, "coleta": coleta.id, "rota": rota.id, "alfa": alfa.id, "beta": beta.id}
