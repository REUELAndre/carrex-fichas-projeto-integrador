"""Sprint 6 — back-end próprio com API REST (FastAPI). Contrato: GET /servicos no mesmo formato do dados.json.

Subir:  cd backend  ·  pip install -r requirements.txt  ·  uvicorn main:app --reload
Abrir:  http://127.0.0.1:8000/servicos  e  http://127.0.0.1:8000/docs
"""
import json
import pathlib

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

DADOS = pathlib.Path(__file__).resolve().parent / "dados.json"
if not DADOS.exists():  # rodando fora do contêiner: usa o arquivo do front-end
    DADOS = pathlib.Path(__file__).resolve().parents[1] / "dados.json"

app = FastAPI(title="Carrex · API de serviços", version="1.0")

# Libera o front-end servido em outra porta (CORS) — só leitura (GET)
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5500", "http://localhost:5500",
                                                  "http://127.0.0.1:8080", "http://localhost:8080"],
                   allow_methods=["GET"], allow_headers=["*"])


def carregar() -> list[dict]:
    return json.loads(DADOS.read_text(encoding="utf-8"))


@app.get("/saude")
def saude():
    return {"status": "ok"}


@app.get("/servicos")
def listar(tag: str | None = None):
    servicos = carregar()
    return [s for s in servicos if tag is None or s["tag"] == tag]


@app.get("/servicos/{indice}")
def detalhar(indice: int):
    servicos = carregar()
    if not 0 <= indice < len(servicos):
        raise HTTPException(status_code=404, detail="serviço não encontrado")
    return servicos[indice]
