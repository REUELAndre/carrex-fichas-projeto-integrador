"""Coleta os dados do relatório de 5 requisições reais (U2 · AV1 item 1).

Três requisições a serviços públicos e duas ao próprio Carrex Fichas (subido localmente numa thread).
Uso: python medir_requisicoes.py > evidencias/requisicoes_bruto.txt
"""
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.request

MVP = pathlib.Path(__file__).resolve().parents[2] / "mvp" / "src"
INTERESSE = ["Content-Type", "Content-Length", "Server", "Date", "Cache-Control", "Location",
             "Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Strict-Transport-Security"]


def subir_carrex(porta=5077):
    sys.path.insert(0, str(MVP))
    import os
    os.environ.setdefault("CARREX_ADMIN_SENHA", "SenhaRelatorio2026")
    from werkzeug.serving import make_server
    from app import create_app
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    srv = make_server("127.0.0.1", porta, app)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{porta}"


class SemRedirecionar(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def medir(metodo, url, corpo=None):
    req = urllib.request.Request(url, data=corpo, method=metodo, headers={"User-Agent": "carrex-relatorio/1.0",
                                                                          "Content-Type": "application/json"})
    abridor = urllib.request.build_opener(SemRedirecionar)
    t0 = time.perf_counter()
    try:
        resp = abridor.open(req, timeout=15)
        status, cab, tam = resp.status, resp.headers, len(resp.read())
    except urllib.error.HTTPError as e:
        status, cab, tam = e.code, e.headers, len(e.read())
    ms = (time.perf_counter() - t0) * 1000
    print(f"\n### {metodo} {url}")
    print(f"status={status}  tempo_ms={ms:.0f}  bytes_corpo={tam}")
    for nome in INTERESSE:
        if cab.get(nome):
            print(f"  {nome}: {cab.get(nome)[:140]}")


def main():
    local = subir_carrex()
    medir("GET", "https://httpbin.org/get")
    medir("HEAD", "https://www.gov.br/")
    medir("POST", "https://jsonplaceholder.typicode.com/posts", b'{"title":"Ficha 42 entregue","userId":1}')
    medir("GET", f"{local}/fichas")             # tela protegida sem login -> redirecionamento
    medir("GET", f"{local}/api/v1/fichas")      # API protegida sem login -> 401 JSON


if __name__ == "__main__":
    main()
