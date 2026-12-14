# EV-01, reto opcional Kafka

Test real en test_telemetry.py. Publica un JSON de telemetría ficticia con eventId único y timestamp UTC en gps-raw-events. Valida esquema, igualdad completa, clave, partición y offset del evento recibido. El consumidor parte del final del tópico ANTES de producir.

Cliente: confluent-kafka 2.12.0. Broker verificado: Apache Kafka 4.1.2 local con Java. Ejecutar scripts/start-kafka.ps1 y después scripts/run-tests.ps1 -Suite event. El resultado y el payload quedan en reports/event.xml y reports/event-evidence.json.

El escenario se documenta aparte de los diez casos obligatorios de TEST_CASES.md. No reemplaza ninguna prueba móvil ni API.
