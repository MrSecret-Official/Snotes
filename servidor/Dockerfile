# Snotes Server en contenedor. Desde la carpeta que contiene este archivo y snotes_server.py:
#   docker build -t snotes-server .
#   docker run -d --name snotes -p 8787:8787 -p 47820:47820/udp \
#     -e SNOTES_PASSWORD='una-contraseña-larga' -v snotes-data:/data snotes-server
#
# Secret Studios · Desarrollado por MrSecret · © 2026 Secret Studios
FROM python:3-slim

RUN useradd --system --uid 10001 --home-dir /data --shell /usr/sbin/nologin snotes \
 && install -d -o snotes -g snotes -m 0700 /data

COPY --chmod=0755 snotes_server.py /app/snotes_server.py

USER snotes
ENV SNOTES_DATA=/data \
    SNOTES_PORT=8787 \
    SNOTES_NAME=snotes-docker \
    PYTHONUNBUFFERED=1
VOLUME ["/data"]
EXPOSE 8787/tcp 47820/udp

ENTRYPOINT ["python3", "/app/snotes_server.py"]
