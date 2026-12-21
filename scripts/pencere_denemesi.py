"""PySide6'nın bu cihazda pencere açabildiğini doğrular.

Kullanım:
    .venv/bin/python scripts/pencere_denemesi.py [ekran_goruntusu.png]

Pencere birkaç saniye görünür ve kendiliğinden kapanır. Dosya yolu verilirse
pencerenin görüntüsü o dosyaya kaydedilir.
"""

import sys

from PySide6.QtCore import Qt, QTimer, qVersion
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

GORUNME_SURESI_MS = 3000


def main() -> int:
    app = QApplication(sys.argv)

    pencere = QWidget()
    pencere.setWindowTitle("Görüntü Analiz Sistemi")
    pencere.resize(640, 240)
    pencere.setStyleSheet("background-color: #0f1b21;")

    baslik = QLabel("NEXORAI")
    baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
    baslik.setStyleSheet("color: #e8ecee; font-size: 32px; font-weight: 600; letter-spacing: 4px;")

    alt_baslik = QLabel("Kapalı Ağda Çalışan Görüntü Analiz Platformu — çğıöşü ÇĞİÖŞÜ")
    alt_baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
    alt_baslik.setStyleSheet("color: #8a8f55; font-size: 14px;")

    duzen = QVBoxLayout(pencere)
    duzen.addStretch()
    duzen.addWidget(baslik)
    duzen.addWidget(alt_baslik)
    duzen.addStretch()

    pencere.show()

    def bitir() -> None:
        if len(sys.argv) > 1:
            kaydedildi = pencere.grab().save(sys.argv[1])
            print(f"ekran görüntüsü kaydedildi: {kaydedildi}")
        print(f"Qt {qVersion()} | platform: {app.platformName()} | ekran: {app.primaryScreen().size().toTuple()}")
        app.quit()

    QTimer.singleShot(GORUNME_SURESI_MS, bitir)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
