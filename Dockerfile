FROM python:3.12-slim
WORKDIR /app
ENV DATA_DIR=/data PORT=5000 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py test_app.py ./
COPY templates/ templates/
EXPOSE 5000
CMD ["python", "app.py"]
