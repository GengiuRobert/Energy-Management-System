import pika
import os
import json
import time

SYNC_EXCHANGE = 'sync_exchange'
DATA_EXCHANGE = 'data_exchange'

def get_rabbitmq_connection():
    RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
    credentials = pika.PlainCredentials('guest', 'guest')
    
    attempts = 10
    delay = 5
    
    for attempt in range(attempts):
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials))
            print("RABBIT_MQ Connection was established")
            return connection
        except pika.exceptions.AMPQConnectionError as e:
            print(f"Error when connecting to RABBIT_MQ (try {attempt+1}/{attempts}): {e}")
            time.sleep(delay)
    raise Exception("Could NOT connect to RABBIT_MQ")

def publish_message(exchange_name, routing_key, body):
    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()
        
        channel.exchange_declare(exchange=exchange_name, exchange_type='topic', durable=True)
        
        channel.basic_publish(
            exchange=exchange_name,
            routing_key=routing_key,
            body=json.dumps(body),
            properties=pika.BasicProperties(
                delivery_mode=2,  
            )
        )
        print(f" [RABBIT_MQ] Published {routing_key}: {body}")
        connection.close()
    except Exception as e:
        print(f"Error at publishing message RABBIT_MQ: {e}")