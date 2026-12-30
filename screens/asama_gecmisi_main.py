
from datetime import datetime

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QTableWidgetItem

from screens.asama_gecmisi import Ui_AsamaGecmisi
from models import Uretim


class AsamaGecmisiMain(QDialog):

    def __init__(self, siparis_no, veritabani, parent=None):
        super().__init__(parent)

        self.ui = Ui_AsamaGecmisi()
        self.ui.setupUi(self)

        self.siparis_no = siparis_no
        self.veritabani = veritabani

        self.ui.etiketSiparisNoDeger.setText(siparis_no)

        self.ui.dugmeKapat.clicked.connect(self.close)

        self.gecmis_kayitlarini_yukle()

    def gecmis_kayitlarini_yukle(self):

        tablo = self.ui.tabloAsamaGecmisi
        tablo.setRowCount(0)

        try:

            belgeler = self.veritabani.uretimler.find({
                "siparis_no": self.siparis_no
            }).sort("tarih", 1)

            for belge in belgeler:

                uretim = Uretim.belgeden_olustur(belge)

                satir = tablo.rowCount()
                tablo.insertRow(satir)

                if isinstance(uretim.tarih, datetime):

                    tarih_metni = uretim.tarih.strftime(
                        "%d.%m.%Y %H:%M"
                    )

                else:

                    tarih_metni = str(uretim.tarih)

                degerler = [
                    tarih_metni,
                    uretim.onceki_asama,
                    uretim.yeni_asama,
                    uretim.aciklama
                ]

                for sutun, deger in enumerate(degerler):

                    hucre = QTableWidgetItem(str(deger))

                    hucre.setTextAlignment(Qt.AlignCenter)

                    tablo.setItem(satir, sutun, hucre)

            tablo.resizeColumnsToContents()

            self.ui.etiketKayitBilgisi.setVisible(
                tablo.rowCount() == 0
            )

        except Exception as hata:

            self.ui.etiketKayitBilgisi.setText(
                "Geçmiş kayıtları yüklenemedi: " + str(hata)
            )

            self.ui.etiketKayitBilgisi.show()
