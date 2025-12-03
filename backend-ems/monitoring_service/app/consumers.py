import pika
import json
import datetime
import threading 
import time
from app.db import database, crud
from common.rabbitmq_client import SYNC_EXCHANGE, DATA_EXCHANGE, get_rabbitmq_connection, publish_message

def start_all_consumers():

    try:
        print("Checking RABBIT_MQ connection before starting the consumers...")
        get_rabbitmq_connection().close()
        print("RABBIT_MQ connection is OK.")
    except Exception as e:
        print(f"Error at connection at RABBIT_MQ: {e}. Trying to restart the threads...")
        
    sync_thread = threading.Thread(target=run_sync_consumer, daemon=True)
    data_thread = threading.Thread(target=run_data_consumer, daemon=True)
    
    sync_thread.start()
    data_thread.start()
    
    print("RABBIT_MQ consumers started in different threads.")


def run_sync_consumer():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()
            channel.exchange_declare(exchange=SYNC_EXCHANGE, exchange_type='topic', durable=True)
            
            result = channel.queue_declare(queue='', exclusive=True) 
            queue_name = result.method.queue
            
            channel.queue_bind(exchange=SYNC_EXCHANGE, queue=queue_name, routing_key='#')
            
            print(' [*] Sync Consumer: Wainting sync messages like (user.created, device.deleted, etc.)...')

            channel.basic_consume(queue=queue_name, on_message_callback=sync_callback)
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError as e:
            print(f"Sync Consumer: Connection lost: {e}. Restarting in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"Sync Consumer: Unknown error: {e}. Restarting...")
            time.sleep(5)

def sync_callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        routing_key = method.routing_key
        print(f" [Sync] Received {routing_key}: {message}")
        
        db = database.SessionLocal() 
        
        if routing_key == 'user.created':
            crud.upsert_synced_user(db, message)
        elif routing_key == 'user.deleted':
            crud.delete_synced_user(db, message['id'])
        elif routing_key == 'device.created':
            crud.upsert_synced_device(db, message)
        elif routing_key == 'device.deleted':
            crud.delete_synced_device(db, message['id'])
        
        db.close()
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"Error when processingg sync message {routing_key}: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False) 


import os
REPLICA_ID = os.getenv("REPLICA_ID", "1")  
INGESTION_QUEUE = f'ingestion_queue_{REPLICA_ID}'

def run_data_consumer():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()
            channel.exchange_declare(exchange=DATA_EXCHANGE, exchange_type='topic', durable=True)
            
            channel.queue_declare(queue=INGESTION_QUEUE, durable=True) 
            #channel.queue_bind(exchange=DATA_EXCHANGE, queue=DATA_QUEUE, routing_key=DATA_ROUTING_KEY)
            
            channel.basic_qos(prefetch_count=1)
            
            print(' [*] Data Consumer: Waiting measurements from the simulator...')
            channel.basic_consume(queue=INGESTION_QUEUE, on_message_callback=data_callback)
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError as e:
            print(f"Data Consumer: Connection lost: {e}. Restarting in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"Data Consumer:Unknown error: {e}. Restarting...")
            time.sleep(5)


def data_callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print(f" [Data] Received {message}")
        
        device_id = message['device_id']
        timestamp = datetime.datetime.fromisoformat(message['timestamp']) 
        value = float(message['measurement_value'])
        
        db = database.SessionLocal()
        
        crud.upsert_hourly_consumption(db, device_id, timestamp, value)
        
        device = db.query(crud.models.Device).filter(crud.models.Device.id == device_id).first()
        if device and device.user_id and device.max_consumption:
            current_date = timestamp.date()
            daily_consumption = crud.get_daily_total_consumption(db, device_id, current_date)
            
            print(f" [Data] Device {device_id} daily consumption on {current_date}: {daily_consumption} kWh (limit: {device.max_consumption} kWh)")
            
            if daily_consumption > device.max_consumption:
                start_of_day = datetime.datetime.combine(current_date, datetime.time.min)
                end_of_day = datetime.datetime.combine(current_date, datetime.time.max)
                
                existing_notification = db.query(crud.models.Notification).filter(
                    crud.models.Notification.device_id == device_id,
                    crud.models.Notification.timestamp >= start_of_day,
                    crud.models.Notification.timestamp <= end_of_day
                ).first()
                
                if not existing_notification:
                    notification_msg = f"Device '{device.name}' exceeded daily max consumption: {daily_consumption:.2f} kWh (limit: {device.max_consumption} kWh)"
                    notification = crud.create_notification(db, device.user_id, device_id, timestamp, notification_msg)
                    
                    print(f" [ALERT] Daily overconsumption detected for device {device_id}! Sending WebSocket notification...")
                    
                    send_notification_to_websocket(device.user_id, {
                        "type": "overconsumption",
                        "notification_id": notification.id,
                        "device_id": device_id,
                        "device_name": device.name,
                        "consumption": round(daily_consumption, 2),
                        "limit": device.max_consumption,
                        "timestamp": timestamp.isoformat(),
                        "message": notification_msg
                    })
        
        db.close()
        ch.basic_ack(delivery_tag=method.delivery_tag)
            
    except Exception as e:
        print(f"Error at processing the data message: {e}. The message is rejected.")
        import traceback
        traceback.print_exc()
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def send_notification_to_websocket(user_id: int, notification_data: dict):
    
    try:
        publish_message(
            SYNC_EXCHANGE, 
            'notification.overconsumption',  
            {
                "user_id": user_id,
                "type": notification_data["type"],
                "notification_id": notification_data["notification_id"],
                "device_id": notification_data["device_id"],
                "device_name": notification_data["device_name"],
                "consumption": notification_data["consumption"],
                "limit": notification_data["limit"],
                "timestamp": notification_data["timestamp"],
                "message": notification_data["message"]
            }
        )
        print(f" [RabbitMQ] Notification published for user {user_id}")
                
    except Exception as e:
        print(f" [RabbitMQ] Error sending notification: {e}")