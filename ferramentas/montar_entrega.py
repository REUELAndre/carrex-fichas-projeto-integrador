"""Monta o .zip de entrega: agosto, setembro, outubro e a atividade final (novembro + dezembro = cópia Carrex).

Uso (na pasta Projeto_Integrador_Carrex, com o venv do mvp):
    python ferramentas/montar_entrega.py --github https://github.com/USUARIO/REPOSITORIO

Pré-requisito: os PDFs já gerados (python ferramentas/gerar_pdfs.py).
Saída: ../Entrega_Reuel_56405607_Desenvolvimento_de_Sistemas.zip
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gerar_pdfs  # noqa: E402  (reaproveita CSS, conversão markdown e o navegador)

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CURSO = RAIZ.parent
PDFS = CURSO / "Atividades_Mensais_PDF"
ROTEIRO = CURSO / "Roteiro_Apresentacao"
CICLO1 = CURSO / "Atividades_Agosto_Setembro"
TEXTOS = RAIZ / "ferramentas" / "entrega"
ZIP_NOME = "Entrega_Reuel_56405607_Desenvolvimento_de_Sistemas.zip"
FINAL = "04_Atividade_Final_Carrex"

MESES = {
    "01_Agosto": ("01_Agosto_2026_Atividades.pdf",
                  ["aula01_u1_pagina_inicial", "aula02_u2_protocolos", "aula03_u3_frontend", "aula04_u6_seguranca"]),
    "02_Setembro": ("02_Setembro_2026_Atividades.pdf", ["aula05_u4u5_fullstack", "aula06_revisao_conclusiva"]),
    "03_Outubro": ("03_Outubro_2026_Atividades.pdf", []),
}
IGNORAR = shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", "*.db", "*.pyc", "instance")


def preencher(texto, github):
    return texto.replace("{{GITHUB_URL}}", github).replace("{{ZIP_NOME}}", ZIP_NOME)


def md_para_pdf(md, destino, nav, titulo):
    corpo = gerar_pdfs.md_html(md)
    css = gerar_pdfs.CSS + "h1 { page-break-before: avoid; }"
    html = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title>'
            f"<style>{css}</style></head><body>{corpo}</body></html>")
    tmp = destino.with_suffix(".html")
    tmp.write_text(html, encoding="utf-8")
    gerar_pdfs.imprimir_pdf(nav, tmp, destino, espera_ms=3000)  # espera a imagem (atestado) carregar
    tmp.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--github", default="(link do repositório no GitHub)")
    ap.add_argument("--aviso", help="arquivo de texto com um aviso pessoal ao professor, inserido no início do "
                                    "comentário. Fica fora do repositório (pode conter dado sensível).")
    ap.add_argument("--atestado", help="imagem de documento pessoal (ex.: atestado) para a raiz do zip e o LEIA-ME. "
                                       "Nunca é copiada para o repositório.")
    args = ap.parse_args()
    nav = next((n for n in gerar_pdfs.NAVEGADORES if pathlib.Path(n).exists()), None)
    if not nav:
        sys.exit("Edge/Chrome não encontrado.")

    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp) / "entrega"
        base.mkdir()
        # LEIA-ME e comentário
        leia = preencher((TEXTOS / "LEIA-ME.md").read_text(encoding="utf-8"), args.github)
        if args.atestado:
            img = pathlib.Path(args.atestado)
            shutil.copy2(img, base / f"00_Atestado_Medico{img.suffix.lower()}")
            leia += ("\n## Atestado médico\n\n"
                     "Não consigo apresentar o trabalho na terça-feira, 15/12 (Demo Day). Envio o atestado médico, emitido em "
                     "07/12/2026 com repouso de 7 dias, para justificar a minha falta desta semana e a da semana que vem. "
                     f"O arquivo está na raiz do zip: `00_Atestado_Medico{img.suffix.lower()}`.\n\n"
                     f"![Atestado médico](00_Atestado_Medico{img.suffix.lower()})\n")
        (base / "00_LEIA-ME.md").write_text(leia, encoding="utf-8")
        md_para_pdf(leia, base / "00_LEIA-ME.pdf", nav, "LEIA-ME")
        coment = preencher((TEXTOS / "COMENTARIO_PARA_A_ATIVIDADE.md").read_text(encoding="utf-8"), args.github)
        if args.aviso:
            aviso = pathlib.Path(args.aviso).read_text(encoding="utf-8").strip()
            marca = "\n\n\n============================================================\n1. ACESSO DO PROFESSOR"
            if marca not in coment:
                sys.exit("Não achei onde inserir o aviso no comentário.")
            coment = coment.replace(marca, "\n\n" + aviso + marca, 1)
        (base / "COMENTARIO_PARA_A_ATIVIDADE.txt").write_text(coment, encoding="utf-8")
        # agosto, setembro, outubro
        for pasta, (pdf, aulas) in MESES.items():
            d = base / pasta
            d.mkdir()
            shutil.copy2(PDFS / pdf, d / pdf)
            for aula in aulas:
                shutil.copytree(CICLO1 / aula, d / aula, ignore=IGNORAR)
        shutil.copy2(RAIZ / "book" / "01_Ciclo1_Fichas_01_a_10.md",
                     base / "02_Setembro" / "Fichas_01_a_10_Caderno_de_Dinamicas.md")
        # atividade final: projeto (clone limpo, com histórico) + PDF + roteiro
        final = base / FINAL
        final.mkdir()
        shutil.copy2(PDFS / "04_Atividade_Final_Novembro_Dezembro_Carrex.pdf", final / "Atividade_Final_Novembro_Dezembro_Carrex.pdf")
        for arq in ("Roteiro_Apresentacao_Demo_Day.pdf", "Roteiro_Apresentacao_Demo_Day.md"):
            shutil.copy2(ROTEIRO / arq, final / arq)
        proj = final / "Projeto_Carrex_Fichas"
        subprocess.run(["git", "clone", "-q", str(RAIZ), str(proj)], check=True)
        subprocess.run(["git", "-C", str(proj), "remote", "remove", "origin"], check=True)
        if args.github.startswith("http"):
            subprocess.run(["git", "-C", str(proj), "remote", "add", "origin", args.github], check=True)
        # zip
        destino = CURSO / ZIP_NOME
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p in sorted(base.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(base).as_posix())
    print("gerado:", destino.name, f"{destino.stat().st_size / 1048576:.2f} MB")


if __name__ == "__main__":
    main()
