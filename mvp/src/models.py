"""Persistência (detalhe, segundo Martin, 2019).

Cliente 1—N Ficha · Rota 1—N Ficha · Usuario 1—N Rota (motorista/ajudante) · Ficha 1—N HistoricoStatus
"""
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    senha_hash = db.Column(db.String(200), nullable=False)
    perfil = db.Column(db.String(20), nullable=False)  # admin | motorista | ajudante | cliente
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("cliente.id"))  # só para perfil cliente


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
    ajudante_id = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    motorista = db.relationship("Usuario", foreign_keys=[motorista_id])
    ajudante = db.relationship("Usuario", foreign_keys=[ajudante_id])
    fichas = db.relationship("Ficha", backref="rota", lazy=True)

    def tem_membro(self, usuario_id) -> bool:
        return usuario_id is not None and usuario_id in (self.motorista_id, self.ajudante_id)


class Ficha(db.Model):
    __table_args__ = (db.UniqueConstraint("direcao", "numero"),)
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)
    tipo = db.Column(db.String(10), nullable=False)
    direcao = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    destinatario = db.Column(db.String(120), nullable=False)
    destinatario_telefone = db.Column(db.String(30))  # dado pessoal: não sai na API (minimização)
    cidade = db.Column(db.String(80))
    valor_frete = db.Column(db.Float, nullable=False)
    frete_pago = db.Column(db.Boolean, nullable=False, default=False)
    criado_em = db.Column(db.DateTime, default=datetime.now)
    finalizado_em = db.Column(db.DateTime)
    cliente_id = db.Column(db.Integer, db.ForeignKey("cliente.id"), nullable=False)
    rota_id = db.Column(db.Integer, db.ForeignKey("rota.id"))
    historico = db.relationship("HistoricoStatus", backref="ficha", lazy=True,
                                order_by="HistoricoStatus.id")


class HistoricoStatus(db.Model):
    """Trilha de auditoria: quem mudou o estado, de quê para quê e quando."""
    id = db.Column(db.Integer, primary_key=True)
    ficha_id = db.Column(db.Integer, db.ForeignKey("ficha.id"), nullable=False)
    de = db.Column(db.String(20))
    para = db.Column(db.String(20), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    usuario = db.relationship("Usuario")
    em = db.Column(db.DateTime, default=datetime.now)  # hora local do servidor
