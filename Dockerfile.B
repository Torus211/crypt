FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app_b.py crypto_utils.py ./
CMD ["python", "app_b.py"]