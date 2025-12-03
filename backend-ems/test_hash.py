import hashlib

num_replicas = 3

print("Testing consistent hashing for device_ids 1-10:")
print("=" * 50)

for device_id in range(1, 11):
    hash_digest = hashlib.sha1(str(device_id).encode('utf-8')).hexdigest()
    hash_value = int(hash_digest, 16)
    replica_index = (hash_value % num_replicas) + 1
    print(f"Device {device_id:2d} -> ingestion_queue_{replica_index}")

print("\nDistribution count:")
print("=" * 50)
distribution = {1: 0, 2: 0, 3: 0}
for device_id in range(1, 11):
    hash_value = int(hashlib.sha1(str(device_id).encode('utf-8')).hexdigest(), 16)
    replica_index = (hash_value % num_replicas) + 1
    distribution[replica_index] += 1

for replica, count in distribution.items():
    print(f"ingestion_queue_{replica}: {count} devices")
