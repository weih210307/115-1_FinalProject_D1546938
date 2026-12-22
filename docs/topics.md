# 衣櫃防潮警報系統 — MQTT Topic 規劃表

| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
| --- | --- | --- | --- | --- | --- |
| D1546938/aita/esp32/dht22 | ESP32 → Broker | `{"temperature":26,"humidity":72,"status":"Warning","warning":true,"buzzer":true}` | 0 | 否 | 每10秒上報溫濕度及警報狀態 |
