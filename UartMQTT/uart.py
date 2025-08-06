import serial
import time
from datetime import datetime

class UART:
    def __init__(self, port, baudrate, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS, timeout=1):
        self.port = port
        self.baudrate = baudrate
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize
        self.timeout = timeout
        self.serial_connection = None

    def connect(self, retries=3, delay=5):
        """Kết nối tới cổng UART với cơ chế thử lại."""
        for attempt in range(retries):
            try:
                self.serial_connection = serial.Serial(
                    port=self.port,
                    baudrate=self.baudrate,
                    parity=self.parity,
                    stopbits=self.stopbits,
                    bytesize=self.bytesize,
                    timeout=self.timeout
                )
                print(f"Đã kết nối tới {self.port} với tốc độ {self.baudrate} baud.")
                return True
            except serial.SerialException as e:
                print(f"Lỗi kết nối (thử {attempt+1}/{retries}): {e}")
                time.sleep(delay)
        print(f"Không thể kết nối sau {retries} lần thử.")
        return False

    def receive_data(self, max_bytes=1024):
        """Nhận dữ liệu từ UART mà không bị chặn vô thời hạn."""
        if not self.serial_connection or not self.serial_connection.is_open:
            print("Lỗi: Kết nối UART chưa được thiết lập hoặc đã đóng.")
            return ""
        try:
            data = b""
            while True:
                byte = self.serial_connection.read(1)
                if byte == b"\n" or len(data) >= max_bytes:
                    break
                data += byte
            try:
                return data.decode('utf-8').strip()
            except UnicodeDecodeError:
                print(f"Lỗi giải mã Unicode. Dữ liệu thô: {data}")
                # Ghi log dữ liệu thô vào file
                with open("uart_error.log", "a") as f:
                    f.write(f"{datetime.now()}: {data}\n")
                return ""
        except serial.SerialException as e:
            print(f"Lỗi: Không thể nhận dữ liệu: {e}")
            return ""

    def disconnect(self):
        """Ngắt kết nối UART."""
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print(f"Đã ngắt kết nối khỏi {self.port}.")