FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir "pandas>=2.2" "numpy>=1.26" "SQLAlchemy>=2.0" "psycopg2-binary>=2.9.10" "requests>=2.32"
COPY pipeline/ pipeline/
CMD ["python", "-m", "pipeline.run"]
