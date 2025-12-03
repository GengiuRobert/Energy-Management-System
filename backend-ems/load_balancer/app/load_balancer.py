import pika
import os
import json
import hashlib
from typing import Dict
from common.rabbitmq_client import get_rabbitmq_connection, DATA_EXCHANGE

NUM_REPLICAS = int(os.getenv("NUM_REPLICAS", 3))

SOURCE_QUEUE = 'load_balancer_queue'
INGESTION_QUEUE_PREFIX = 'ingestion_queue_'


def get_target_queue(device_id: int, num_replicas: int) -> str:
    hash_digest = hashlib.sha1(str(device_id).encode('utf-8')).hexdigest()
    hash_value = int(hash_digest, 16)
    
    replica_index = (hash_value % num_replicas) + 1
    
    return f"{INGESTION_QUEUE_PREFIX}{replica_index}"


class LoadBalancerMetrics:
    
    def __init__(self, num_replicas: int):
        self.message_count: Dict[int, int] = {i: 0 for i in range(1, num_replicas + 1)}
        self.error_count: int = 0
        self.total_messages: int = 0
    
    def record_message(self, replica_index: int):
        self.message_count[replica_index] += 1
        self.total_messages += 1
        
        if self.total_messages % 10 == 0:
            self.print_stats()
    
    def record_error(self):
        self.error_count += 1
    
    def print_stats(self):
        print(f"\nLoad Balancer Stats (Total: {self.total_messages}):")
        for replica_id, count in self.message_count.items():
            percentage = (count / self.total_messages * 100) if self.total_messages > 0 else 0
            print(f"  -> ingestion_queue_{replica_id}: {count} ({percentage:.1f}%)")
        if self.error_count > 0:
            print(f"  Errors: {self.error_count}")


def start_load_balancer():
    print("=" * 60)
    print("Load Balancer Service - Consistent Hashing")
    print(f"   Monitoring replicas: {NUM_REPLICAS}")
    print(f"   Source: {SOURCE_QUEUE}")
    print(f"   Destinations: {INGESTION_QUEUE_PREFIX}1..{NUM_REPLICAS}")
    print("=" * 60)
    
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    
    channel.exchange_declare(
        exchange=DATA_EXCHANGE,
        exchange_type='topic',
        durable=True
    )
    
    channel.queue_declare(queue=SOURCE_QUEUE, durable=True)
    channel.queue_bind(
        exchange=DATA_EXCHANGE,
        queue=SOURCE_QUEUE,
        routing_key='data.measurement'
    )
    print(f"Source queue configured: {SOURCE_QUEUE}")
    
    for i in range(1, NUM_REPLICAS + 1):
        queue_name = f"{INGESTION_QUEUE_PREFIX}{i}"
        channel.queue_declare(queue=queue_name, durable=True)
        print(f"Destination queue configured: {queue_name}")
    
    metrics = LoadBalancerMetrics(NUM_REPLICAS)
    
    def callback(ch, method, properties, body):
        try:
            message = json.loads(body)
            device_id = message.get('device_id')
            
            if device_id is None:
                print(f"Message without device_id: {message}")
                metrics.record_error()
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                return
            
            target_queue = get_target_queue(device_id, NUM_REPLICAS)
            replica_index = int(target_queue.split('_')[-1])
            
            channel.basic_publish(
                exchange='',  
                routing_key=target_queue,
                body=body,
                properties=pika.BasicProperties(
                    delivery_mode=2,  
                    content_type='application/json'
                )
            )
            
            timestamp = message.get('timestamp', 'N/A')
            print(f"Device {device_id} -> {target_queue} (ts: {timestamp})")
            metrics.record_message(replica_index)
            
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"   Body: {body[:100]}")
            metrics.record_error()
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            
        except KeyError as e:
            print(f"Missing field in message: {e}")
            metrics.record_error()
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            
        except Exception as e:
            print(f"Unexpected error: {e}")
            metrics.record_error()
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    
    channel.basic_qos(prefetch_count=10)
    channel.basic_consume(
        queue=SOURCE_QUEUE,
        on_message_callback=callback
    )
    
    print("\nLoad Balancer started and ready for processing...")
    
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\n\nStopping load balancer...")
        channel.stop_consuming()
        connection.close()
        metrics.print_stats()
        print("Load Balancer stopped")


if __name__ == "__main__":
    start_load_balancer()
