# D1: Python base image
FROM python:3.12-slim

WORKDIR /app

# D2: Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# D3: Copy application code
COPY hello_api.py .

EXPOSE 8000

# D4: Start FastAPI server
CMD ["uvicorn", "hello_api:app", "--host", "0.0.0.0", "--port", "8000"]