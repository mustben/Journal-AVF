# Construire depuis la racine du dépôt :
#   docker compose -f serveur/docker-compose.yml up -d --build
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    DOSSIER_DONNEES=/donnees VISIONNEUSE=/app/visionneuse.html PORT=8787

WORKDIR /app
COPY serveur/serveur.py serveur/visionneuse.py ./
COPY app/index.html ./app/index.html
# La construction échoue si l'app a changé d'une façon que la visionneuse ne sait pas adapter.
RUN python visionneuse.py --source app/index.html --sortie visionneuse.html && rm -r app \
 && useradd --system --uid 10001 --no-create-home journal \
 && mkdir -p /donnees && chown journal /donnees

USER journal
EXPOSE 8787
HEALTHCHECK --interval=60s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8787/sante',timeout=4)"
CMD ["python", "serveur.py"]
