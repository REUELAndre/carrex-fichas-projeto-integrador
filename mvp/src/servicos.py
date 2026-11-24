"""Regras de negócio do Carrex Fichas: funções puras, sem Flask e sem banco (ADR-001).

Uma ficha representa uma coleta ou entrega da transportadora na rota Goiânia ⇄ Brasília.

Máquina de estados (Book, Ficha 14):
    PENDENTE -> EM_ROTA -> ENTREGUE | COLETADO          (fluxo feliz)
    EM_ROTA  -> TENTATIVA | PROBLEMA -> EM_ROTA | NA_BASE
    NA_BASE  -> RETIRADO_NA_BASE | EM_ROTA
    qualquer estado não final -> CANCELADO (só admin)
Estados finais: ENTREGUE, COLETADO, RETIRADO_NA_BASE, CANCELADO.
"""

PENDENTE = "PENDENTE"
EM_ROTA = "EM_ROTA"
TENTATIVA = "TENTATIVA"
PROBLEMA = "PROBLEMA"
NA_BASE = "NA_BASE"
ENTREGUE = "ENTREGUE"
COLETADO = "COLETADO"
RETIRADO_NA_BASE = "RETIRADO_NA_BASE"
CANCELADO = "CANCELADO"

ESTADOS = [PENDENTE, EM_ROTA, TENTATIVA, PROBLEMA, NA_BASE, ENTREGUE, COLETADO, RETIRADO_NA_BASE, CANCELADO]
FINAIS = {ENTREGUE, COLETADO, RETIRADO_NA_BASE, CANCELADO}

TIPOS = ("COLETA", "ENTREGA")
DIRECOES = ("GYN_BSB", "BSB_GYN")
PERFIS = ("admin", "motorista", "ajudante", "cliente")

ADMIN = {"admin"}
CAMPO = {"admin", "motorista", "ajudante"}

# (estado_atual, destino) -> perfis autorizados
TRANSICOES = {
    (PENDENTE, EM_ROTA): ADMIN,
    (PENDENTE, NA_BASE): ADMIN,
    (EM_ROTA, ENTREGUE): CAMPO,
    (EM_ROTA, COLETADO): CAMPO,
    (EM_ROTA, TENTATIVA): CAMPO,
    (EM_ROTA, PROBLEMA): CAMPO,
    (EM_ROTA, PENDENTE): ADMIN,
    (EM_ROTA, NA_BASE): ADMIN,
    (TENTATIVA, EM_ROTA): CAMPO,
    (TENTATIVA, PROBLEMA): CAMPO,
    (TENTATIVA, NA_BASE): ADMIN,
    (PROBLEMA, EM_ROTA): ADMIN,
    (PROBLEMA, NA_BASE): ADMIN,
    (NA_BASE, EM_ROTA): ADMIN,
    (NA_BASE, RETIRADO_NA_BASE): ADMIN,
}
for _estado in ESTADOS:
    if _estado not in FINAIS:
        TRANSICOES[(_estado, CANCELADO)] = ADMIN


class RegraNegocioError(ValueError):
    """Violação de regra de negócio (transição ou dado inválido)."""


class AcessoNegadoError(RegraNegocioError):
    """O perfil existe, mas não pode fazer isto (vira HTTP 403)."""


# ---------------------------------------------------------------- Incremento 1
def validar_ficha(tipo: str, direcao: str, cliente_id, destinatario: str, valor_frete) -> None:
    """A ficha nasce válida ou não nasce."""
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


# ---------------------------------------------------------------- Incremento 2
def eh_final(estado: str) -> bool:
    return estado in FINAIS


def transicionar(estado_atual: str, destino: str, perfil: str, *, tipo: str,
                 eh_da_rota: bool = True, tem_rota: bool = True) -> str:
    """Retorna o novo estado ou levanta RegraNegocioError / AcessoNegadoError.

    - transição fora do diagrama -> RegraNegocioError (HTTP 409)
    - perfil sem permissão, ou motorista/ajudante fora da própria rota -> AcessoNegadoError (HTTP 403)
    """
    if destino not in ESTADOS:
        raise RegraNegocioError(f"Estado '{destino}' não existe.")
    chave = (estado_atual, destino)
    if chave not in TRANSICOES:
        raise RegraNegocioError(f"Transição {estado_atual} -> {destino} não permitida.")
    if perfil not in TRANSICOES[chave]:
        raise AcessoNegadoError(f"Perfil '{perfil}' não autorizado para {estado_atual} -> {destino}.")
    if perfil in ("motorista", "ajudante") and not eh_da_rota:
        raise AcessoNegadoError("Esta ficha é de outra rota.")
    if destino == ENTREGUE and tipo != "ENTREGA":
        raise RegraNegocioError("Ficha de COLETA termina como COLETADO, não ENTREGUE.")
    if destino == COLETADO and tipo != "COLETA":
        raise RegraNegocioError("Ficha de ENTREGA termina como ENTREGUE, não COLETADO.")
    if destino == EM_ROTA and not tem_rota:
        raise RegraNegocioError("Vincule a ficha a uma rota antes de colocá-la EM_ROTA.")
    return destino


def acoes_disponiveis(estado_atual: str, perfil: str, *, tipo: str,
                      eh_da_rota: bool = True, tem_rota: bool = True) -> list:
    """Destinos que este perfil pode escolher agora (a tela só mostra botões válidos)."""
    destinos = []
    for (de, para) in TRANSICOES:
        if de != estado_atual:
            continue
        try:
            transicionar(de, para, perfil, tipo=tipo, eh_da_rota=eh_da_rota, tem_rota=tem_rota)
            destinos.append(para)
        except RegraNegocioError:
            pass
    return destinos


def pode_ver(perfil: str, *, eh_da_rota: bool, eh_do_cliente: bool) -> bool:
    """Admin vê tudo; equipe de campo, só a própria rota; cliente, só as próprias fichas."""
    if perfil == "admin":
        return True
    if perfil in ("motorista", "ajudante"):
        return eh_da_rota
    if perfil == "cliente":
        return eh_do_cliente
    return False


def validar_baixa(estado: str, frete_pago: bool, perfil: str) -> None:
    """Dar baixa no frete (pagamento recebido): só admin, só ficha concluída e ainda não paga."""
    if perfil != "admin":
        raise AcessoNegadoError("Só o administrativo dá baixa em frete.")
    if frete_pago:
        raise RegraNegocioError("Frete já está pago.")
    if estado not in FINAIS or estado == CANCELADO:
        raise RegraNegocioError("Só se dá baixa em ficha concluída (entregue, coletada ou retirada).")


def validar_alteracao(estado: str, perfil: str, acao: str = "editar") -> None:
    """CRUD com regra de domínio (Unidade 5): só o admin edita ou exclui, e só ficha PENDENTE.

    Ficha que já saiu para a rua tem histórico e pode ter frete a receber: não some nem muda de
    dados — o caminho é CANCELADO (rastreável), como a OS aprovada que “não pode simplesmente desaparecer”.
    """
    if perfil != "admin":
        raise AcessoNegadoError(f"Só o administrativo pode {acao} fichas.")
    if estado != PENDENTE:
        raise RegraNegocioError(f"Só é possível {acao} ficha PENDENTE; esta está {estado}. Use CANCELADO.")


def validar_senha(senha: str) -> None:
    """OWASP A07: senha mínima de 10 caracteres, com letras e números."""
    if not senha or len(senha) < 10:
        raise RegraNegocioError("A senha precisa de pelo menos 10 caracteres.")
    if not any(ch.isalpha() for ch in senha) or not any(ch.isdigit() for ch in senha):
        raise RegraNegocioError("A senha precisa ter letras e números.")


def validar_usuario(nome: str, email: str, perfil: str, cliente_id) -> None:
    if not nome or not nome.strip():
        raise RegraNegocioError("Nome obrigatório.")
    if not email or "@" not in email:
        raise RegraNegocioError("E-mail inválido.")
    if perfil not in PERFIS:
        raise RegraNegocioError("Perfil inválido.")
    if perfil == "cliente" and cliente_id is None:
        raise RegraNegocioError("Usuário do tipo cliente precisa estar vinculado a um cliente.")
