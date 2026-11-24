"""Regressão de segurança (OWASP Top 10) — cada teste é a evidência "depois" de um achado da Ficha 17."""
import seguranca
from conftest import CSRF, SENHA_PADRAO, entrar
from models import Ficha, Usuario, db


# A07 — sem senha padrão; hash com sal
def test_admin_inicial_nao_tem_senha_1234(novo_cliente_http):
    c = novo_cliente_http()
    r = entrar(c, senha="1234")
    assert r.status_code == 200 and "inválidos" in r.get_data(as_text=True)


def test_admin_sem_variavel_recebe_senha_aleatoria(monkeypatch):
    monkeypatch.delenv("CARREX_ADMIN_SENHA", raising=False)
    senha, gerada = seguranca.senha_inicial_admin()
    assert gerada and len(senha) >= 12 and senha != "1234"


def test_senha_guardada_com_hash_e_sal(app):
    with app.app_context():
        admin = Usuario.query.filter_by(email="admin@carrex.local").one()
        assert "SenhaAdmin2026" not in admin.senha_hash and "$" in admin.senha_hash
    assert seguranca.make_hash("abc") != seguranca.make_hash("abc")  # sal diferente a cada vez


def test_secret_key_nao_e_a_do_modelo(app):
    assert app.config["SECRET_KEY"] != "troque-em-producao" and len(app.config["SECRET_KEY"]) >= 32


# A07 — força bruta
def test_login_bloqueia_apos_5_tentativas(novo_cliente_http):
    c = novo_cliente_http()
    for _ in range(5):
        entrar(c, senha="errada")
    assert entrar(c).status_code == 429  # nem a senha certa entra durante o bloqueio


def test_mensagem_de_login_nao_revela_se_email_existe(novo_cliente_http):
    a = entrar(novo_cliente_http(), "nao-existe@x.com", "qualquer").get_data(as_text=True)
    b = entrar(novo_cliente_http(), "admin@carrex.local", "errada").get_data(as_text=True)
    assert "E-mail ou senha inválidos." in a and "E-mail ou senha inválidos." in b


# A01/A08 — CSRF
def test_post_sem_csrf_e_barrado(app, admin):
    r = admin.post("/clientes", data={"nome": "Sem Token"})
    assert r.status_code == 403
    r = admin.post("/clientes", data={"nome": "Token Errado", "csrf_token": "falso"})
    assert r.status_code == 403


# A03 — injeção (SQLAlchemy parametriza) e XSS (Jinja escapa)
def test_sql_injection_no_login_nao_entra(novo_cliente_http):
    r = entrar(novo_cliente_http(), "admin@carrex.local' OR '1'='1", "x")
    assert "inválidos" in r.get_data(as_text=True)


def test_xss_e_escapado(admin):
    admin.post("/clientes", data={"nome": "<script>alert(1)</script>", "csrf_token": CSRF})
    html = admin.get("/clientes").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html


# A05 — cabeçalhos
def test_cabecalhos_de_seguranca(novo_cliente_http):
    h = novo_cliente_http().get("/login").headers
    assert "script-src 'self'" in h["Content-Security-Policy"]
    assert h["X-Content-Type-Options"] == "nosniff" and h["X-Frame-Options"] == "DENY"


def test_cookie_de_sessao_httponly(novo_cliente_http):
    c = novo_cliente_http()
    r = entrar(c)
    cookie = r.headers.get("Set-Cookie", "")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


# A01 — controle de acesso por papel nas telas
def test_motorista_nao_abre_telas_de_admin(app, cenario, novo_cliente_http):
    m = novo_cliente_http(); entrar(m, "m1@carrex.local", SENHA_PADRAO)
    for url in ("/clientes", "/rotas", "/usuarios", "/fichas/nova"):
        assert m.get(url).status_code == 403


def test_motorista_so_ve_fichas_da_propria_rota(app, cenario, novo_cliente_http):
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", SENHA_PADRAO)
    m2 = novo_cliente_http(); entrar(m2, "m2@carrex.local", SENHA_PADRAO)
    assert "Loja Gama" in m1.get("/fichas").get_data(as_text=True)
    assert "Loja Gama" not in m2.get("/fichas").get_data(as_text=True)
    assert m2.get(f"/fichas/{cenario['entrega']}").status_code == 403


def test_motorista_de_outra_rota_nao_altera(app, cenario, novo_cliente_http):
    m2 = novo_cliente_http(); entrar(m2, "m2@carrex.local", SENHA_PADRAO)
    r = m2.post(f"/fichas/{cenario['entrega']}/status", data={"destino": "ENTREGUE", "csrf_token": CSRF})
    assert r.status_code == 403
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]).status == "EM_ROTA"


def test_motorista_nao_cancela(app, cenario, novo_cliente_http):
    m1 = novo_cliente_http(); entrar(m1, "m1@carrex.local", SENHA_PADRAO)
    r = m1.post(f"/fichas/{cenario['entrega']}/status", data={"destino": "CANCELADO", "csrf_token": CSRF})
    assert r.status_code == 403


def test_ajudante_da_rota_registra_entrega(app, cenario, novo_cliente_http):
    aj = novo_cliente_http(); entrar(aj, "aj@carrex.local", SENHA_PADRAO)
    aj.post(f"/fichas/{cenario['entrega']}/status", data={"destino": "ENTREGUE", "csrf_token": CSRF})
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]).status == "ENTREGUE"


def test_cliente_ve_so_as_suas_e_sem_telefone(app, cenario, novo_cliente_http):
    c = novo_cliente_http(); entrar(c, "alfa@cliente.local", SENHA_PADRAO)
    lista = c.get("/fichas").get_data(as_text=True)
    assert "Loja Gama" in lista and "Depósito Delta" not in lista
    detalhe = c.get(f"/fichas/{cenario['entrega']}").get_data(as_text=True)
    assert "99999-0000" not in detalhe
    assert c.get(f"/fichas/{cenario['coleta']}").status_code == 403


def test_reabrir_ficha_entregue_e_recusado(app, admin, cenario):
    admin.post(f"/fichas/{cenario['entrega']}/status", data={"destino": "ENTREGUE", "csrf_token": CSRF})
    r = admin.post(f"/fichas/{cenario['entrega']}/status", data={"destino": "EM_ROTA", "csrf_token": CSRF},
                   follow_redirects=True)
    assert "não permitida" in r.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Ficha, cenario["entrega"]).status == "ENTREGUE"


def test_usuario_com_senha_fraca_nao_e_criado(app, admin):
    admin.post("/usuarios", data={"nome": "Fraco", "email": "fraco@x.com", "senha": "1234",
                                  "perfil": "motorista", "csrf_token": CSRF})
    with app.app_context():
        assert Usuario.query.filter_by(email="fraco@x.com").first() is None
