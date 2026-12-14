FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir "fastapi>=0.115" "uvicorn[standard]>=0.30" "pandas>=2.2" \
    "SQLAlchemy>=2.0" "psycopg2-binary>=2.9.10"
COPY core/ core/
COPY queries/ queries/
COPY backend/ backend/
EXPOSE 8000
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
