
import sys
import re
from decimal import Decimal, InvalidOperation

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem
)

from screens.stok_depo import Ui_StokDepo
from database import VeritabaniYoneticisi
from models import MermerStok


class StokDepoMain(QMainWindow):

    def __init__(self):
        super().__init__()

        self.ui = Ui_StokDepo()
        self.ui.setupUi(self)

        self.veritabani = VeritabaniYoneticisi()

        self.tum_kayitlar = []
        self.secili_urun_kodu = None

        self.baglantilari_kur()
        self.kayitlari_yukle()

        self.ui.durumCubugu.showMessage(
            "Stok ve Depo ekranı hazır."
        )

    def baglantilari_kur(self):

        self.ui.dugmeMermerEkle.clicked.connect(
            self.yeni_kayit_hazirla
        )

        self.ui.dugmeKaydet.clicked.connect(
            self.kaydet
        )

        self.ui.dugmeGuncelle.clicked.connect(
            self.secili_kaydi_getir
        )

        self.ui.dugmeSil.clicked.connect(
            self.kaydi_sil
        )

        self.ui.dugmeAra.clicked.connect(
            self.ara_ve_filtrele
        )

        self.ui.dugmeFiltreTemizle.clicked.connect(
            self.filtreleri_temizle
        )

        self.ui.dugmeFormTemizle.clicked.connect(
            self.formu_temizle
        )

        self.ui.dugmeStokKontrol.clicked.connect(
            self.kritik_stoklari_goster
        )

        self.ui.tabloMermerler.itemSelectionChanged.connect(
            self.secim_degisti
        )

    def sayi_yaz(self, deger):

        metin = f"{deger:.2f}"

        return metin.replace(".", ",")

    def kayitlari_yukle(self):

        self.tum_kayitlar = []

        try:

            belgeler = self.veritabani.mermerler.find().sort(
                "urun_kodu", 1
            )

            for belge in belgeler:

                mermer = MermerStok.belgeden_olustur(belge)

                kayit = {
                    "urun_kodu": mermer.urun_kodu,
                    "mermer_adi": mermer.mermer_adi,
                    "urun_turu": mermer.urun_turu,
                    "renk": mermer.renk,
                    "kalinlik": mermer.kalinlik,
                    "olcu": mermer.olcu,
                    "stok_miktari": mermer.stok_miktari,
                    "kritik_stok": mermer.kritik_stok,
                    "birim_fiyat": mermer.birim_fiyat,
                    "depo_konumu": mermer.depo_konumu
                }

                self.tum_kayitlar.append(kayit)

            self.tabloyu_guncelle(self.tum_kayitlar)

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def formu_temizle(self):

        self.ui.girdiUrunKodu.clear()
        self.ui.girdiMermerAdi.clear()
        self.ui.girdiUrunTuru.clear()
        self.ui.girdiRenk.clear()
        self.ui.girdiKalinlik.clear()
        self.ui.girdiOlcu.clear()
        self.ui.girdiStokMiktari.clear()
        self.ui.girdiKritikStok.clear()
        self.ui.girdiBirimFiyat.clear()
        self.ui.girdiDepoKonumu.clear()

        self.secili_urun_kodu = None

        self.ui.etiketSecimBilgisi.setText(
            "Yeni kayıt için bilgileri doldurun."
        )

        self.ui.tabloMermerler.clearSelection()

    def yeni_kayit_hazirla(self):

        self.formu_temizle()

        self.ui.girdiUrunKodu.setFocus()

        self.ui.durumCubugu.showMessage(
            "Yeni mermer kaydı için form hazır."
        )

    def form_bilgilerini_al(self):

        urun_kodu = self.ui.girdiUrunKodu.text().strip()
        mermer_adi = self.ui.girdiMermerAdi.text().strip()
        urun_turu = self.ui.girdiUrunTuru.text().strip()
        renk = self.ui.girdiRenk.text().strip()
        kalinlik = self.ui.girdiKalinlik.text().strip()
        olcu = self.ui.girdiOlcu.text().strip()

        stok_metni = (
            self.ui.girdiStokMiktari.text()
            .strip()
            .replace(",", ".")
        )

        kritik_metni = (
            self.ui.girdiKritikStok.text()
            .strip()
            .replace(",", ".")
        )

        fiyat_metni = (
            self.ui.girdiBirimFiyat.text()
            .strip()
            .replace(",", ".")
        )

        depo_konumu = self.ui.girdiDepoKonumu.text().strip()

        if not urun_kodu or not mermer_adi or not urun_turu:

            raise ValueError(
                "Ürün kodu, mermer adı ve ürün türü zorunludur."
            )

        try:

            stok_miktari = Decimal(stok_metni)
            kritik_stok = Decimal(kritik_metni)
            birim_fiyat = Decimal(fiyat_metni)

        except (ValueError, InvalidOperation):

            raise ValueError(
                "Stok, kritik stok ve birim fiyat alanlarına geçerli sayılar girin."
            )

        if not all([
            stok_miktari.is_finite(),
            kritik_stok.is_finite(),
            birim_fiyat.is_finite()
        ]):

            raise ValueError(
                "Sayısal alanlara geçerli değerler girin."
            )

        if stok_miktari < 0 or kritik_stok < 0 or birim_fiyat < 0:

            raise ValueError(
                "Stok, kritik stok ve birim fiyat negatif olamaz."
            )

        return {
            "urun_kodu": urun_kodu,
            "mermer_adi": mermer_adi,
            "urun_turu": urun_turu,
            "renk": renk,
            "kalinlik": kalinlik,
            "olcu": olcu,
            "stok_miktari": stok_miktari,
            "kritik_stok": kritik_stok,
            "birim_fiyat": birim_fiyat,
            "depo_konumu": depo_konumu
        }

    def kod_kullaniliyor_mu(self, urun_kodu):

        return self.veritabani.mermerler.find_one({
            "urun_kodu": {
                "$regex": "^" + re.escape(urun_kodu) + "$",
                "$options": "i"
            }
        })

    def kaydet(self):

        try:

            bilgiler = self.form_bilgilerini_al()

            mermer = MermerStok(**bilgiler)

            kayit = mermer.belge_olustur()

        except (ValueError, TypeError) as hata:

            QMessageBox.warning(
                self,
                "Hatalı Bilgi",
                str(hata)
            )

            return

        try:

            mevcut_belge = self.kod_kullaniliyor_mu(
                bilgiler["urun_kodu"]
            )

            if self.secili_urun_kodu is None:

                if mevcut_belge is not None:

                    QMessageBox.warning(
                        self,
                        "Kayıt Bulundu",
                        "Bu ürün kodu zaten kullanılıyor."
                    )

                    return

                self.veritabani.mermerler.insert_one(kayit)

                mesaj = "Mermer kaydı başarıyla eklendi."

            else:

                if (
                    mevcut_belge is not None
                    and mevcut_belge["urun_kodu"].casefold()
                    != self.secili_urun_kodu.casefold()
                ):

                    QMessageBox.warning(
                        self,
                        "Kayıt Bulundu",
                        "Bu ürün kodu başka bir kayıtta kullanılıyor."
                    )

                    return

                if (
                    bilgiler["urun_kodu"].casefold()
                    != self.secili_urun_kodu.casefold()
                ):

                    siparis = self.veritabani.siparisler.find_one({
                        "urun_kodu": self.secili_urun_kodu
                    })

                    if siparis is not None:

                        QMessageBox.warning(
                            self,
                            "Ürün Kodu Değiştirilemez",
                            "Bu ürün bir siparişte kullanıldığı için kodu değiştirilemez."
                        )

                        return

                self.veritabani.mermerler.update_one(
                    {"urun_kodu": self.secili_urun_kodu},
                    {"$set": kayit}
                )

                mesaj = "Mermer kaydı güncellendi."

            self.kayitlari_yukle()
            self.formu_temizle()

            self.ui.durumCubugu.showMessage(mesaj)

            QMessageBox.information(
                self,
                "İşlem Başarılı",
                mesaj
            )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def secili_kaydi_getir(self):

        satir = self.ui.tabloMermerler.currentRow()

        if satir < 0:

            QMessageBox.information(
                self,
                "Kayıt Seçilmedi",
                "Güncellemek için tablodan bir ürün seçin."
            )

            return

        hucre = self.ui.tabloMermerler.item(satir, 0)

        if hucre is None:
            return

        kod = hucre.text()

        kayit = next(
            (
                urun for urun in self.tum_kayitlar
                if urun["urun_kodu"] == kod
            ),
            None
        )

        if kayit is None:
            return

        self.secili_urun_kodu = kod

        self.ui.girdiUrunKodu.setText(kayit["urun_kodu"])
        self.ui.girdiMermerAdi.setText(kayit["mermer_adi"])
        self.ui.girdiUrunTuru.setText(kayit["urun_turu"])
        self.ui.girdiRenk.setText(kayit["renk"])
        self.ui.girdiKalinlik.setText(kayit["kalinlik"])
        self.ui.girdiOlcu.setText(kayit["olcu"])

        self.ui.girdiStokMiktari.setText(
            str(kayit["stok_miktari"]).replace(".", ",")
        )

        self.ui.girdiKritikStok.setText(
            str(kayit["kritik_stok"]).replace(".", ",")
        )

        self.ui.girdiBirimFiyat.setText(
            str(kayit["birim_fiyat"]).replace(".", ",")
        )

        self.ui.girdiDepoKonumu.setText(kayit["depo_konumu"])

        self.ui.etiketSecimBilgisi.setText(
            "Düzenleme yapın ve Kaydet düğmesine basın."
        )

    def kaydi_sil(self):

        satir = self.ui.tabloMermerler.currentRow()

        if satir < 0:

            QMessageBox.information(
                self,
                "Kayıt Seçilmedi",
                "Silmek için tablodan bir ürün seçin."
            )

            return

        hucre = self.ui.tabloMermerler.item(satir, 0)

        if hucre is None:
            return

        kod = hucre.text()

        try:

            siparis = self.veritabani.siparisler.find_one({
                "urun_kodu": kod
            })

            if siparis is not None:

                QMessageBox.warning(
                    self,
                    "Ürün Silinemez",
                    "Bu mermer bir siparişte kullanıldığı için silinemez."
                )

                return

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

            return

        cevap = QMessageBox.question(
            self,
            "Kaydı Sil",
            f"{kod} ürün kodlu kaydı silmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if cevap != QMessageBox.Yes:
            return

        try:

            sonuc = self.veritabani.mermerler.delete_one({
                "urun_kodu": kod
            })

            if sonuc.deleted_count > 0:

                self.kayitlari_yukle()
                self.formu_temizle()

                self.ui.durumCubugu.showMessage(
                    "Mermer kaydı silindi."
                )

            else:

                QMessageBox.warning(
                    self,
                    "Bilgi",
                    "Silinecek kayıt bulunamadı."
                )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def ara_ve_filtrele(self):

        mermer_adi = (
            self.ui.girdiMermerAdiAra.text()
            .strip()
            .casefold()
        )

        urun_turu = (
            self.ui.girdiUrunTuruAra.text()
            .strip()
            .casefold()
        )

        renk = (
            self.ui.girdiRenkAra.text()
            .strip()
            .casefold()
        )

        sonuc = []

        for kayit in self.tum_kayitlar:

            if (
                mermer_adi
                and mermer_adi not in kayit["mermer_adi"].casefold()
            ):
                continue

            if (
                urun_turu
                and urun_turu not in kayit["urun_turu"].casefold()
            ):
                continue

            if (
                renk
                and renk not in kayit["renk"].casefold()
            ):
                continue

            sonuc.append(kayit)

        self.tabloyu_guncelle(sonuc)

        self.ui.durumCubugu.showMessage(
            f"{len(sonuc)} kayıt bulundu."
        )

    def filtreleri_temizle(self):

        self.ui.girdiMermerAdiAra.clear()
        self.ui.girdiUrunTuruAra.clear()
        self.ui.girdiRenkAra.clear()

        self.tabloyu_guncelle(self.tum_kayitlar)

        self.ui.durumCubugu.showMessage(
            "Filtreler temizlendi."
        )

    def kritik_stoklari_goster(self):

        kritik_kayitlar = [
            kayit for kayit in self.tum_kayitlar
            if kayit["stok_miktari"] <= kayit["kritik_stok"]
        ]

        self.tabloyu_guncelle(kritik_kayitlar)

        if kritik_kayitlar:

            self.ui.durumCubugu.showMessage(
                f"Kritik stok seviyesinde {len(kritik_kayitlar)} ürün var."
            )

        else:

            QMessageBox.information(
                self,
                "Stok Kontrolü",
                "Kritik stok seviyesinde ürün bulunmuyor."
            )

    def tabloyu_guncelle(self, kayitlar):

        tablo = self.ui.tabloMermerler

        tablo.setRowCount(0)

        for kayit in kayitlar:

            satir = tablo.rowCount()

            tablo.insertRow(satir)

            degerler = [
                kayit["urun_kodu"],
                kayit["mermer_adi"] + " / " + kayit["urun_turu"],
                kayit["renk"],
                kayit["kalinlik"],
                kayit["olcu"],
                self.sayi_yaz(kayit["stok_miktari"]),
                self.sayi_yaz(kayit["kritik_stok"]),
                self.sayi_yaz(kayit["birim_fiyat"]) + " ₺",
                kayit["depo_konumu"]
            ]

            for sutun, deger in enumerate(degerler):

                hucre = QTableWidgetItem(str(deger))
                hucre.setTextAlignment(Qt.AlignCenter)

                tablo.setItem(satir, sutun, hucre)

            if kayit["stok_miktari"] <= kayit["kritik_stok"]:

                for sutun in range(tablo.columnCount()):

                    hucre = tablo.item(satir, sutun)

                    if hucre is not None:
                        hucre.setBackground(QColor("#FCE8E8"))

        tablo.resizeColumnsToContents()

    def secim_degisti(self):

        if self.ui.tabloMermerler.currentRow() >= 0:

            self.ui.etiketSecimBilgisi.setText(
                "Seçili kaydı düzenleyebilir veya silebilirsiniz."
            )


if __name__ == "__main__":

    uygulama = QApplication(sys.argv)

    pencere = StokDepoMain()
    pencere.show()

    sys.exit(uygulama.exec_())
