
import threading
import time
import socket
import webview

from app import launch_interface


HOST = "127.0.0.1"
PORT = 7870
URL = f"http://{HOST}:{PORT}"


def wait_for_server():
    """Gradio sunucusu hazır olana kadar bekler."""
    for _ in range(60):
        try:
            with socket.create_connection((HOST, PORT), timeout=1):
                return True
        except OSError:
            time.sleep(1)

    return False


def launch_gradio():
    """Gradio arayüzünü yerel sunucuda başlatır."""
    launch_interface(
        server_name=HOST,
        server_port=PORT,
        inbrowser=False,
    )


if __name__ == "__main__":
    server_thread = threading.Thread(
        target=launch_gradio,
        daemon=True,
    )
    server_thread.start()

    if wait_for_server():
        webview.create_window(
            title="Görüntü Analiz Sistemi",
            url=URL,
            width=1440,
            height=900,
            min_size=(1000, 650),
        )
        webview.start()
    else:
        print(
            "Uygulama sunucusu başlatılamadı. "
            "Portu ve terminaldeki hata mesajlarını kontrol edin."
        )
