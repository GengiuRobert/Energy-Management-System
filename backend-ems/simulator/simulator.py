from common.rabbitmq_client import get_rabbitmq_connection, DATA_EXCHANGE
import pika
import os
import time
import json
import datetime
import random

DEVICE_IDS_STR = os.getenv("DEVICE_IDS", "1,2,3,4,5,6") 
DEVICE_IDS = [int(id_str) for id_str in DEVICE_IDS_STR.split(',')]
ROUTING_KEY = 'data.measurement'

def get_simulated_consumption(hour):
    if 5 <= hour <= 8: 
        return random.uniform(0.5, 1.5)
    elif 18 <= hour <= 22: 
        return random.uniform(1.0, 3.0)
    elif 0 <= hour <= 4: 
        return random.uniform(0.1, 0.5)
    else: 
        return random.uniform(0.3, 1.0)

def start_simulation():
    print("Simulator starting...")
    
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()
            channel.exchange_declare(exchange=DATA_EXCHANGE, exchange_type='topic', durable=True)
            
            print(f"Connected to RABBIT_MQ. Simulating for devices: {DEVICE_IDS}")

            while True:
                for device_id in DEVICE_IDS:
                    now_utc = datetime.datetime.now(datetime.timezone.utc)
                    consumption = get_simulated_consumption(now_utc.hour)
                    
                    message = {
                        "timestamp": now_utc.isoformat(), 
                        "device_id": device_id,
                        "measurement_value": round(consumption, 4) 
                    }
                    
                    channel.basic_publish(
                        exchange=DATA_EXCHANGE,
                        routing_key=ROUTING_KEY,
                        body=json.dumps(message),
                        properties=pika.BasicProperties(delivery_mode=2) 
                    )
                    print(f" [SIM] Sent {message}")
                
                print(f"Waiting 10 minutes (10 seconds)...")
                time.sleep(10) 
                
        except pika.exceptions.AMQPConnectionError as e:
            print(f"Error at connecting to RabbitMQ: {e}. Retry in 10 seconds...")
            time.sleep(10)
        except KeyboardInterrupt:
            print("Simulator stopped.")
            if 'connection' in locals() and connection.is_open:
                connection.close()
            break
        except Exception as e:
            print(f"Unknown error in simulator: {e}. Restarting...")
            time.sleep(5)

if __name__ == "__main__":
    start_simulation()