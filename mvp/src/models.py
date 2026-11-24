"""Persistência (detalhe, segundo Martin, 2019). Cliente 1—N Ficha; Rota 1—N Ficha."""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    senha_hash = db.Column(db.String(200), nullable=False)
    perfil = db.Column(db.String(20), nullable=False)  # admin | motorista | ajudante | cliente
    ativo = db.Column(db.Boolean, nullable=False, default=True)


class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    documento = db.Column(db.String(20))
    cidade = db.Column(db.String(80))
    fichas = db.relationship("Ficha", backref="cliente", lazy=True)


class Rota(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    descricao = db.Column(db.String(120), nullable=False)
    motorista_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    motorista = db.relationship("Usuario", foreign_keys=[motorista_id])
    fichas = db.relationship("Ficha", backref="rota", lazy=True)


class Ficha(db.Model):
    __table_args__ = (db.UniqueConstraint("direcao", "numero"),)
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)
    tipo = db.Column(db.String(10), nullable=False)
    direcao = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    destinatario = db.Column(db.String(120), nullable=False)
    cidade = db.Column(db.String(80))
    valor_frete = db.Column(db.Float, nullable=False)
    frete_pago = db.Column(db.Boolean, nullable=False, default=False)
    criado_em = db.Column(db.DateTime, server_default=db.func.now())
    cliente_id = db.Column(db.Integer, db.ForeignKey("cliente.id"), nullable=False)
    rota_id = db.Column(db.Integer, db.ForeignKey("rota.id"))
