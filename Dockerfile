FROM python:3.12-slim
WORKDIR /app
COPY index.html server.py catalog.js v2.js v2.css ./
ENV PYTHONUNBUFFERED=1
USER 65534:65534
CMD ["python","server.py"]
