FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/src HF_HOME=/cache
WORKDIR /app
COPY deploy/requirements.txt /app/deploy/requirements.txt
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.14.1 && \
    pip install --no-cache-dir -r deploy/requirements.txt
COPY src/legal_rag/serving /app/src/legal_rag/serving
CMD ["uvicorn","legal_rag.serving.api:app","--host","0.0.0.0","--port","8000","--workers","1"]
