FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
VOLUME /data
ENV DB_PATH=/data/contacts_core.db
CMD ["python", "app.py"]