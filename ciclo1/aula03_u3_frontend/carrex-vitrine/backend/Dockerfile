# Sprint 7 — receita da imagem: parte do Python, instala dependências, copia o código e sobe a API.
# Contexto de build = pasta carrex-vitrine (ver docker-compose.yml), para levar junto o dados.json.
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/main.py .
COPY dados.json .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
