"""Dados fictícios para demonstração (Demo Day e guia de reprodução). Uso: python seed_demo.py

Cria clientes, uma equipe de campo, uma rota de hoje e fichas em vários estados.
Senha de todos os usuários de demonstração: valor de CARREX_DEMO_SENHA (padrão: Demo2026Carrex).
Não roda se já houver fichas no banco.
"""
import os
from datetime import date

import seguranca
from app import create_app
from models import Cliente, Ficha, HistoricoStatus, Rota, Usuario, db

SENHA = os.environ.get("CARREX_DEMO_SENHA", "Demo2026Carrex")
# Conta de acesso do professor (perfil admin), criada só nos dados de demonstração.
PROFESSOR_EMAIL = "professor@carrex.local"
PROFESSOR_SENHA = os.environ.get("CARREX_PROFESSOR_SENHA", "ProfCeub2026")


def semear():
    app = create_app()
    with app.app_context():
        if Ficha.query.first():
            print("Banco já tem fichas; nada a fazer.")
            return
        admin = Usuario.query.filter_by(perfil="admin").first()
        h = seguranca.make_hash(SENHA)
        alfa = Cliente(nome="Comercial Alfa Ltda", documento="11.222.333/0001-81", cidade="Goiânia")
        beta = Cliente(nome="Distribuidora Beta", documento="44.555.666/0001-02", cidade="Brasília")
        db.session.add_all([alfa, beta]); db.session.flush()
        joao = Usuario(nome="João Motorista", email="joao@carrex.local", senha_hash=h, perfil="motorista")
        pedro = Usuario(nome="Pedro Motorista", email="pedro@carrex.local", senha_hash=h, perfil="motorista")
        ana = Usuario(nome="Ana Ajudante", email="ana@carrex.local", senha_hash=h, perfil="ajudante")
        cli = Usuario(nome="Contato Alfa", email="contato@alfa.local", senha_hash=h, perfil="cliente", cliente_id=alfa.id)
        prof = Usuario(nome="Professor (avaliação)", email=PROFESSOR_EMAIL,
                       senha_hash=seguranca.make_hash(PROFESSOR_SENHA), perfil="admin")
        db.session.add_all([joao, pedro, ana, cli, prof]); db.session.flush()
        manha = Rota(data=date.today(), descricao="GYN → BSB manhã", motorista_id=joao.id, ajudante_id=ana.id)
        tarde = Rota(data=date.today(), descricao="BSB → GYN tarde", motorista_id=pedro.id)
        db.session.add_all([manha, tarde]); db.session.flush()

        fichas = [
            ("ENTREGA", "GYN_BSB", "EM_ROTA", "Mercado Central", "Brasília", 180.0, alfa, manha),
            ("ENTREGA", "GYN_BSB", "EM_ROTA", "Farmácia Vida", "Taguatinga", 95.0, alfa, manha),
            ("COLETA", "GYN_BSB", "PENDENTE", "Depósito Norte", "Goiânia", 120.0, beta, None),
            ("ENTREGA", "BSB_GYN", "ENTREGUE", "Loja Horizonte", "Anápolis", 210.0, beta, tarde),
            ("COLETA", "BSB_GYN", "TENTATIVA", "Gráfica Ponto", "Brasília", 60.0, alfa, tarde),
        ]
        numeros = {"GYN_BSB": 0, "BSB_GYN": 0}
        for tipo, direcao, status, dest, cidade, valor, cliente, rota in fichas:
            numeros[direcao] += 1
            f = Ficha(numero=numeros[direcao], tipo=tipo, direcao=direcao, status=status, destinatario=dest,
                      cidade=cidade, valor_frete=valor, cliente_id=cliente.id, rota_id=rota.id if rota else None)
            db.session.add(f); db.session.flush()
            db.session.add(HistoricoStatus(ficha_id=f.id, de=None, para="PENDENTE", usuario_id=admin.id))
            if status != "PENDENTE":
                db.session.add(HistoricoStatus(ficha_id=f.id, de="PENDENTE", para="EM_ROTA", usuario_id=admin.id))
            if status in ("ENTREGUE", "TENTATIVA"):
                quem = pedro if rota is tarde else joao
                db.session.add(HistoricoStatus(ficha_id=f.id, de="EM_ROTA", para=status, usuario_id=quem.id))
        db.session.commit()
        print(f"Demo criada. Professor: {PROFESSOR_EMAIL} / {PROFESSOR_SENHA}")
        print(f"Demais usuários (senha {SENHA}): joao@ / pedro@ / ana@carrex.local, contato@alfa.local")


if __name__ == "__main__":
    semear()
