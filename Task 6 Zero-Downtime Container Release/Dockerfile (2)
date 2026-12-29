FROM python:3.12.8-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080 DB_PATH=/data/playlists.db
WORKDIR /app
RUN groupadd --system app && useradd --system --gid app --home-dir /nonexistent app \
    && mkdir -p /data && chown app:app /data
COPY --chown=app:app app/v2/app.py /app/app.py
USER app:app
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=2s --retries=12 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health/ready', timeout=1)"
CMD ["python","/app/app.py"]
