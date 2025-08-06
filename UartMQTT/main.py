import time
import json
from uart import UART
from mqtt_config import create_mqtt_client, MQTT_TOPIC
from uart_csv import log_to_csv
import logging
import asyncio

# Cấu hình logging
logging.basicConfig(filename='main.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Khởi tạo UART và MQTT
uart = UART('/dev/serial0', 9600)
if not uart.connect():
    logging.error("⛔ Không thể kết nối UART")
    exit(1)

client = create_mqtt_client()

print("🚀 Sẵn sàng nhận UART + gửi MQTT + log CSV...\n")

async def process_data():
    """Xử lý dữ liệu từ UART một cách không chặn."""
    while True:
        raw = uart.receive_data()
        if raw:
            logging.info(f"📨 UART: {raw}")
            print(f"📨 UART: {raw}")
            try:
                # Chuẩn hóa định dạng dữ liệu: "x,y"
                x, y = map(int, raw.strip().split(','))
                state = "Đang chạy"
                payload = {"x": x, "y": y, "state": state}
                
                # Publish lên MQTT
                client.publish(MQTT_TOPIC, json.dumps(payload))
                logging.info(f"📡 Đã gửi MQTT: {payload}")
                print(f"📡 Đã gửi MQTT: {payload}")
                
                # Ghi vào CSV
                log_to_csv(x, y, state)
                logging.info("📝 Đã ghi CSV")
                print("📝 Đã ghi CSV")
                
            except ValueError as e:
                logging.error(f"⚠️ Lỗi phân tích dữ liệu: {raw} ({e})")
                print(f"⚠️ Lỗi phân tích dữ liệu: {raw} ({e})")
                # Thử lại sau 1 giây nếu cần
                await asyncio.sleep(1)
            except Exception as e:
                logging.error(f"⚠️ Lỗi không xác định: {e}")
                print(f"⚠️ Lỗi không xác định: {e}")
        
        # Tối ưu thời gian chờ dựa trên tốc độ dữ liệu thực tế
        await asyncio.sleep(0.05)  # 50ms, có thể điều chỉnh

async def main():
    """Chạy vòng lặp chính không chặn."""
    try:
        await process_data()
    except KeyboardInterrupt:
        print("🛑 Đã dừng.")
        client.loop_stop()
        client.disconnect()
        uart.disconnect()
        logging.info("🛑 Chương trình đã dừng.")

# Chạy chương trình
if __name__ == "__main__":
    asyncio.run(main())