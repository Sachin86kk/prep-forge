FROM python:3.12-slim
WORKDIR /app
COPY index.html server.py catalog.js v2.js v2.css v3.js v3.css python-worker.js guides.js v4.js ./
ENV PYTHONUNBUFFERED=1
USER 65534:65534
CMD ["python","server.py"]
