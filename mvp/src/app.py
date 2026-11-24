"""Interface web (detalhe). As rotas apenas orquestram: a regra mora em servicos.py (ADR-001)."""
import os
from datetime import date, datetime
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request, session, url_for)

import seguranca
import servicos
from models import Cliente, Ficha, HistoricoStatus, Rota, Usuario, db

ROTAS_PUBLICAS = {"login", "static", "saude"}


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.environ.get("CARREX_DB", "sqlite:///carrex.db"),
        SECRET_KEY=seguranca.obter_secret_key(),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("CARREX_COOKIE_SEGURO") == "1",
    )
    if config:
        app.config.update(config)
    db.init_app(app)
    app.limitador_login = seguranca.RateLimiter(maximo=5, janela=300)

    with app.app_context():
        db.create_all()
        criar_admin_inicial()

    registrar_hooks(app)
    registrar_rotas(app)
    from api import api
    app.register_blueprint(api)
    return app


def criar_admin_inicial():
    """OWASP A07: o primeiro admin nunca nasce com senha fixa no código."""
    if Usuario.query.filter_by(perfil="admin").first():
        return
    senha, gerada = seguranca.senha_inicial_admin()
    db.session.add(Usuario(nome="Administrador", email="admin@carrex.local",
                           senha_hash=seguranca.make_hash(senha), perfil="admin"))
    db.session.commit()
    if gerada:
        print(f"[Carrex] Admin criado: admin@carrex.local / senha gerada: {senha}  (defina CARREX_ADMIN_SENHA)")


# ----------------------------------------------------------------- utilitários
def usuario_atual():
    return g.get("usuario")


def perfil_requerido(*perfis):
    def decorador(fn):
        @wraps(fn)
        def envolto(*args, **kwargs):
            if usuario_atual() is None or usuario_atual().perfil not in perfis:
                abort(403)
            return fn(*args, **kwargs)
        return envolto
    return decorador


def contexto_ficha(ficha, usuario):
    """Traduz banco -> parâmetros da regra pura."""
    return dict(tipo=ficha.tipo,
                eh_da_rota=bool(ficha.rota and ficha.rota.tem_membro(usuario.id)),
                tem_rota=ficha.rota_id is not None)


def pode_ver_ficha(ficha, usuario) -> bool:
    return servicos.pode_ver(usuario.perfil,
                             eh_da_rota=bool(ficha.rota and ficha.rota.tem_membro(usuario.id)),
                             eh_do_cliente=usuario.cliente_id is not None and usuario.cliente_id == ficha.cliente_id)


def fichas_visiveis(usuario, status=None):
    q = Ficha.query
    if usuario.perfil in ("motorista", "ajudante"):
        q = q.join(Rota).filter((Rota.motorista_id == usuario.id) | (Rota.ajudante_id == usuario.id))
    elif usuario.perfil == "cliente":
        q = q.filter(Ficha.cliente_id == (usuario.cliente_id or -1))
    elif usuario.perfil != "admin":
        return []
    if status:
        q = q.filter(Ficha.status == status)
    return q.order_by(Ficha.id.desc()).all()


def aplicar_transicao(ficha, destino, usuario):
    """Valida pela regra pura, aplica e registra no histórico. Levanta RegraNegocioError."""
    novo = servicos.transicionar(ficha.status, destino, usuario.perfil, **contexto_ficha(ficha, usuario))
    db.session.add(HistoricoStatus(ficha_id=ficha.id, de=ficha.status, para=novo, usuario_id=usuario.id))
    ficha.status = novo
    if servicos.eh_final(novo):
        ficha.finalizado_em = datetime.now()
    db.session.commit()
    return ficha


def _ler_dados_ficha(dados):
    """Converte formulário/JSON em parâmetros validados pela regra pura. Levanta RegraNegocioError."""
    try:
        valor = float(dados.get("valor_frete") or 0)
    except (TypeError, ValueError):
        raise servicos.RegraNegocioError("Valor do frete inválido.")
    try:
        cliente_id = int(dados.get("cliente_id")) if dados.get("cliente_id") not in (None, "") else None
    except (TypeError, ValueError):
        cliente_id = None
    if cliente_id is not None and db.session.get(Cliente, cliente_id) is None:
        cliente_id = None
    tipo, direcao = dados.get("tipo"), dados.get("direcao")
    destinatario = str(dados.get("destinatario") or "")
    servicos.validar_ficha(tipo, direcao, cliente_id, destinatario, valor)
    return dict(tipo=tipo, direcao=direcao, cliente_id=cliente_id, destinatario=destinatario.strip(),
                destinatario_telefone=dados.get("destinatario_telefone") or None,
                cidade=dados.get("cidade") or None, valor_frete=valor)


def proximo_numero_da(direcao):
    maior = db.session.query(db.func.max(Ficha.numero)).filter_by(direcao=direcao).scalar()
    return servicos.proximo_numero(maior)


def emitir_ficha(dados, usuario):
    """Create do CRUD (tela e API usam a mesma função)."""
    campos = _ler_dados_ficha(dados)
    ficha = Ficha(numero=proximo_numero_da(campos["direcao"]), status=servicos.estado_inicial(), **campos)
    db.session.add(ficha)
    db.session.flush()
    db.session.add(HistoricoStatus(ficha_id=ficha.id, de=None, para=ficha.status, usuario_id=usuario.id))
    db.session.commit()
    return ficha


def atualizar_ficha(ficha, dados):
    """Update do CRUD: só ficha PENDENTE (validado antes). Mudar de direção gera número novo na outra sequência."""
    campos = _ler_dados_ficha(dados)
    if campos["direcao"] != ficha.direcao:
        ficha.numero = proximo_numero_da(campos["direcao"])
    for nome, valor in campos.items():
        setattr(ficha, nome, valor)
    db.session.commit()
    return ficha


def excluir_ficha(ficha, usuario):
    """Delete do CRUD com regra de domínio: só admin, só PENDENTE (senão, cancelar)."""
    servicos.validar_alteracao(ficha.status, usuario.perfil, "excluir")
    HistoricoStatus.query.filter_by(ficha_id=ficha.id).delete()
    db.session.delete(ficha)
    db.session.commit()


# ----------------------------------------------------------------- hooks
def registrar_hooks(app):
    @app.before_request
    def carregar_usuario_e_proteger():
        g.usuario = None
        uid = session.get("usuario_id")
        if uid is not None:
            u = db.session.get(Usuario, uid)
            g.usuario = u if (u and u.ativo) else None
        if request.method in seguranca.METODOS_QUE_MUDAM:
            enviado = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
            if not seguranca.csrf_valido(session, enviado):
                abort(403)
        if request.endpoint in ROTAS_PUBLICAS or request.endpoint is None:
            return None
        if g.usuario is None:
            if request.path.startswith("/api/"):
                return {"erro": "autenticação necessária"}, 401
            return redirect(url_for("login"))
        return None

    @app.after_request
    def cabecalhos(resposta):
        return seguranca.aplicar_cabecalhos(resposta)

    @app.context_processor
    def injetar():
        return {"csrf_token": lambda: seguranca.gerar_csrf(session), "usuario": usuario_atual()}

    @app.errorhandler(403)
    def proibido(_):
        if request.path.startswith("/api/"):
            return {"erro": "acesso negado"}, 403
        return render_template("erro.html", codigo=403, mensagem="Você não tem permissão para isto."), 403

    @app.errorhandler(404)
    def nao_encontrado(_):
        if request.path.startswith("/api/"):
            return {"erro": "não encontrado"}, 404
        return render_template("erro.html", codigo=404, mensagem="Página não encontrada."), 404


# ----------------------------------------------------------------- rotas
def registrar_rotas(app):
    @app.get("/saude")
    def saude():
        return {"status": "ok"}

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            chave = f"{request.remote_addr}|{email}"
            if app.limitador_login.bloqueado(chave):
                return render_template("login.html", erro="Muitas tentativas. Aguarde 5 minutos."), 429
            u = Usuario.query.filter_by(email=email).first()
            if u and u.ativo and seguranca.check_hash(request.form.get("senha", ""), u.senha_hash):
                app.limitador_login.limpar(chave)
                session.clear()  # evita fixação de sessão
                session["usuario_id"] = u.id
                return redirect(url_for("listar"))
            app.limitador_login.registrar(chave)
            flash("E-mail ou senha inválidos.")  # mensagem genérica: não revela se o e-mail existe
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # --------------------------------------------------------- painel (consome /api/v1)
    @app.get("/painel")
    def painel():
        return render_template("painel.html")

    # --------------------------------------------------------- fichas
    @app.get("/")
    @app.get("/fichas")
    def listar():
        status = request.args.get("status") or None
        if status and status not in servicos.ESTADOS:
            status = None
        return render_template("fichas_lista.html", fichas=fichas_visiveis(usuario_atual(), status),
                               estados=servicos.ESTADOS, filtro=status)

    @app.route("/fichas/nova", methods=["GET", "POST"])
    @perfil_requerido("admin")
    def nova():
        clientes = Cliente.query.order_by(Cliente.nome).all()
        if request.method == "POST":
            try:
                ficha = emitir_ficha(request.form, usuario_atual())
                flash(f"Ficha {ficha.numero} emitida.")
                return redirect(url_for("detalhe", ficha_id=ficha.id))
            except servicos.RegraNegocioError as e:
                flash(str(e))
        return render_template("ficha_form.html", clientes=clientes, ficha=None)

    @app.route("/fichas/<int:ficha_id>/editar", methods=["GET", "POST"])
    @perfil_requerido("admin")
    def editar(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        try:
            servicos.validar_alteracao(ficha.status, usuario_atual().perfil, "editar")
        except servicos.RegraNegocioError as e:
            flash(str(e))
            return redirect(url_for("detalhe", ficha_id=ficha.id))
        if request.method == "POST":
            try:
                atualizar_ficha(ficha, request.form)
                flash(f"Ficha {ficha.numero} atualizada.")
                return redirect(url_for("detalhe", ficha_id=ficha.id))
            except servicos.RegraNegocioError as e:
                db.session.rollback()
                flash(str(e))
        return render_template("ficha_form.html", clientes=Cliente.query.order_by(Cliente.nome).all(), ficha=ficha)

    @app.post("/fichas/<int:ficha_id>/excluir")
    @perfil_requerido("admin")
    def excluir(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        try:
            excluir_ficha(ficha, usuario_atual())
            flash(f"Ficha {ficha.numero} excluída.")
            return redirect(url_for("listar"))
        except servicos.RegraNegocioError as e:
            flash(str(e))
            return redirect(url_for("detalhe", ficha_id=ficha.id))

    @app.get("/fichas/<int:ficha_id>")
    def detalhe(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        u = usuario_atual()
        if not pode_ver_ficha(ficha, u):
            abort(403)
        acoes = servicos.acoes_disponiveis(ficha.status, u.perfil, **contexto_ficha(ficha, u))
        rotas = Rota.query.order_by(Rota.data.desc()).all() if u.perfil == "admin" else []
        return render_template("ficha_detalhe.html", ficha=ficha, acoes=acoes, rotas=rotas)

    @app.post("/fichas/<int:ficha_id>/status")
    def mudar_status(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        u = usuario_atual()
        if not pode_ver_ficha(ficha, u):
            abort(403)
        try:
            aplicar_transicao(ficha, request.form.get("destino", ""), u)
            flash(f"Ficha {ficha.numero}: {ficha.status}.")
        except servicos.AcessoNegadoError:
            abort(403)
        except servicos.RegraNegocioError as e:
            flash(str(e))
        return redirect(url_for("detalhe", ficha_id=ficha.id))

    @app.post("/fichas/<int:ficha_id>/rota")
    @perfil_requerido("admin")
    def vincular_rota(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        if servicos.eh_final(ficha.status):
            flash("Ficha concluída não muda de rota.")
        else:
            rota_id = request.form.get("rota_id", type=int)
            ficha.rota_id = rota_id if rota_id and db.session.get(Rota, rota_id) else None
            db.session.commit()
            flash("Rota atualizada.")
        return redirect(url_for("detalhe", ficha_id=ficha.id))

    @app.post("/fichas/<int:ficha_id>/baixa")
    @perfil_requerido("admin")
    def dar_baixa(ficha_id):
        ficha = db.session.get(Ficha, ficha_id) or abort(404)
        try:
            servicos.validar_baixa(ficha.status, ficha.frete_pago, usuario_atual().perfil)
            ficha.frete_pago = True
            db.session.commit()
            flash("Frete marcado como pago.")
        except servicos.RegraNegocioError as e:
            flash(str(e))
        return redirect(url_for("detalhe", ficha_id=ficha.id))

    # --------------------------------------------------------- cadastros (admin)
    @app.route("/clientes", methods=["GET", "POST"])
    @perfil_requerido("admin")
    def clientes():
        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            if nome:
                db.session.add(Cliente(nome=nome, documento=request.form.get("documento"),
                                       cidade=request.form.get("cidade")))
                db.session.commit()
                flash("Cliente cadastrado.")
            else:
                flash("Nome obrigatório.")
            return redirect(url_for("clientes"))
        return render_template("clientes.html", clientes=Cliente.query.order_by(Cliente.nome).all())

    @app.route("/rotas", methods=["GET", "POST"])
    @perfil_requerido("admin")
    def rotas():
        equipe = Usuario.query.filter(Usuario.perfil.in_(["motorista", "ajudante"]), Usuario.ativo).all()
        if request.method == "POST":
            motorista = db.session.get(Usuario, request.form.get("motorista_id", type=int) or 0)
            ajudante_id = request.form.get("ajudante_id", type=int)
            descricao = request.form.get("descricao", "").strip()
            if not motorista or motorista.perfil != "motorista":
                flash("Escolha um motorista.")
            elif not descricao:
                flash("Descrição obrigatória.")
            else:
                try:
                    dia = date.fromisoformat(request.form.get("data") or date.today().isoformat())
                except ValueError:
                    dia = date.today()
                db.session.add(Rota(data=dia, descricao=descricao, motorista_id=motorista.id,
                                    ajudante_id=ajudante_id or None))
                db.session.commit()
                flash("Rota criada.")
            return redirect(url_for("rotas"))
        return render_template("rotas.html", rotas=Rota.query.order_by(Rota.data.desc()).all(),
                               motoristas=[u for u in equipe if u.perfil == "motorista"],
                               ajudantes=[u for u in equipe if u.perfil == "ajudante"],
                               hoje=date.today().isoformat())

    @app.route("/usuarios", methods=["GET", "POST"])
    @perfil_requerido("admin")
    def usuarios():
        if request.method == "POST":
            try:
                email = request.form.get("email", "").strip().lower()
                perfil = request.form.get("perfil", "")
                cliente_id = request.form.get("cliente_id", type=int) if perfil == "cliente" else None
                servicos.validar_usuario(request.form.get("nome", ""), email, perfil, cliente_id)
                senha = request.form.get("senha", "")
                servicos.validar_senha(senha)
                if Usuario.query.filter_by(email=email).first():
                    raise servicos.RegraNegocioError("E-mail já cadastrado.")
                db.session.add(Usuario(nome=request.form["nome"].strip(), email=email, perfil=perfil,
                                       senha_hash=seguranca.make_hash(senha), cliente_id=cliente_id))
                db.session.commit()
                flash("Usuário criado.")
            except servicos.RegraNegocioError as e:
                flash(str(e))
            return redirect(url_for("usuarios"))
        return render_template("usuarios.html", usuarios=Usuario.query.order_by(Usuario.nome).all(),
                               clientes=Cliente.query.order_by(Cliente.nome).all(), perfis=servicos.PERFIS)


if __name__ == "__main__":
    create_app().run(debug=os.environ.get("CARREX_DEBUG") == "1")
