import network
import time
import json
import dht

from machine import Pin, PWM
from umqtt.simple import MQTTClient


broker_addr = "mqtt.clearsky.idv.tw"
broker_port = 8883

mqtt_user = "your mqtt username"
mqtt_pw = "your mqtt password"

STUDENT_ID = "D1546938"
client_id = STUDENT_ID.encode()


wifi_ssid = "Your_WiFi_Name"
wifi_pw = "Your_WiFi_Password"


sensor = dht.DHT11(Pin(4))


buzzer = PWM(Pin(25))
buzzer.freq(100)
buzzer.duty(0)


HUMIDITY_LIMIT = 65


TOPIC = (STUDENT_ID + "/aita/esp32/dht22").encode()

INTERVAL = 10

print("目前發布的 Topic：", TOPIC)



def read_sensor():
    sensor.measure()

    temperature = sensor.temperature()
    humidity = sensor.humidity()

    return temperature, humidity


def check_humidity(humidity):
    return humidity >= HUMIDITY_LIMIT

def control_alarm(warning):
    """根據濕度控制蜂鳴器。"""

    if warning:
        buzzer.duty(512)
        return "Warning"

    else:
        buzzer.duty(0)
        return "Normal"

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
try:
    while True:

        try:
            
            temperature, humidity = read_sensor()

            
            warning = check_humidity(humidity)

            
            status = control_alarm(warning)

          
            print("Temperature:", temperature, "C")
            print("Humidity:", humidity, "%")
            print("Status:", status)

            if warning:
                print("Buzzer: ON")
            else:
                print("Buzzer: OFF")

         
            data = {
                "temperature": temperature,
                "humidity": humidity,
                "status": status,
                "warning": warning,
                "buzzer": warning
            }

            payload = json.dumps(data)

          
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