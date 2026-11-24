"""Interface web (detalhe). As rotas apenas orquestram: a regra mora em servicos.py."""
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario, Cliente, Ficha
import servicos


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_DATABASE_URI="sqlite:///carrex.db", SECRET_KEY="troque-em-producao")
    if config:
        app.config.update(config)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        if not Usuario.query.filter_by(email="admin@carrex.local").first():
            db.session.add(Usuario(nome="Administrador", email="admin@carrex.local",
                                   senha_hash=generate_password_hash("1234"), perfil="admin"))
            db.session.commit()

    @app.before_request
    def exigir_login():
        if request.endpoint not in ("login", "static") and "usuario_id" not in session:
            return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            u = Usuario.query.filter_by(email=request.form.get("email", "")).first()
            if u and check_password_hash(u.senha_hash, request.form.get("senha", "")):
                session["usuario_id"] = u.id
                return redirect(url_for("listar"))
            flash("E-mail ou senha inválidos.")
        return render_template("login.html")

    @app.get("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/")
    @app.get("/fichas")
    def listar():
        fichas = Ficha.query.order_by(Ficha.id.desc()).all()
        return render_template("fichas_lista.html", fichas=fichas)

    @app.route("/fichas/nova", methods=["GET", "POST"])
    def nova():
        clientes = Cliente.query.order_by(Cliente.nome).all()
        if request.method == "POST":
            try:
                valor = float(request.form.get("valor_frete") or 0)
                cliente_id = request.form.get("cliente_id", type=int)
                tipo, direcao = request.form.get("tipo"), request.form.get("direcao")
                servicos.validar_ficha(tipo, direcao, cliente_id, request.form.get("destinatario", ""), valor)
                maior = db.session.query(db.func.max(Ficha.numero)).filter_by(direcao=direcao).scalar()
                db.session.add(Ficha(numero=servicos.proximo_numero(maior), tipo=tipo, direcao=direcao,
                                     status=servicos.estado_inicial(), destinatario=request.form["destinatario"],
                                     cidade=request.form.get("cidade"), valor_frete=valor, cliente_id=cliente_id))
                db.session.commit()
                return redirect(url_for("listar"))
            except servicos.RegraNegocioError as e:
                flash(str(e))
        return render_template("ficha_form.html", clientes=clientes)

    @app.route("/clientes", methods=["GET", "POST"])
    def clientes():
        if request.method == "POST" and request.form.get("nome", "").strip():
            db.session.add(Cliente(nome=request.form["nome"].strip(), documento=request.form.get("documento"),
                                   cidade=request.form.get("cidade")))
            db.session.commit()
            return redirect(url_for("clientes"))
        return render_template("clientes.html", clientes=Cliente.query.order_by(Cliente.nome).all())

    return app


# Incremento 2 (Aula 16): máquina de estados + acesso por papel
# Incremento 3 (Aula 18): GET /api/v1/fichas retornando JSON

if __name__ == "__main__":
    create_app().run(debug=True)
