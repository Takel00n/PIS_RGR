FROM python:3.12-slim
WORKDIR /app/frontend
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir "streamlit>=1.45" "plotly>=5.24" "pandas>=2.2" "requests>=2.32" \
    "SQLAlchemy>=2.0" "psycopg2-binary>=2.9.10"
COPY core/ /app/core/
COPY queries/ /app/queries/
COPY frontend/ /app/frontend/
EXPOSE 8501
CMD ["streamlit", "run", "Огляд.py", "--server.address=0.0.0.0", "--server.port=8501", \
     "--browser.gatherUsageStats=false"]
