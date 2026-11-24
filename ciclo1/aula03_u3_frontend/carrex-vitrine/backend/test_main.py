"""Testes do Sprint 6: o contrato da API é o mesmo do dados.json."""
import json
import pathlib

from fastapi.testclient import TestClient

from main import app

c = TestClient(app)
ARQUIVO = json.loads((pathlib.Path(__file__).resolve().parents[1] / "dados.json").read_text(encoding="utf-8"))


def test_saude():
    assert c.get("/saude").json() == {"status": "ok"}


def test_servicos_mesmo_formato_do_dados_json():
    r = c.get("/servicos")
    assert r.status_code == 200 and r.json() == ARQUIVO
    assert set(r.json()[0]) == {"nome", "descricao", "tag", "preco"}


def test_filtro_por_tag():
    assert all(s["tag"] == "coleta" for s in c.get("/servicos?tag=coleta").json())


def test_inexistente_404():
    assert c.get("/servicos/999").status_code == 404


def test_docs_abre():
    assert c.get("/docs").status_code == 200


def test_cors_libera_o_front():
    r = c.get("/servicos", headers={"Origin": "http://127.0.0.1:5500"})
    assert r.headers["access-control-allow-origin"] == "http://127.0.0.1:5500"
