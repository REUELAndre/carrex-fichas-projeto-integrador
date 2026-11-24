"""Mini-cliente de API (U2 · AV1 item 2): GET e POST numa API pública e tratamento da resposta JSON.

Só biblioteca padrão. Uso: python mini_cliente_api.py
A API pública é a JSONPlaceholder (dados fictícios); o "post" simula o aviso de uma ficha entregue.
"""
import json
import time
import urllib.error
import urllib.request

BASE = "https://jsonplaceholder.typicode.com"


def requisitar(metodo: str, url: str, corpo: dict | None = None, timeout: float = 10.0):
    """Faz a requisição e devolve (status, cabeçalhos, json, ms). Erros viram mensagens, não quebram o programa."""
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(url, data=dados, method=metodo,
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "User-Agent": "carrex-mini-cliente/1.0"})
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            texto = resp.read().decode()
            ms = (time.perf_counter() - inicio) * 1000
            return resp.status, dict(resp.headers), json.loads(texto) if texto else None, ms
    except urllib.error.HTTPError as e:  # 4xx/5xx: o servidor respondeu, mas com erro
        return e.code, dict(e.headers), {"erro": e.reason}, (time.perf_counter() - inicio) * 1000
    except (urllib.error.URLError, TimeoutError) as e:  # sem rede, DNS, timeout
        return None, {}, {"erro": f"falha de conexão: {e}"}, (time.perf_counter() - inicio) * 1000
    except json.JSONDecodeError:
        return None, {}, {"erro": "resposta não é JSON"}, (time.perf_counter() - inicio) * 1000


def mostrar(titulo, status, cab, dados, ms):
    print(f"\n=== {titulo}")
    print(f"status: {status}  ·  tempo: {ms:.0f} ms  ·  content-type: {cab.get('Content-Type', '-')}")
    print(json.dumps(dados, ensure_ascii=False, indent=2)[:600])


def main():
    st, cab, usuario, ms = requisitar("GET", f"{BASE}/users/1")
    mostrar("GET /users/1", st, cab, usuario, ms)
    if st == 200:
        print(f"→ cliente: {usuario['name']} · cidade: {usuario['address']['city']}")

    aviso = {"title": "Ficha 42 entregue", "body": "Entrega GYN→BSB concluída pelo motorista.", "userId": 1}
    st, cab, criado, ms = requisitar("POST", f"{BASE}/posts", aviso)
    mostrar("POST /posts", st, cab, criado, ms)
    if st == 201:
        print(f"→ recurso criado com id {criado['id']} (a API fictícia não grava de verdade)")

    st, cab, nada, ms = requisitar("GET", f"{BASE}/users/99999")
    mostrar("GET /users/99999 (erro tratado)", st, cab, nada, ms)


if __name__ == "__main__":
    main()
