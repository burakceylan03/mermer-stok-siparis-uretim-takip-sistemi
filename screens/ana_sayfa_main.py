
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal

from bson.decimal128 import Decimal128

from PyQt5.QtCore import Qt, QRectF, QTimer
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QMessageBox,
    QSizePolicy
)

from screens.ana_sayfa import Ui_AnaSayfa
from screens.stok_depo_main import StokDepoMain
from screens.musteri_siparis_main import MusteriSiparisMain
from screens.uretim_takibi_main import UretimTakibiMain
from database import VeritabaniYoneticisi


class GrafikWidget(QWidget):

    def __init__(self, grafik_turu, parent=None):
        super().__init__(parent)

        self.grafik_turu = grafik_turu
        self.veriler = []

        self.setMinimumHeight(165)
        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

    def verileri_ayarla(self, veriler):

        self.veriler = veriler
        self.update()

    def sayi_yaz(self, deger):

        metin = f"{deger:,.2f}"
        metin = metin.replace(",", "X")
        metin = metin.replace(".", ",")
        return metin.replace("X", ".")

    def paintEvent(self, olay):

        cizici = QPainter(self)
        cizici.setRenderHint(QPainter.Antialiasing)

        alan = self.rect().adjusted(12, 8, -12, -8)

        if not self.veriler:

            cizici.setPen(QColor("#687582"))
            cizici.drawText(
                alan,
                Qt.AlignCenter,
                "Henüz görüntülenecek veri bulunmuyor."
            )

            cizici.end()
            return

        if self.grafik_turu == "sutun":

            self.sutun_grafigi_ciz(cizici, alan)

        else:

            self.cubuk_grafigi_ciz(cizici, alan)

        cizici.end()

    def sutun_grafigi_ciz(self, cizici, alan):

        sol = alan.left() + 8
        ust = alan.top() + 28
        alt = alan.bottom() - 35

        genislik = alan.width() - 16
        yukseklik = alt - ust

        en_buyuk = max(
            [float(deger) for isim, deger in self.veriler] + [1.0]
        )

        adet = len(self.veriler)

        sutun_araligi = genislik / adet

        sutun_genisligi = min(
            42,
            sutun_araligi * 0.55
        )

        cizici.setPen(QColor("#687582"))

        cizici.drawText(
            QRectF(sol, alan.top(), genislik, 18),
            Qt.AlignLeft,
            "Stok miktarı (m²)"
        )

        for sira, (isim, deger) in enumerate(self.veriler):

            sayi = float(deger)

            x = sol + sira * sutun_araligi

            sutun_yuksekligi = (
                sayi / en_buyuk
            ) * max(1, yukseklik - 20)

            y = alt - sutun_yuksekligi

            sutun = QRectF(
                x + (sutun_araligi - sutun_genisligi) / 2,
                y,
                sutun_genisligi,
                sutun_yuksekligi
            )

            cizici.setPen(Qt.NoPen)
            cizici.setBrush(QColor("#48677D"))

            cizici.drawRoundedRect(
                sutun,
                4,
                4
            )

            cizici.setPen(QColor("#263746"))

            cizici.drawText(
                QRectF(
                    x - 5,
                    y - 22,
                    sutun_araligi + 10,
                    20
                ),
                Qt.AlignCenter,
                self.sayi_yaz(sayi)
            )

            cizici.drawText(
                QRectF(
                    x - 5,
                    alt + 5,
                    sutun_araligi + 10,
                    30
                ),
                Qt.AlignHCenter | Qt.AlignTop,
                isim[:11]
            )

    def cubuk_grafigi_ciz(self, cizici, alan):

        en_buyuk = max(
            [deger for isim, deger in self.veriler] + [1]
        )

        satir_yuksekligi = (
            alan.height() / len(self.veriler)
        )

        etiket_genisligi = 100

        grafik_genisligi = (
            alan.width() - etiket_genisligi - 45
        )

        for sira, (isim, deger) in enumerate(self.veriler):

            y = alan.top() + sira * satir_yuksekligi

            cizici.setPen(QColor("#263746"))

            cizici.drawText(
                QRectF(
                    alan.left(),
                    y,
                    etiket_genisligi - 5,
                    satir_yuksekligi
                ),
                Qt.AlignVCenter | Qt.AlignLeft,
                isim
            )

            cubuk_genisligi = (
                deger / en_buyuk
            ) * grafik_genisligi

            cubuk_yuksekligi = min(
                20,
                satir_yuksekligi * 0.55
            )

            cubuk = QRectF(
                alan.left() + etiket_genisligi,
                y + (satir_yuksekligi - cubuk_yuksekligi) / 2,
                cubuk_genisligi,
                cubuk_yuksekligi
            )

            cizici.setPen(Qt.NoPen)
            cizici.setBrush(QColor("#48677D"))

            cizici.drawRoundedRect(
                cubuk,
                4,
                4
            )

            cizici.setPen(QColor("#263746"))

            cizici.drawText(
                QRectF(
                    cubuk.right() + 5,
                    y,
                    35,
                    satir_yuksekligi
                ),
                Qt.AlignVCenter,
                str(deger)
            )


class AnaSayfaMain(QMainWindow):

    def __init__(self):
        super().__init__()

        self.ui = Ui_AnaSayfa()
        self.ui.setupUi(self)

        self.veritabani = VeritabaniYoneticisi()

        self.stok_penceresi = None
        self.siparis_penceresi = None
        self.uretim_penceresi = None

        self.grafikleri_hazirla()
        self.son_islemler_duzenle()
        self.baglantilari_kur()

        self.ozet_bilgilerini_yukle()

        self.yenileme_zamani = QTimer(self)

        self.yenileme_zamani.timeout.connect(
            self.ozet_bilgilerini_yukle
        )

        self.yenileme_zamani.start(10000)

        self.ui.durumCubugu.showMessage(
            "Sistem hazır."
        )

    def ondalik_deger(self, deger):

        if isinstance(deger, Decimal128):
            return deger.to_decimal()

        return Decimal(str(deger or 0))

    def sayi_yaz(self, deger):

        metin = f"{deger:,.2f}"

        metin = metin.replace(",", "X")
        metin = metin.replace(".", ",")

        return metin.replace("X", ".")

    def grafikleri_hazirla(self):

        self.ui.etiketStokGrafigi.hide()
        self.ui.etiketSiparisGrafigi.hide()

        self.stok_grafigi = GrafikWidget("sutun")
        self.siparis_grafigi = GrafikWidget("cubuk")

        self.ui.stokGrafigiAlani.layout().addWidget(
            self.stok_grafigi
        )

        self.ui.siparisGrafigiAlani.layout().addWidget(
            self.siparis_grafigi
        )

    def son_islemler_duzenle(self):

        duzen = self.ui.sonIslemlerCercevesi.layout()

        for sira in reversed(range(duzen.count())):

            oge = duzen.itemAt(sira)

            if oge.spacerItem() is not None:

                duzen.takeAt(sira)

        self.ui.etiketSonIslemlerBilgi.setWordWrap(True)

        self.ui.etiketSonIslemlerBilgi.setAlignment(
            Qt.AlignLeft | Qt.AlignTop
        )

        self.ui.etiketSonIslemlerBilgi.setText(
            "Henüz kayıt bulunmuyor."
        )

    def baglantilari_kur(self):

        self.ui.dugmeAnaSayfa.clicked.connect(
            self.ana_sayfayi_goster
        )

        self.ui.dugmeStokDepo.clicked.connect(
            self.stok_depo_ac
        )

        self.ui.dugmeMusteriSiparis.clicked.connect(
            self.musteri_siparis_ac
        )

        self.ui.dugmeUretimTakibi.clicked.connect(
            self.uretim_takibi_ac
        )

    def ana_sayfayi_goster(self):

        self.ozet_bilgilerini_yukle()

        self.ui.durumCubugu.showMessage(
            "Ana Sayfa güncellendi."
        )

    def stok_depo_ac(self):

        try:

            if self.stok_penceresi is None:

                self.stok_penceresi = StokDepoMain()

                self.stok_penceresi.setAttribute(
                    Qt.WA_DeleteOnClose
                )

                self.stok_penceresi.destroyed.connect(
                    self.stok_penceresi_kapatildi
                )

            self.stok_penceresi.show()
            self.stok_penceresi.raise_()
            self.stok_penceresi.activateWindow()

        except Exception as hata:

            self.hata_goster(hata)

    def stok_penceresi_kapatildi(self):

        self.stok_penceresi = None
        self.ozet_bilgilerini_yukle()

    def musteri_siparis_ac(self):

        try:

            if self.siparis_penceresi is None:

                self.siparis_penceresi = MusteriSiparisMain()

                self.siparis_penceresi.setAttribute(
                    Qt.WA_DeleteOnClose
                )

                self.siparis_penceresi.destroyed.connect(
                    self.siparis_penceresi_kapatildi
                )

            self.siparis_penceresi.show()
            self.siparis_penceresi.raise_()
            self.siparis_penceresi.activateWindow()

        except Exception as hata:

            self.hata_goster(hata)

    def siparis_penceresi_kapatildi(self):

        self.siparis_penceresi = None
        self.ozet_bilgilerini_yukle()

    def uretim_takibi_ac(self):

        try:

            if self.uretim_penceresi is None:

                self.uretim_penceresi = UretimTakibiMain()

                self.uretim_penceresi.setAttribute(
                    Qt.WA_DeleteOnClose
                )

                self.uretim_penceresi.destroyed.connect(
                    self.uretim_penceresi_kapatildi
                )

            self.uretim_penceresi.show()
            self.uretim_penceresi.raise_()
            self.uretim_penceresi.activateWindow()

        except Exception as hata:

            self.hata_goster(hata)

    def uretim_penceresi_kapatildi(self):

        self.uretim_penceresi = None
        self.ozet_bilgilerini_yukle()

    def hata_goster(self, hata):

        QMessageBox.critical(
            self,
            "İşlem Hatası",
            str(hata)
        )

    def tarih_degerini_al(self, belge):

        tarih = (
            belge.get("guncelleme_tarihi")
            or belge.get("olusturma_tarihi")
        )

        if isinstance(tarih, datetime):

            return tarih.timestamp()

        kimlik = belge.get("_id")

        if hasattr(kimlik, "generation_time"):

            return kimlik.generation_time.timestamp()

        return 0

    def son_islemleri_guncelle(
        self,
        mermerler,
        siparisler
    ):

        islemler = []

        for mermer in mermerler:

            tarih = self.tarih_degerini_al(mermer)

            ad = mermer.get("mermer_adi", "")
            kod = mermer.get("urun_kodu", "")

            islemler.append((
                tarih,
                "Mermer kaydı: " + ad + " (" + kod + ")"
            ))

        for siparis in siparisler:

            tarih = self.tarih_degerini_al(siparis)

            siparis_no = siparis.get("siparis_no", "")
            musteri = siparis.get("musteri_adi", "")

            islemler.append((
                tarih,
                "Sipariş: " + siparis_no + " - " + musteri
            ))

        islemler.sort(
            key=lambda kayit: kayit[0],
            reverse=True
        )

        son_islemler = islemler[:6]

        if not son_islemler:

            self.ui.etiketSonIslemlerBilgi.setText(
                "Henüz kayıt bulunmuyor."
            )

            return

        satirlar = []

        for tarih, aciklama in son_islemler:

            if tarih > 0:

                tarih_metni = datetime.fromtimestamp(
                    tarih
                ).strftime("%d.%m.%Y %H:%M")

                satirlar.append(
                    tarih_metni + "  |  " + aciklama
                )

            else:

                satirlar.append(aciklama)

        self.ui.etiketSonIslemlerBilgi.setText(
            "\n".join(satirlar)
        )

    def stok_grafigini_guncelle(self, mermerler):

        grafik_verileri = []

        sirali_mermerler = sorted(
            mermerler,
            key=lambda kayit: self.ondalik_deger(
                kayit.get("stok_miktari", 0)
            ),
            reverse=True
        )

        for mermer in sirali_mermerler[:6]:

            ad = mermer.get(
                "mermer_adi",
                "İsimsiz"
            )

            stok = self.ondalik_deger(
                mermer.get("stok_miktari", 0)
            )

            grafik_verileri.append(
                (ad, stok)
            )

        self.stok_grafigi.verileri_ayarla(
            grafik_verileri
        )

    def siparis_grafigini_guncelle(self, siparisler):

        durum_sayilari = Counter()

        for siparis in siparisler:

            durum = siparis.get(
                "durum",
                "Belirtilmemiş"
            )

            durum_sayilari[durum] += 1

        grafik_verileri = list(
            durum_sayilari.items()
        )

        self.siparis_grafigi.verileri_ayarla(
            grafik_verileri
        )

    def ozet_bilgilerini_yukle(self):

        try:

            mermerler = list(
                self.veritabani.mermerler.find()
            )

            siparisler = list(
                self.veritabani.siparisler.find()
            )

            toplam_mermer = len(mermerler)

            kritik_stok = 0

            for mermer in mermerler:

                stok = self.ondalik_deger(
                    mermer.get("stok_miktari", 0)
                )

                kritik_seviye = self.ondalik_deger(
                    mermer.get("kritik_stok", 0)
                )

                if stok <= kritik_seviye:

                    kritik_stok += 1

            bekleyen_siparis = sum(
                1
                for siparis in siparisler
                if siparis.get("durum") == "Beklemede"
            )

            self.ui.etiketToplamMermerDeger.setText(
                str(toplam_mermer)
            )

            self.ui.etiketKritikStokDeger.setText(
                str(kritik_stok)
            )

            self.ui.etiketBekleyenSiparisDeger.setText(
                str(bekleyen_siparis)
            )

            self.son_islemleri_guncelle(
                mermerler,
                siparisler
            )

            self.stok_grafigini_guncelle(
                mermerler
            )

            self.siparis_grafigini_guncelle(
                siparisler
            )

            self.ui.durumCubugu.showMessage(
                "Dashboard bilgileri güncellendi."
            )

        except Exception as hata:

            self.ui.etiketToplamMermerDeger.clear()
            self.ui.etiketKritikStokDeger.clear()
            self.ui.etiketBekleyenSiparisDeger.clear()

            self.ui.etiketSonIslemlerBilgi.setText(
                "Veriler yüklenemedi. Veritabanı bağlantısını kontrol edin."
            )

            self.stok_grafigi.verileri_ayarla([])
            self.siparis_grafigi.verileri_ayarla([])

            self.ui.durumCubugu.showMessage(
                "Dashboard verileri yüklenemedi."
            )

            print("Dashboard hatası:", hata)


if __name__ == "__main__":

    uygulama = QApplication(sys.argv)

    pencere = AnaSayfaMain()
    pencere.show()

    sys.exit(uygulama.exec_())
