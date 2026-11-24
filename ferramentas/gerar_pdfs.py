"""Gera um PDF por entrega parcial (EP1..EP4) a partir do Book.

Uso (na pasta Projeto_Integrador_Carrex, com o venv do mvp):
    python -m pip install markdown
    python ferramentas/gerar_pdfs.py

Saída: ../Entregas_PDF/EP1_....pdf etc. Usa o Microsoft Edge (ou Chrome) em modo headless.
Diagramas Mermaid são desenhados no navegador antes da impressão.
"""
import base64
import pathlib
import re
import subprocess
import sys
import urllib.request

import markdown

RAIZ = pathlib.Path(__file__).resolve().parents[1]
BOOK = RAIZ / "book"
EVID = RAIZ / "evidencias"
SAIDA = RAIZ.parent / "Entregas_PDF"
TMP = RAIZ / "ferramentas" / "_html"
MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #1d2330; line-height: 1.45; }
.capa { padding-top: 70mm; page-break-after: always; }
.capa .tag { color: #1f3a5f; font-weight: 700; letter-spacing: .08em; }
.capa h1 { font-size: 26pt; margin: .2em 0; border: 0; page-break-before: avoid; }
.capa + h1 { page-break-before: avoid; }
.capa .sub { font-size: 13pt; color: #444; }
.capa table { margin-top: 2em; width: auto; }
h1 { font-size: 17pt; color: #1f3a5f; border-bottom: 2px solid #1f3a5f; padding-bottom: 4px; page-break-before: always; }
h2 { font-size: 13pt; color: #1f3a5f; margin-top: 1.2em; }
h3 { font-size: 11.5pt; }
table { border-collapse: collapse; width: 100%; margin: .6em 0; font-size: 9pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #c9ced6; padding: 4px 6px; vertical-align: top; text-align: left; }
th { background: #eef1f5; }
code { font-family: Consolas, monospace; font-size: 8.8pt; background: #f2f4f7; padding: 0 3px; }
pre { background: #f2f4f7; padding: 8px; font-size: 8.5pt; white-space: pre-wrap; border-radius: 4px; }
pre code { background: none; }
blockquote { border-left: 4px solid #1f3a5f; margin: .6em 0; padding: .2em .8em; background: #f6f8fb; }
img { max-width: 100%; border: 1px solid #c9ced6; margin: .4em 0; }
.print { page-break-inside: avoid; margin-bottom: .8em; }
.print p { margin: 0; font-size: 9pt; color: #555; }
.mermaid { text-align: center; margin: .6em 0; page-break-inside: avoid; }
.mermaid svg { max-height: 200mm !important; max-width: 100% !important; height: auto; width: auto; }
.rodape { font-size: 8.5pt; color: #777; margin-top: 2em; }
"""


def ler(nome):
    return (BOOK / nome).read_text(encoding="utf-8")


def secao(texto, titulo_inicio, proximo_prefixo="## "):
    """Recorta de '## titulo_inicio' até o próximo cabeçalho de mesmo nível."""
    linhas, dentro, out = texto.splitlines(), False, []
    for l in linhas:
        if l.startswith("## ") and l[3:].startswith(titulo_inicio):
            dentro = True
        elif dentro and l.startswith(proximo_prefixo) and not l[3:].startswith(titulo_inicio):
            break
        if dentro:
            out.append(l)
    return "\n".join(out)


def cabecalho_ficha(texto):
    return texto.split("\n", 1)[0]


def md_html(texto):
    # blocos mermaid viram <div class="mermaid"> antes do markdown
    blocos = []

    def guardar(m):
        blocos.append(m.group(1))
        return f"\n\nMERMAIDBLOCO{len(blocos) - 1}\n\n"

    texto = re.sub(r"```mermaid\n(.*?)```", guardar, texto, flags=re.S)
    html = markdown.markdown(texto, extensions=["tables", "fenced_code"])
    for i, b in enumerate(blocos):
        html = html.replace(f"<p>MERMAIDBLOCO{i}</p>", f'<div class="mermaid">{b}</div>')
    # links relativos não funcionam no PDF: mantém só o texto
    html = re.sub(r'<a href="(?!http)[^"]*">(.*?)</a>', r"\1", html)
    return html


def imagem(nome, legenda):
    dados = base64.b64encode((EVID / "prints" / nome).read_bytes()).decode()
    return (f'<div class="print"><img src="data:image/jpeg;base64,{dados}">'
            f"<p>{legenda}</p></div>")


def saida_pytest(arquivo, ultimas=None):
    linhas = (EVID / arquivo).read_text(encoding="utf-8", errors="replace").splitlines()
    if ultimas:
        linhas = linhas[-ultimas:]
    return "```\n" + "\n".join(linhas) + "\n```"


def capa(ep, titulo, data, conteudo):
    linhas = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in conteudo)
    return f"""<div class="capa">
<div class="tag">DESENVOLVIMENTO DE SISTEMAS · CEUB · 2026/2 · PROJETO INTEGRADOR</div>
<h1>{ep} — {titulo}</h1>
<div class="sub">Carrex Fichas · entrega de {data}</div>
<table>{linhas}
<tr><th>Equipe</th><td>[preencher nomes e matrículas]</td></tr>
<tr><th>Professor</th><td>Uender Amaral</td></tr></table>
</div>"""


def montar(ep):
    f16 = ler("16_Registro_Incrementos.md")
    if ep == 1:
        c = capa("EP1", "Book v1", "20/10/2026", [
            ("Conteúdo", "Problema, hipóteses, roteiro de incrementos, histórias e DoD"),
            ("Fichas", "1 a 10 (Ciclo 1), 11, 12 e 13")])
        md = "\n\n".join([ler("01_Ciclo1_Fichas_01_a_10.md"), ler("11_Hipoteses.md"),
                          ler("12_Incrementos_DoD.md"), ler("13_Historias.md")])
        return c, md, ""
    if ep == 2:
        c = capa("EP2", "Incremento 1 + Book v2", "10/11/2026", [
            ("Conteúdo", "Modelo de dados, máquina de estados, arquitetura, ADRs e Incremento 1"),
            ("Fichas", "14, 15 e 16 (Incremento 1)"), ("Versão", "tag Git inc1 · 13 testes")])
        md = "\n\n".join([
            ler("14_Modelo_Estados.md"), ler("15_Arquitetura_ADRs.md"),
            cabecalho_ficha(f16) + "\n\n" + secao(f16, "Incremento 1"),
            "## Evidência — saída do pytest no Incremento 1\n\n" + saida_pytest("pytest_inc1.txt"),
        ])
        return c, md, ""
    if ep == 3:
        c = capa("EP3", "Incremento 2 + validação + Book v3", "24/11/2026", [
            ("Conteúdo", "Máquina de estados, acesso por papel, segurança OWASP e roteiro de validação"),
            ("Fichas", "16 (Incremento 2), 17 e 18"), ("Versão", "tag Git inc2 · 56 testes")])
        md = "\n\n".join([
            cabecalho_ficha(f16) + "\n\n" + secao(f16, "Incremento 2"),
            ler("17_Testes.md"), ler("18_Validacao.md"),
            "# Evidências do Incremento 2\n\n## Saída do pytest\n\n" + saida_pytest("pytest_inc2.txt"),
        ])
        extra = ("<h2>Acesso por papel na prática</h2>"
                 + imagem("04_lista_fichas_motorista.jpg", "Motorista João vê só as fichas da própria rota.")
                 + imagem("06_detalhe_ficha_motorista.jpg", "Motorista só recebe os botões que pode usar (ENTREGUE, TENTATIVA, PROBLEMA).")
                 + imagem("05_motorista_403_clientes.jpg", "Motorista tentando abrir /clientes: HTTP 403.")
                 + imagem("03_detalhe_ficha_admin.jpg", "Admin: todas as transições válidas, vínculo de rota, baixa e histórico."))
        return c, md, extra
    if ep == 4:
        c = capa("EP4", "Book final + release v1.0", "08/12/2026", [
            ("Conteúdo", "Incremento 3 (API e painel), guia de reprodução, retrospectiva, pitch e release"),
            ("Fichas", "16 (Incremento 3), 19 e 20 + README e notas da versão"),
            ("Versão", "tag Git v1.0 · 69 testes")])
        md = "\n\n".join([
            cabecalho_ficha(f16) + "\n\n" + secao(f16, "Incremento 3") + "\n\n" + secao(f16, "Registro da", "## "),
            ler("19_Guia_Reproducao.md"), ler("20_Retrospectiva_Pitch.md"),
            "# README do repositório\n\n" + (RAIZ / "README.md").read_text(encoding="utf-8").split("\n", 1)[1],
            "# Notas da versão\n\n" + (RAIZ / "CHANGELOG.md").read_text(encoding="utf-8").split("\n", 1)[1],
            "# Evidências da release v1.0\n\n## Saída do pytest (final)\n\n" + saida_pytest("pytest_v1.0.txt", 80),
        ])
        extra = ("<h2>Telas da versão 1.0</h2>"
                 + imagem("00_login.jpg", "Tela de login (POST com token CSRF).")
                 + imagem("02_lista_fichas_admin.jpg", "Lista de fichas do admin, com estado, rota e frete.")
                 + imagem("01_painel_api_admin.jpg", "Painel: totais e ações rápidas carregados só pela API /api/v1."))
        return c, md, extra
    raise ValueError(ep)


NOMES = {1: "EP1_Book_v1_20-10", 2: "EP2_Incremento1_Book_v2_10-11",
         3: "EP3_Incremento2_Validacao_Book_v3_24-11", 4: "EP4_Book_Final_Release_v1.0_08-12"}


def main():
    SAIDA.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    mermaid = TMP / "mermaid.min.js"
    if not mermaid.exists():
        urllib.request.urlretrieve(MERMAID_URL, mermaid)
    nav = next((n for n in NAVEGADORES if pathlib.Path(n).exists()), None)
    if not nav:
        sys.exit("Edge/Chrome não encontrado.")
    for ep, nome in NOMES.items():
        capa_html, md, extra = montar(ep)
        corpo = md_html(md)
        html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>{nome}</title><style>{CSS}</style>
<script src="mermaid.min.js"></script></head><body>
{capa_html}{corpo}{extra}
<p class="rodape">Carrex Fichas · Projeto Integrador · CEUB · Professor Uender Amaral</p>
<script>mermaid.initialize({{startOnLoad:true, theme:'neutral', securityLevel:'strict'}});</script>
</body></html>"""
        arq = TMP / f"{nome}.html"
        arq.write_text(html, encoding="utf-8")
        pdf = SAIDA / f"{nome}.pdf"
        subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", arq.as_uri()],
                       check=True, capture_output=True)
        print("gerado:", pdf.name, f"{pdf.stat().st_size // 1024} KB")
    gerar_roteiro(nav)


def gerar_roteiro(nav):
    """Roteiro do Demo Day: ../Roteiro_Apresentacao/Roteiro_Apresentacao_Demo_Day.md -> .pdf"""
    origem = RAIZ.parent / "Roteiro_Apresentacao" / "Roteiro_Apresentacao_Demo_Day.md"
    if not origem.exists():
        return
    corpo = md_html(origem.read_text(encoding="utf-8"))
    css = CSS + "h1 { page-break-before: avoid; } h2 { page-break-before: auto; border-top: 1px solid #d9dde3; padding-top: .4em; }"
    html = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Roteiro</title>'
            f"<style>{css}</style></head><body>{corpo}</body></html>")
    arq = TMP / "roteiro.html"
    arq.write_text(html, encoding="utf-8")
    pdf = origem.with_suffix(".pdf")
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", arq.as_uri()], check=True, capture_output=True)
    print("gerado:", pdf.name, f"{pdf.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
