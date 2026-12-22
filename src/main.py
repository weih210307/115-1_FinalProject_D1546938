import json
import ssl
from datetime import datetime
from getpass import getpass

import paho.mqtt.client as mqtt

# ===== MQTT 設定 =====
BROKER = "mqtt.clearsky.idv.tw"
PORT = 8883

MQTT_USER = input("請輸入 MQTT 帳號：")
MQTT_PASSWORD = getpass("請輸入 MQTT 密碼：")

TOPIC = "D1546938/aita/esp32/dht22"

# ===== 濕度門檻 =====
HUMIDITY_LIMIT = 65


# ===== MQTT 連線 =====
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("MQTT 連線成功")
        client.subscribe(TOPIC)
        print("訂閱 Topic：", TOPIC)
    else:
        print("MQTT 連線失敗：", reason_code)


# ===== 接收 MQTT 資料 =====
def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())

        temperature = data["temperature"]
        humidity = data["humidity"]

        status = data.get("status", "Unknown")
        buzzer = data.get("buzzer", False)

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print("=" * 40)
        print("接收時間：", now)
        print(f"目前溫度：{temperature} °C")
        print(f"目前濕度：{humidity} %")
        print("系統狀態：", status)

        if humidity > HUMIDITY_LIMIT:
            print("警告：濕度過高，請注意衣櫃防潮！")
        else:
            print("目前濕度正常")

        if buzzer:
            print("蜂鳴器狀態：啟動")
        else:
            print("蜂鳴器狀態：關閉")

        print("=" * 40)

    except (ValueError, KeyError, TypeError) as e:
        print("資料解析失敗：", e)


# ===== 建立 MQTT Client =====
client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="D1546938_PC"
)

client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

# ===== SSL/TLS 加密連線 =====
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect
client.on_message = on_message

# ===== 開始連線 =====
print("正在連接 MQTT Broker...")

try:
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("\n結束溫濕度監控")

except Exception as e:
    print("連線發生錯誤：", e)

finally:
    client.disconnect()