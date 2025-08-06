import paho.mqtt.client as mqtt
import time

# Tham số cấu hình broker
MQTT_BROKER = "test.mosquitto.org"  # Thay bằng broker riêng nếu có
MQTT_PORT = 1883
MQTT_TOPIC = "farmbot/state"
MQTT_USERNAME = "your_username"  # Cấu hình username cho broker
MQTT_PASSWORD = "your_password"  # Cấu hình password cho broker

# Callback khi kết nối
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Kết nối MQTT thành công")
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"❌ Lỗi kết nối MQTT: {rc}")

# Callback khi nhận tin nhắn
def on_message(client, userdata, msg):
    print(f"📩 Nhận từ {msg.topic}: {msg.payload.decode()}")

# Khởi tạo và kết nối MQTT client
def create_mqtt_client():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    # Thêm xác thực nếu có
    if MQTT_USERNAME and MQTT_PASSWORD:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    # Cơ chế thử lại kết nối
    for attempt in range(3):
        try:
            client.connect(MQTT_BROKER, MQTT_PORT, 60)
            client.loop_start()
            return client
        except Exception as e:
            print(f"❌ Lỗi kết nối (thử {attempt+1}/3): {e}")
            time.sleep(5)
    print("⛔ Không thể kết nối sau 3 lần thử")
    exit(1)

# Khởi động client
if __name__ == "__main__":
    client = create_mqtt_client()
    try:
        while True:
            time.sleep(1)  # Giữ chương trình chạy
    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()
        print("🛑 Đã ngắt kết nối MQTT")