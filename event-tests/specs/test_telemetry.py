"""EV-01: publicar y consumir telemetría real, con correlación por ejecución."""
import json
from pathlib import Path
from datetime import datetime, timezone
from time import monotonic
from uuid import uuid4

import pytest
from confluent_kafka import Consumer, Producer, TopicPartition, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic
from jsonschema import Draft202012Validator

from config import settings

pytestmark = pytest.mark.event


def test_ev01_telemetry_round_trip(record_property, pytestconfig):
    """Recibir ESTE evento, con el mismo contenido, clave, partición y offset."""
    topic = settings.KAFKA_TOPIC
    bootstrap = settings.KAFKA_BOOTSTRAP_SERVERS
    admin = AdminClient({'bootstrap.servers': bootstrap})
    future = admin.create_topics([NewTopic(topic, num_partitions=1, replication_factor=1)])[topic]
    try:
        future.result(timeout=15)
    except KafkaException as error:
        if error.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
            raise

    payload = json.loads((settings.ROOT / 'event-tests/config/telemetry.json').read_text())
    payload['eventId'] = uuid4().hex
    payload['timestamp'] = datetime.now(timezone.utc).isoformat()
    schema = json.loads((settings.ROOT / 'event-tests/schemas/telemetry.json').read_text())
    validator = Draft202012Validator(schema)
    validator.validate(payload)

    consumer = Consumer({
        'bootstrap.servers': bootstrap, 'group.id': f'qa-{uuid4().hex}',
        'enable.auto.commit': False, 'socket.timeout.ms': 10000,
    })
    producer = Producer({
        'bootstrap.servers': bootstrap, 'acks': 'all', 'retries': 0,
        'delivery.timeout.ms': 15000,
    })
    delivered = []
    try:
        # Capturar el final del tópico antes de producir: no leer evidencia antigua.
        _, start_offset = consumer.get_watermark_offsets(TopicPartition(topic, 0), timeout=10)
        consumer.assign([TopicPartition(topic, 0, start_offset)])

        def on_delivery(error, message):
            delivered.append((error, message))

        producer.produce(
            topic, partition=0, key=payload['vehicleId'].encode(),
            value=json.dumps(payload).encode('utf-8'), on_delivery=on_delivery,
        )
        assert producer.flush(timeout=15) == 0, 'Delivery was not confirmed within 15 seconds'
        assert delivered and delivered[0][0] is None, str(delivered)
        sent = delivered[0][1]
        received = None
        received_payload = None
        deadline = monotonic() + settings.KAFKA_WAIT_SECONDS
        while monotonic() < deadline:
            message = consumer.poll(timeout=1.0)
            if message is None:
                continue
            if message.error():
                raise KafkaException(message.error())
            body = json.loads(message.value().decode('utf-8'))
            if body.get('eventId') == payload['eventId']:
                received, received_payload = message, body
                break
        assert received is not None, f'Event {payload["eventId"]} did not arrive'
        validator.validate(received_payload)
        assert received_payload == payload
        assert received.key().decode() == payload['vehicleId']
        assert received.offset() == sent.offset() and received.offset() >= start_offset
        assert received.partition() == sent.partition() == 0
        assert datetime.fromisoformat(received_payload['timestamp']).tzinfo is not None
        record_property('event_id', payload['eventId'])
        record_property('kafka_topic', topic)
        record_property('kafka_offset', sent.offset())
        report_path = getattr(pytestconfig.option, 'xmlpath', None)
        if report_path:
            try:
                report_path = str(Path(report_path).resolve().relative_to(settings.ROOT))
            except ValueError:
                report_path = Path(report_path).name
        evidence = {'junit_report': report_path,
                    'payload_sent': payload, 'payload_received': received_payload,
                    'topic': topic, 'partition': sent.partition(), 'offset': sent.offset()}
        folder = settings.ROOT / 'reports'
        folder.mkdir(exist_ok=True)
        (folder / 'event-evidence.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
        print(f'Kafka {topic}: eventId={payload["eventId"]}, partition=0, offset={sent.offset()}')
    finally:
        producer.flush(timeout=5)
        consumer.close()
