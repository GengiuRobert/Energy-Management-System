import pika
import json
import asyncio
import threading
import time
from app.websocket_manager import manager
from common.rabbitmq_client import SYNC_EXCHANGE, get_rabbitmq_connection

def start_notification_consumer():
    try:
        print("Checking RabbitMQ connection before starting notification consumer...")
        get_rabbitmq_connection().close()
        print("RabbitMQ connection is OK.")
    except Exception as e:
        print(f"Error connecting to RabbitMQ: {e}")
        
    consumer_thread = threading.Thread(target=run_notification_consumer, daemon=True)
    consumer_thread.start()
    print("RabbitMQ notification consumer started.")


def run_notification_consumer():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()
            channel.exchange_declare(exchange=SYNC_EXCHANGE, exchange_type='topic', durable=True)
            
            queue_name = 'notification_queue'
            channel.queue_declare(queue=queue_name, durable=True)
            channel.queue_bind(
                exchange=SYNC_EXCHANGE, 
                queue=queue_name, 
                routing_key='notification.overconsumption'
            )
            
            print(' [*] Notification Consumer: Waiting for overconsumption notifications...')
            
            channel.basic_consume(
                queue=queue_name, 
                on_message_callback=notification_callback
            )
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError as e:
            print(f"Notification Consumer: Connection lost: {e}. Restarting in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"Notification Consumer: Unknown error: {e}. Restarting...")
            time.sleep(5)


def notification_callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print(f" [Notification] Received: {message}")
        
        user_id = str(message['user_id'])
        notification_json = json.dumps({
            "type": message['type'],
            "notification_id": message['notification_id'],
            "device_id": message['device_id'],
            "device_name": message['device_name'],
            "consumption": message['consumption'],
            "limit": message['limit'],
            "timestamp": message['timestamp'],
            "message": message['message']
        })
        
        asyncio.run(manager.send_personal_message(notification_json, user_id))
        
        print(f" [WebSocket] Notification sent to user {user_id}")
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"Error processing notification: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)