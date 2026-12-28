FROM python:3.14-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt --extra-index-url https://download.pytorch.org/whl/cpu
COPY src ./src
COPY models ./models
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
