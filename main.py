"""Điểm khởi chạy ứng dụng."""
import sys
from ui import run_app

if __name__ == "__main__":
    if "--version" in sys.argv:
        print("Restaurant Management System 1.0 - Python Tkinter")
        raise SystemExit(0)
    run_app()
