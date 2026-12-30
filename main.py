import sys

from PyQt5.QtWidgets import (
    QApplication,
    QMessageBox
)

from screens.ana_sayfa_main import AnaSayfaMain


if __name__ == "__main__":

    uygulama = QApplication(sys.argv)

    try:

        pencere = AnaSayfaMain()

        pencere.show()

        sys.exit(uygulama.exec_())

    except ConnectionError as hata:

        QMessageBox.critical(
            None,
            "Veritabanı Bağlantı Hatası",
            str(hata)
        )

        sys.exit(1)