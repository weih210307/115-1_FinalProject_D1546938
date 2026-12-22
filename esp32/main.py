import network
import time
import json
import dht

from machine import Pin, PWM
from umqtt.simple import MQTTClient

# ===== MQTT 設定 =====
broker_addr = "mqtt.clearsky.idv.tw"
broker_port = 8883

mqtt_user = "your mqtt username"
mqtt_pw = "your mqtt password"

STUDENT_ID = "D1546938"
client_id = STUDENT_ID.encode()

# ===== Wi-Fi 設定 =====
wifi_ssid = "Your_WiFi_Name"
wifi_pw = "Your_WiFi_Password"

# ===== DHT11 設定 =====
sensor = dht.DHT11(Pin(4))

# ===== 無源蜂鳴器設定 =====
buzzer = PWM(Pin(25))
buzzer.freq(100)
buzzer.duty(0)

# ===== 濕度門檻設定 =====
HUMIDITY_LIMIT = 65

# ===== MQTT Topic =====
TOPIC = (STUDENT_ID + "/aita/esp32/dht22").encode()

INTERVAL = 10

print("目前發布的 Topic：", TOPIC)


# ===== 讀取溫溼度 =====
def read_sensor():
    """讀取DHT11的溫度與濕度。"""
    sensor.measure()

    temperature = sensor.temperature()
    humidity = sensor.humidity()

    return temperature, humidity


# ===== 判斷濕度 =====
def check_humidity(humidity):
    """判斷濕度是否達到警報門檻。"""
    return humidity >= HUMIDITY_LIMIT


# ===== 蜂鳴器控制 =====
def control_alarm(warning):
    """根據濕度控制蜂鳴器。"""

    if warning:
        buzzer.duty(512)
        return "Warning"

    else:
        buzzer.duty(0)
        return "Normal"


# ===== Wi-Fi 連線 =====
station = network.WLAN(network.STA_IF)
station.active(False)
time.sleep(1)
station.active(True)
time.sleep(1)

station.connect(wifi_ssid, wifi_pw)

print("Connecting Wi-Fi...")

for i in range(20):
    if station.isconnected():
        break
    time.sleep(1)

if not station.isconnected():
    print("Wi-Fi connection failed")

else:
    print("Wi-Fi connected")
    print(station.ifconfig())


# ===== MQTT 連線 =====
mqtt_client = None

if station.isconnected():

    try:
        mqtt_client = MQTTClient(
            client_id,
            broker_addr,
            port=broker_port,
            keepalive=60,
            user=mqtt_user,
            password=mqtt_pw,
            ssl=True
        )

        mqtt_client.connect()
        print("MQTT connected successfully")

    except Exception as e:
        print("MQTT Error:", repr(e))
        mqtt_client = None


# ===== 主程式 =====
try:
    while True:

        try:
            # ===== 讀取 DHT11 =====
            temperature, humidity = read_sensor()

            # ===== 判斷濕度 =====
            warning = check_humidity(humidity)

            # ===== 控制蜂鳴器 =====
            status = control_alarm(warning)

            # ===== 顯示資料 =====
            print("Temperature:", temperature, "C")
            print("Humidity:", humidity, "%")
            print("Status:", status)

            if warning:
                print("Buzzer: ON")
            else:
                print("Buzzer: OFF")

            # ===== JSON 資料 =====
            data = {
                "temperature": temperature,
                "humidity": humidity,
                "status": status,
                "warning": warning,
                "buzzer": warning
            }

            payload = json.dumps(data)

            # ===== 發布 MQTT =====
            if mqtt_client is not None:
                try:
                    mqtt_client.publish(
                        TOPIC, payload.encode()
                    )

                    print("Published:", payload)

                except Exception as e:
                    print("MQTT publish failed:", repr(e))
                    mqtt_client = None

            else:
                print("Offline mode")

        except Exception as e:
            print("Sensor error:", repr(e))
            buzzer.duty(0)

        print("--------------------")

        time.sleep(INTERVAL)

finally:
    buzzer.duty(0)
    buzzer.deinit()

    if mqtt_client is not None:
        try:
            mqtt_client.disconnect()
        except:
            pass