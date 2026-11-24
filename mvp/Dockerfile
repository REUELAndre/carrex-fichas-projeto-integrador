FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
WORKDIR /app/src

# Usuário sem privilégios (OWASP A05)
RUN useradd -r carrex && mkdir -p /app/dados && chown -R carrex /app
USER carrex

ENV CARREX_DB=sqlite:////app/dados/carrex.db
EXPOSE 5000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/saude')"
CMD ["python", "-c", "from app import create_app; create_app().run(host='0.0.0.0', port=5000)"]
