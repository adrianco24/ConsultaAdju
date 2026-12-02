FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && mkdir -p /data \
    && chown 10001:10001 /data
COPY servidor.py login.py docker_start.py admin.html datos_prueba.csv logo_unne.png ./
USER 10001:10001
CMD ["python", "docker_start.py"]
