"""API REST versionada /api/v1 (Incremento 3, hipótese H4; FERREIRA, 2021).

Camada fina: reaproveita a mesma regra (servicos.py) e as mesmas funções de acesso das telas,
então não existe regra duplicada. Autenticação pela sessão; PATCH exige o cabeçalho X-CSRF-Token.
"""
from flask import Blueprint, abort, jsonify, request

import servicos
from models import Ficha, db

api = Blueprint("api", __name__, url_prefix="/api/v1")


def ficha_json(f: Ficha) -> dict:
    """Minimização de dados (LGPD): sem telefone do destinatário nem documento do cliente."""
    return {
        "id": f.id,
        "numero": f.numero,
        "tipo": f.tipo,
        "direcao": f.direcao,
        "status": f.status,
        "cliente": f.cliente.nome if f.cliente else None,
        "destinatario": f.destinatario,
        "cidade": f.cidade,
        "rota": f.rota.descricao if f.rota else None,
        "valor_frete": f.valor_frete,
        "frete_pago": f.frete_pago,
        "criado_em": f.criado_em.isoformat() if f.criado_em else None,
        "finalizado_em": f.finalizado_em.isoformat() if f.finalizado_em else None,
    }


def _usuario():
    from app import usuario_atual
    return usuario_atual()


@api.get("/fichas")
def listar():
    from app import fichas_visiveis
    status = request.args.get("status") or None
    if status and status not in servicos.ESTADOS:
        return {"erro": f"status inválido: {status}"}, 400
    return jsonify([ficha_json(f) for f in fichas_visiveis(_usuario(), status)])


@api.get("/fichas/<int:ficha_id>")
def detalhar(ficha_id):
    from app import pode_ver_ficha
    f = db.session.get(Ficha, ficha_id) or abort(404)
    if not pode_ver_ficha(f, _usuario()):
        abort(403)
    return ficha_json(f)


@api.patch("/fichas/<int:ficha_id>/status")
def mudar_status(ficha_id):
    from app import aplicar_transicao, pode_ver_ficha
    f = db.session.get(Ficha, ficha_id) or abort(404)
    u = _usuario()
    if not pode_ver_ficha(f, u):
        abort(403)
    corpo = request.get_json(silent=True) or {}
    destino = corpo.get("status")
    if destino not in servicos.ESTADOS:
        return {"erro": "status inválido"}, 400
    try:
        aplicar_transicao(f, destino, u)
    except servicos.AcessoNegadoError as e:
        return {"erro": str(e)}, 403
    except servicos.RegraNegocioError as e:
        return {"erro": str(e)}, 409
    return ficha_json(f)


@api.post("/fichas")
def criar():
    """Create via API: 201 + Location (contrato REST da Unidade 5). Só admin."""
    from app import emitir_ficha
    u = _usuario()
    if u.perfil != "admin":
        return {"erro": "só o administrativo emite fichas"}, 403
    try:
        f = emitir_ficha(request.get_json(silent=True) or {}, u)
    except servicos.RegraNegocioError as e:
        return {"erro": str(e)}, 400
    return ficha_json(f), 201, {"Location": f"/api/v1/fichas/{f.id}"}


@api.delete("/fichas/<int:ficha_id>")
def excluir(ficha_id):
    """Delete via API: 204; ficha que já saiu → 409 (deve ser cancelada, não apagada)."""
    from app import excluir_ficha
    f = db.session.get(Ficha, ficha_id) or abort(404)
    try:
        excluir_ficha(f, _usuario())
    except servicos.AcessoNegadoError as e:
        return {"erro": str(e)}, 403
    except servicos.RegraNegocioError as e:
        return {"erro": str(e)}, 409
    return "", 204


@api.get("/resumo")
def resumo():
    """Contagem por estado e frete a receber: alimenta o painel (tela que consome a API)."""
    from app import fichas_visiveis
    fichas = fichas_visiveis(_usuario())
    por_estado = {e: 0 for e in servicos.ESTADOS}
    for f in fichas:
        por_estado[f.status] += 1
    a_receber = sum(f.valor_frete for f in fichas
                    if not f.frete_pago and f.status in servicos.FINAIS and f.status != servicos.CANCELADO)
    return {"total": len(fichas), "por_estado": por_estado, "frete_a_receber": round(a_receber, 2)}
