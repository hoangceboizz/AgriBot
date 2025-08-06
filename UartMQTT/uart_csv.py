import csv
import os
from datetime import datetime
import fcntl  # Dành cho hệ điều hành POSIX

# File csv nhận được dữ liệu và lưu vào uart_log.csv
CSV_FILE = "uart_log.csv"
CSV_HEADERS = ["timestamp", "x", "y", "state"]
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def create_csv_if_not_exists():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)

def rotate_csv_file():
    if os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > MAX_FILE_SIZE:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"uart_log_{timestamp}.csv"
        os.rename(CSV_FILE, new_filename)
        create_csv_if_not_exists()

def log_to_csv(x, y, state):
    rotate_csv_file()
    with open(CSV_FILE, mode='a', newline='') as f:
        # Khóa file để tránh xung đột
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            writer = csv.writer(f)
            writer.writerow([datetime.now().isoformat(), x, y, state])
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)

# Tạo file CSV nếu chưa tồn tại
create_csv_if_not_exists()