import json 
from confluent_kafka import Consumer 
# Configuración del Consumidor 
conf = { 
    'bootstrap.servers': 'localhost:29092,'
    'localhost:39092,localhost:49092', 
    'group.id': 'servicio-mapa-clientes', 
    'auto.offset.reset': 'earliest', 
    'enable.auto.commit': False } 
consumer = Consumer(conf) 
consumer.subscribe(['ubicaciones-repartidores']) 
print("Consumidor activo esperando ubicaciones...") 
try:
    while True: 
        msg = consumer.poll(1.0) 
        if msg is None: 
            continue 
        if msg.error(): 
            print(f"[ERROR] Lectura: {msg.error()}") 
            continue 
        datos = json.loads(msg.value().decode('utf-8')) 
        print(f"[Partición {msg.partition()} | Offset {msg.offset()}] Seq #{datos['seq']} - {datos['repartidor_id']} en ({datos['lat']}, {datos['lon']})") 
        consumer.commit(asynchronous=False) 
except KeyboardInterrupt: 
    pass 
finally: 
    consumer.close()