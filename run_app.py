import os
import socket
import subprocess
import sys
import time
import webbrowser
import tempfile
from pathlib import Path

PORT = 8501
HOST = "127.0.0.1"
URL = f"http://{HOST}:{PORT}"


def is_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def open_browser_once() -> None:
    """
    Aynı bilgisayarda aynı port için, aynı çalıştırmada yalnızca 1 kere sekme açar.
    Lock dosyasını TEMP'e yazar (proje klasörünü kirletmez).
    """
    lock_dir = Path(tempfile.gettempdir()) / "cv_analyzer_locks"
    lock_dir.mkdir(parents=True, exist_ok=True)

    lock_path = lock_dir / f"streamlit_{PORT}_{os.getpid()}.lock"
    if lock_path.exists():
        return

    try:
        lock_path.write_text("opened", encoding="utf-8")
    except Exception:
        return

    webbrowser.open_new_tab(URL)


def main():
    project_dir = Path(__file__).resolve().parent
    app_file = project_dir / "cv.py"   # default: cv.py
    if not app_file.exists():
        raise FileNotFoundError(f"cv.py bulunamadı: {app_file}")

    cmd = [
        sys.executable, "-m", "streamlit", "run", str(app_file),
        f"--server.port={PORT}",
        "--server.headless=true",                 # tarayıcıyı streamlit'in kendisi açmasın
        "--server.fileWatcherType=none",          # gereksiz restartları azaltır
        "--browser.gatherUsageStats=false",
        f"--server.address={HOST}",
    ]

    # Streamlit loglarını görmek istersen: stdout/stderr'i None bırak.
    process = subprocess.Popen(cmd, cwd=str(project_dir))

    # Server ayağa kalkana kadar bekle (maks 20 sn)
    for _ in range(40):
        if is_port_open(HOST, PORT):
            break
        time.sleep(0.5)

    # 1 kere sekme aç
    open_browser_once()

    process.wait()


if __name__ == "__main__":
    main()
