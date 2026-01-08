import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


PORT = 8501
URL = f"http://localhost:{PORT}"


def is_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def open_browser_once(lock_name: str = ".browser_opened.lock") -> None:
    """
    Aynı klasörde lock dosyası varsa tarayıcıyı tekrar açmaz.
    """
    lock_path = Path(__file__).resolve().parent / lock_name
    if lock_path.exists():
        return

    # lock'ı oluştur
    try:
        lock_path.write_text("opened", encoding="utf-8")
    except Exception:
        # yazamazsa yine de sekme spam'lemeyelim
        return

    # tarayıcıyı aç
    webbrowser.open_new_tab(URL)


def main():
    # Streamlit'i başlat (auto-open kapalı!)
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "cv.py",
        "--server.headless=true",
        f"--server.port={PORT}",
        "--server.fileWatcherType=none",   # dosya watcher kaynaklı restartları azaltır
        "--browser.gatherUsageStats=false"
    ]

    process = subprocess.Popen(cmd)

    # Server ayağa kalkana kadar bekle (maks 20 sn)
    for _ in range(40):
        if is_port_open("127.0.0.1", PORT):
            break
        time.sleep(0.5)

    # Sadece 1 kere aç
    open_browser_once()

    # Streamlit kapanana kadar bekle
    process.wait()


if __name__ == "__main__":
    main()
