import json
import time
import random
from confluent_kafka import Producer

conf = {
    'bootstrap.servers': 'localhost:29092,localhost:39092,localhost:49092',
    'acks': 'all',
    'enable.idempotence': True
}
producer = Producer(conf)
repartidores = ['MOTO-01', 'MOTO-02', 'MOTO-03', 'MOTO-04']
contador = 0
def reporte_entrega(err, msg):
    if err:
        print(f"[ERROR] Fallo en entrega: {err}")
    else:
        print(f"[OK] {msg.key().decode()} -> Partición: {msg.partition()} | Offset: {msg.offset()}")

print("Iniciando envío de ubicaciones GPS (Ctrl+C para detener)...")
try:
    while True:
        contador += 1
        moto = random.choice(repartidores)
        evento = {
        'seq': contador,
        'repartidor_id': moto,
        'lat': round(40.4168 + random.uniform(-0.02, 0.02), 5),
        'lon': round(-3.7038 + random.uniform(-0.02, 0.02), 5),
        'timestamp': time.time()
        }
        producer.produce(
        topic='ubicaciones-repartidores',
        key=moto.encode('utf-8'),
        value=json.dumps(evento).encode('utf-8'),
        callback=reporte_entrega
        )
        producer.poll(0)
        time.sleep(1)
except KeyboardInterrupt:
    producer.flush()