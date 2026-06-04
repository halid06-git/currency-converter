"""
launcher.py — точка входа для сборки PyInstaller.
Запускает FastAPI-сервер через asyncio в отдельном потоке,
затем открывает GUI. При закрытии GUI процесс завершается.
"""

import sys
import os

# В frozen .exe с console=False sys.stdout/stderr == None —
# это ломает uvicorn logging и любой print(). Подменяем на /dev/null.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")
import time
import asyncio
import threading
import traceback
import requests as req

# ── Необходимо для корректной работы внутри frozen .exe ───────────────────
import multiprocessing
multiprocessing.freeze_support()

import uvicorn
from main import app as fastapi_app

from PyQt5.QtWidgets import QApplication, QSplashScreen, QLabel, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QColor, QFont

from gui_app import CurrencyConverter

HOST = "127.0.0.1"
PORT = 8000
HEALTH_URL = f"http://{HOST}:{PORT}/docs"


# ══════════════════════════════════════════════════════════════════════════════
# Фоновый поток: собственный event loop + uvicorn
# ══════════════════════════════════════════════════════════════════════════════
_server_error: str = ""   # сюда пишем ошибку если что-то пошло не так

class ServerThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)

    def run(self):
        global _server_error
        try:
            # Создаём новый event loop специально для этого потока
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            # log_config=None и use_colors=False — обязательно для frozen .exe
            # где sys.stdout = None и isatty() недоступен
            config = uvicorn.Config(
                app=fastapi_app,
                host=HOST,
                port=PORT,
                log_level="error",
                log_config=None,
                use_colors=False,
                loop="asyncio",
            )
            server = uvicorn.Server(config)
            loop.run_until_complete(server.serve())
        except Exception:
            _server_error = traceback.format_exc()


# ══════════════════════════════════════════════════════════════════════════════
# Splash-экран
# ══════════════════════════════════════════════════════════════════════════════
def make_splash() -> QSplashScreen:
    px = QPixmap(420, 160)
    px.fill(QColor("#07111F"))

    splash = QSplashScreen(px, Qt.WindowStaysOnTopHint)
    splash.setWindowFlags(
        Qt.SplashScreen | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    )

    lbl = QLabel(splash)
    lbl.setGeometry(0, 0, 420, 160)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setText(
        "<span style='color:#3DA9FC;font-size:18px;font-weight:bold;'>"
        "💱 Конвертер валют</span><br><br>"
        "<span style='color:#D6E4F0;font-size:13px;'>Запуск сервера…</span>"
    )
    lbl.setTextFormat(Qt.RichText)
    lbl.setStyleSheet("background: transparent;")
    splash.setFont(QFont("Segoe UI", 11))
    return splash


# ══════════════════════════════════════════════════════════════════════════════
# main
# ══════════════════════════════════════════════════════════════════════════════
def main():
    qt_app = QApplication(sys.argv)

    splash = make_splash()
    splash.show()
    qt_app.processEvents()

    # Запускаем сервер
    server = ServerThread()
    server.start()

    # Ждём готовности (до 15 секунд)
    ok = False
    deadline = time.time() + 15
    while time.time() < deadline:
        # Если поток уже упал — выходим из ожидания сразу
        if not server.is_alive() and _server_error:
            break
        try:
            r = req.get(HEALTH_URL, timeout=1)
            if r.status_code < 500:
                ok = True
                break
        except Exception:
            pass
        qt_app.processEvents()
        time.sleep(0.15)

    splash.close()

    if not ok:
        # Показываем реальную причину ошибки
        detail = _server_error if _server_error else (
            f"Сервер не ответил на {HOST}:{PORT} в течение 15 секунд.\n"
            "Возможно, порт занят другим процессом."
        )
        QMessageBox.critical(
            None,
            "Ошибка запуска сервера",
            detail
        )
        sys.exit(1)

    window = CurrencyConverter()
    window.show()
    sys.exit(qt_app.exec_())


if __name__ == "__main__":
    main()
