FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY load_balancer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY common ./common
COPY load_balancer/app ./

CMD ["python", "-u", "load_balancer.py"]