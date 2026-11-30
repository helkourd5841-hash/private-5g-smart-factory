# Contrat de messages (proposition)

## Topics MQTT
- `factory/iot/<device_id>/data` : capteurs IoT (slice 1, fiabilité, QoS 1)
- `factory/agv/<agv_id>/telemetry` : état de l'AGV (slice 2, faible latence, QoS 0)
- `factory/agv/<agv_id>/command` : commandes vers l'AGV (slice 2)

## JSON capteur IoT
{"device_id": "sensor-01", "seq": 1, "ts": 1732960000.123, "temperature": 65.2, "vibration": 0.8}

## JSON AGV
{"agv_id": "agv-01", "seq": 1, "ts": 1732960000.123, "x": 1.2, "y": 3.4, "speed": 0.5, "battery": 80}

## Règles
- `seq` commence à 1 et augmente de 1 à chaque message, par appareil (sert à détecter les pertes).
- `ts` = heure d'envoi en secondes (sert à calculer la latence).
- Slice 1 : priorité fiabilité. Slice 2 : priorité faible latence.
