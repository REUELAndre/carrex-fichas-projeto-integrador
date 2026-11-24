"""Regras de negócio do Carrex Fichas: funções puras, sem Flask e sem banco (ADR-001).

Uma ficha representa uma coleta ou entrega da transportadora na rota Goiânia ⇄ Brasília.
"""

# Estados da ficha
PENDENTE = "PENDENTE"

TIPOS = ("COLETA", "ENTREGA")
DIRECOES = ("GYN_BSB", "BSB_GYN")


class RegraNegocioError(ValueError):
    """Violação de regra de negócio (transição ou dado inválido)."""


def validar_ficha(tipo: str, direcao: str, cliente_id, destinatario: str, valor_frete) -> None:
    """Incremento 1: a ficha nasce válida ou não nasce."""
    if tipo not in TIPOS:
        raise RegraNegocioError("Tipo deve ser COLETA ou ENTREGA.")
    if direcao not in DIRECOES:
        raise RegraNegocioError("Direção deve ser GYN_BSB ou BSB_GYN.")
    if cliente_id is None:
        raise RegraNegocioError("Toda ficha pertence a um cliente.")
    if not destinatario or not destinatario.strip():
        raise RegraNegocioError("Destinatário obrigatório.")
    if valor_frete is None or valor_frete <= 0:
        raise RegraNegocioError("Valor do frete deve ser maior que zero.")


def estado_inicial() -> str:
    return PENDENTE


def proximo_numero(maior_numero_da_direcao) -> int:
    """Cada direção tem sua própria sequência de numeração (regra herdada do Carrex)."""
    return (maior_numero_da_direcao or 0) + 1
