"""Segurança (OWASP Top 10), no padrão do laboratório Conecta Bairro: só biblioteca padrão.

Cada função corrige um risco encontrado no Incremento 1 (ver Book, Ficha 17):
  A02/A07  senha com hash scrypt + sal; sem senha padrão; SECRET_KEY fora do código
  A01/A08  token CSRF em todo POST/PATCH/DELETE
  A05      cabeçalhos de segurança (CSP, nosniff, X-Frame-Options, Referrer-Policy)
  A07      limite de tentativas de login (rate limit)
"""
import hashlib
import hmac
import os
import secrets
import time

METODOS_QUE_MUDAM = {"POST", "PUT", "PATCH", "DELETE"}


# ------------------------------------------------------------------ senhas
def make_hash(senha: str, sal: bytes | None = None) -> str:
    sal = sal or os.urandom(16)
    dk = hashlib.scrypt(senha.encode(), salt=sal, n=2**14, r=8, p=1)
    return f"{sal.hex()}${dk.hex()}"


def check_hash(senha: str, guardado: str) -> bool:
    try:
        sal_hex, dk_hex = guardado.split("$")
    except ValueError:
        return False
    calc = make_hash(senha, bytes.fromhex(sal_hex)).split("$")[1]
    return hmac.compare_digest(calc, dk_hex)


def senha_inicial_admin() -> tuple[str, bool]:
    """Senha do primeiro admin: da variável CARREX_ADMIN_SENHA ou aleatória. Retorna (senha, gerada?)."""
    senha = os.environ.get("CARREX_ADMIN_SENHA", "").strip()
    if senha:
        return senha, False
    return secrets.token_urlsafe(12), True


def obter_secret_key() -> str:
    """SECRET_KEY da variável de ambiente; sem ela, uma aleatória por execução (sessões caem ao reiniciar)."""
    return os.environ.get("CARREX_SECRET_KEY") or secrets.token_hex(32)


# ------------------------------------------------------------------ CSRF
def gerar_csrf(sessao) -> str:
    if "csrf" not in sessao:
        sessao["csrf"] = secrets.token_urlsafe(32)
    return sessao["csrf"]


def csrf_valido(sessao, enviado: str | None) -> bool:
    esperado = sessao.get("csrf")
    return bool(esperado and enviado and hmac.compare_digest(esperado, enviado))


# ------------------------------------------------------------------ cabeçalhos
CABECALHOS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; "
                               "img-src 'self' data:; object-src 'none'; base-uri 'self'; "
                               "form-action 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def aplicar_cabecalhos(resposta):
    for nome, valor in CABECALHOS.items():
        resposta.headers.setdefault(nome, valor)
    return resposta


# ------------------------------------------------------------------ rate limit
class RateLimiter:
    """Janela deslizante em memória: no máximo `maximo` eventos por chave em `janela` segundos."""

    def __init__(self, maximo: int = 5, janela: int = 300):
        self.maximo, self.janela, self._eventos = maximo, janela, {}

    def bloqueado(self, chave: str) -> bool:
        agora = time.time()
        recentes = [t for t in self._eventos.get(chave, []) if agora - t < self.janela]
        self._eventos[chave] = recentes
        return len(recentes) >= self.maximo

    def registrar(self, chave: str) -> None:
        self._eventos.setdefault(chave, []).append(time.time())

    def limpar(self, chave: str) -> None:
        self._eventos.pop(chave, None)
