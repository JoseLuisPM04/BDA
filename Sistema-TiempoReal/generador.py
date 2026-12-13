"""Generador de eventos falsos de un restaurante -> Kafka.

Instalar:  pip install confluent-kafka faker
Ejecutar:  python generador.py      (Ctrl+C para parar)
"""
import json
import random
import time
import uuid
from datetime import datetime

from confluent_kafka import Producer
from faker import Faker

SERVIDOR = "localhost:9092"
INTERVALO = 1.5  # segundos entre eventos

CARTA = {"pizza": 9.75, "hamburguesa": 8.50, "ensalada": 6.90,
         "pasta": 8.00, "paella": 12.50, "tarta de queso": 4.50}
SIGUIENTE_ESTADO = {"creado": "en_preparacion",
                    "en_preparacion": "listo",
                    "listo": "entregado"}

fake = Faker("es_ES")
producer = Producer({"bootstrap.servers": SERVIDOR})
pedidos = {}  # pedidos abiertos: id_pedido -> {estado, importe}


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def confirmar(error, mensaje):
    if error:
        print(f"ERROR al enviar: {error}")


def enviar(topic, id_pedido, datos):
    evento = {"id_evento": str(uuid.uuid4()), "id_pedido": id_pedido,
              **datos, "fecha": ahora()}
    valor = json.dumps(evento, ensure_ascii=False)
    producer.produce(topic, key=id_pedido, value=valor.encode("utf-8"),
                     callback=confirmar)
    producer.poll(0)
    print(f"[{topic}] {valor}")


def crear_pedido():
    id_pedido = "p-" + uuid.uuid4().hex[:8]
    canal = random.choice(["online", "sala"])
    plato = random.choice(list(CARTA))
    cantidad = random.randint(1, 4)
    importe = round(CARTA[plato] * cantidad, 2)
    pedidos[id_pedido] = {"estado": "creado", "importe": importe}
    enviar("pedidos-creados", id_pedido, {
        "cliente": fake.name(),
        "canal": canal,
        "mesa": random.randint(1, 20) if canal == "sala" else None,
        "plato": plato,
        "cantidad": cantidad,
        "importe": importe,
    })


def avanzar_pedido():
    id_pedido = random.choice(list(pedidos))
    pedido = pedidos[id_pedido]
    if pedido["estado"] == "entregado":
        enviar("pagos", id_pedido, {
            "metodo": random.choice(["tarjeta", "efectivo", "bizum"]),
            "importe": pedido["importe"],
        })
        del pedidos[id_pedido]  # pedido cerrado
    else:
        pedido["estado"] = SIGUIENTE_ESTADO[pedido["estado"]]
        enviar("pedidos-estado", id_pedido, {"estado": pedido["estado"]})


try:
    while True:
        if not pedidos or (len(pedidos) < 10 and random.random() < 0.3):
            crear_pedido()
        else:
            avanzar_pedido()
        time.sleep(INTERVALO)
except KeyboardInterrupt:
    print("\nParando...")
finally:
    producer.flush(10)
