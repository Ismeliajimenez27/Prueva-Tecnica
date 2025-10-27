# Base image with Python
FROM python:3.11-slim

# Workdir
WORKDIR /app

# Copy project files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose FastAPI port
EXPOSE 8080

# Default command
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
