
import sys
import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from bson.decimal128 import Decimal128

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
    QInputDialog,
    QTableWidgetItem
)

from screens.musteri_siparis import Ui_MusteriSiparis
from database import VeritabaniYoneticisi
from models import Musteri, Siparis


class MusteriSiparisMain(QMainWindow):

    def __init__(self):
        super().__init__()

        self.ui = Ui_MusteriSiparis()
        self.ui.setupUi(self)

        self.veritabani = VeritabaniYoneticisi()

        self.musteri_kayitlari = {}
        self.urun_kayitlari = {}
        self.tum_siparisler = []

        self.secili_siparis_no = None

        self.durumlari_ayarla()
        self.baglantilari_kur()

        self.musterileri_yukle()
        self.urunleri_yukle()
        self.siparisleri_yukle()

        self.ui.durumCubugu.showMessage(
            "Müşteri ve Sipariş ekranı hazır."
        )

    def durumlari_ayarla(self):

        self.ui.secimSiparisDurumu.clear()

        self.ui.secimSiparisDurumu.addItems([
            "Beklemede",
            "Üretimde",
            "Tamamlandı"
        ])

        # Sipariş durumu üretim ekranından yönetilir.

        self.ui.secimSiparisDurumu.setEnabled(False)

        self.ui.secimSiparisDurumu.setCurrentText(
            "Beklemede"
        )

    def baglantilari_kur(self):

        self.ui.dugmeMusteriEkle.clicked.connect(
            self.musteri_ekle
        )

        self.ui.dugmeYeniSiparis.clicked.connect(
            self.yeni_siparis_hazirla
        )

        self.ui.dugmeSiparisGuncelle.clicked.connect(
            self.secili_siparisi_getir
        )

        self.ui.dugmeSiparisSil.clicked.connect(
            self.siparisi_sil
        )

        self.ui.dugmeSiparisiKaydet.clicked.connect(
            self.siparisi_kaydet
        )

        self.ui.dugmeFormuTemizle.clicked.connect(
            self.formu_temizle
        )

        self.ui.dugmeAra.clicked.connect(
            self.ara
        )

        self.ui.dugmeAramayiTemizle.clicked.connect(
            self.aramayi_temizle
        )

        self.ui.secimUrun.currentIndexChanged.connect(
            self.urun_secimi_degisti
        )

        self.ui.girdiUzunluk.valueChanged.connect(
            self.tutari_hesapla
        )

        self.ui.girdiGenislik.valueChanged.connect(
            self.tutari_hesapla
        )

        self.ui.girdiAdet.valueChanged.connect(
            self.tutari_hesapla
        )

    def ondalik_deger(self, deger):

        if isinstance(deger, Decimal128):
            return deger.to_decimal()

        return Decimal(str(deger or 0))

    def para_yaz(self, tutar):

        metin = f"{tutar:,.2f}"

        metin = metin.replace(",", "X")
        metin = metin.replace(".", ",")
        metin = metin.replace("X", ".")

        return metin + " ₺"

    def alan_yaz(self, alan):

        return f"{alan:.2f}".replace(".", ",") + " m²"

    def sonraki_kodu_olustur(self, koleksiyon, alan, on_ek):

        en_buyuk = 0

        for belge in koleksiyon.find({}, {alan: 1}):

            kod = str(belge.get(alan, ""))

            eslesme = re.fullmatch(
                re.escape(on_ek) + r"(\d+)",
                kod,
                re.IGNORECASE
            )

            if eslesme:

                en_buyuk = max(
                    en_buyuk,
                    int(eslesme.group(1))
                )

        return f"{on_ek}{en_buyuk + 1:03d}"

    def musterileri_yukle(self):

        secili_kod = self.ui.secimMusteri.currentData()

        self.ui.secimMusteri.blockSignals(True)
        self.ui.secimMusteri.clear()

        self.musteri_kayitlari = {}

        musteriler = self.veritabani.musteriler.find().sort(
            "musteri_adi", 1
        )

        for belge in musteriler:

            musteri = Musteri.belgeden_olustur(belge)

            self.musteri_kayitlari[
                musteri.musteri_kodu
            ] = musteri

            self.ui.secimMusteri.addItem(
                f"{musteri.musteri_adi} - {musteri.telefon}",
                musteri.musteri_kodu
            )

        if secili_kod is not None:

            yeni_sira = self.ui.secimMusteri.findData(
                secili_kod
            )

            self.ui.secimMusteri.setCurrentIndex(yeni_sira)

        else:

            self.ui.secimMusteri.setCurrentIndex(-1)

        self.ui.secimMusteri.blockSignals(False)

    def urunleri_yukle(self):

        secili_kod = self.ui.secimUrun.currentData()

        self.ui.secimUrun.blockSignals(True)
        self.ui.secimUrun.clear()

        self.urun_kayitlari = {}

        urunler = self.veritabani.mermerler.find().sort(
            "mermer_adi", 1
        )

        for urun in urunler:

            kod = urun.get("urun_kodu")

            fiyat = self.ondalik_deger(
                urun.get("birim_fiyat", 0)
            )

            self.urun_kayitlari[kod] = {
                "urun_kodu": kod,
                "mermer_adi": urun.get("mermer_adi", ""),
                "urun_turu": urun.get("urun_turu", ""),
                "renk": urun.get("renk", ""),
                "birim_fiyat": fiyat
            }

            self.ui.secimUrun.addItem(
                f'{urun.get("mermer_adi", "")} - '
                f'{urun.get("urun_turu", "")} - '
                f'{urun.get("renk", "")}',
                kod
            )

        if secili_kod is not None:

            yeni_sira = self.ui.secimUrun.findData(
                secili_kod
            )

            self.ui.secimUrun.setCurrentIndex(yeni_sira)

        else:

            self.ui.secimUrun.setCurrentIndex(-1)

        self.ui.secimUrun.blockSignals(False)

        self.urun_secimi_degisti()

    def musteri_ekle(self):

        ad, onay = QInputDialog.getText(
            self,
            "Müşteri Ekle",
            "Müşteri veya firma adını girin:"
        )

        if not onay:
            return

        ad = ad.strip()

        if not ad:

            QMessageBox.warning(
                self,
                "Eksik Bilgi",
                "Müşteri adı boş bırakılamaz."
            )

            return

        telefon, onay = QInputDialog.getText(
            self,
            "Müşteri Telefonu",
            "Telefon numarasını girin:"
        )

        if not onay:
            return

        telefon = telefon.strip()

        if not telefon:

            QMessageBox.warning(
                self,
                "Eksik Bilgi",
                "Telefon numarası boş bırakılamaz."
            )

            return

        try:

            mevcut = self.veritabani.musteriler.find_one({
                "telefon": telefon
            })

            if mevcut is not None:

                QMessageBox.warning(
                    self,
                    "Müşteri Bulundu",
                    "Bu telefon numarasıyla kayıtlı bir müşteri var."
                )

                return

            musteri_kodu = self.sonraki_kodu_olustur(
                self.veritabani.musteriler,
                "musteri_kodu",
                "M"
            )

            musteri = Musteri(
                musteri_kodu,
                ad,
                telefon
            )

            self.veritabani.musteriler.insert_one(
                musteri.belge_olustur()
            )

            self.musterileri_yukle()

            yeni_sira = self.ui.secimMusteri.findData(
                musteri_kodu
            )

            self.ui.secimMusteri.setCurrentIndex(
                yeni_sira
            )

            QMessageBox.information(
                self,
                "Başarılı",
                "Müşteri kaydı oluşturuldu."
            )

            self.ui.durumCubugu.showMessage(
                "Yeni müşteri eklendi."
            )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def yeni_siparis_hazirla(self):

        self.formu_temizle()

        self.ui.durumCubugu.showMessage(
            "Yeni sipariş oluşturmak için form hazır."
        )

    def urun_secimi_degisti(self, *args):

        urun_kodu = self.ui.secimUrun.currentData()

        urun = self.urun_kayitlari.get(urun_kodu)

        if urun is None:

            self.ui.etiketBirimFiyatDeger.clear()
            self.ui.etiketTahminiTutarDeger.clear()

            return

        fiyat = urun["birim_fiyat"]

        self.ui.etiketBirimFiyatDeger.setText(
            self.para_yaz(fiyat) + " / m²"
        )

        self.tutari_hesapla()

    def siparis_hesabini_yap(self):

        urun_kodu = self.ui.secimUrun.currentData()

        urun = self.urun_kayitlari.get(urun_kodu)

        if urun is None:
            return None

        uzunluk = Decimal(
            str(self.ui.girdiUzunluk.value())
        )

        genislik = Decimal(
            str(self.ui.girdiGenislik.value())
        )

        adet = self.ui.girdiAdet.value()

        if uzunluk <= 0 or genislik <= 0:
            return None

        siparis = Siparis(
            siparis_no="",
            musteri_kodu="",
            musteri_adi="",
            urun_kodu=urun["urun_kodu"],
            urun_adi=urun["mermer_adi"],
            urun_turu=urun["urun_turu"],
            uzunluk_cm=uzunluk,
            genislik_cm=genislik,
            adet=adet,
            birim_fiyat=urun["birim_fiyat"]
        )

        return siparis

    def tutari_hesapla(self, *args):

        try:

            siparis = self.siparis_hesabini_yap()

            if siparis is None:

                self.ui.etiketTahminiTutarDeger.clear()

                return

            toplam_alan = siparis.toplam_alan_hesapla()

            toplam_tutar = siparis.tutar_hesapla()

            self.ui.etiketTahminiTutarDeger.setText(
                self.para_yaz(toplam_tutar)
            )

            self.ui.durumCubugu.showMessage(
                "Sipariş alanı: "
                + self.alan_yaz(toplam_alan)
            )

        except (ValueError, ArithmeticError):

            self.ui.etiketTahminiTutarDeger.clear()

    def formu_temizle(self):

        self.secili_siparis_no = None

        self.ui.secimMusteri.setCurrentIndex(-1)
        self.ui.secimUrun.setCurrentIndex(-1)

        self.ui.girdiUzunluk.setValue(0)
        self.ui.girdiGenislik.setValue(0)
        self.ui.girdiAdet.setValue(1)

        self.ui.secimSiparisDurumu.setCurrentText(
            "Beklemede"
        )

        self.ui.etiketBirimFiyatDeger.clear()
        self.ui.etiketTahminiTutarDeger.clear()

        self.ui.tabloSiparisler.clearSelection()

        self.ui.dugmeSiparisiKaydet.setText(
            "SİPARİŞİ KAYDET"
        )

    def siparisi_kaydet(self):

        musteri_kodu = self.ui.secimMusteri.currentData()
        urun_kodu = self.ui.secimUrun.currentData()

        if not musteri_kodu:

            QMessageBox.warning(
                self,
                "Müşteri Seçilmedi",
                "Lütfen bir müşteri seçin."
            )

            return

        if not urun_kodu:

            QMessageBox.warning(
                self,
                "Ürün Seçilmedi",
                "Lütfen bir mermer ürünü seçin."
            )

            return

        musteri = self.musteri_kayitlari.get(musteri_kodu)

        urun = self.urun_kayitlari.get(urun_kodu)

        if musteri is None or urun is None:

            QMessageBox.warning(
                self,
                "Kayıt Bulunamadı",
                "Müşteri veya ürün bilgisi bulunamadı."
            )

            return

        try:

            siparis_no = self.secili_siparis_no

            mevcut = None

            if siparis_no is None:

                siparis_no = self.sonraki_kodu_olustur(
                    self.veritabani.siparisler,
                    "siparis_no",
                    "S"
                )

                olusturma_tarihi = datetime.now()

                durum = "Beklemede"
                uretim_asamasi = "Hazırlık"

            else:

                mevcut = self.veritabani.siparisler.find_one({
                    "siparis_no": siparis_no
                })

                if mevcut is None:

                    QMessageBox.warning(
                        self,
                        "Kayıt Bulunamadı",
                        "Güncellenecek sipariş bulunamadı."
                    )

                    return

                if (
                    mevcut.get("stok_dusuldu", False)
                    or mevcut.get("uretim_asamasi") == "Tamamlandı"
                ):

                    QMessageBox.warning(
                        self,
                        "Sipariş Kilitli",
                        "Tamamlanmış siparişin bilgileri değiştirilemez."
                    )

                    return

                olusturma_tarihi = mevcut.get(
                    "olusturma_tarihi",
                    datetime.now()
                )

                durum = mevcut.get(
                    "durum",
                    "Beklemede"
                )

                uretim_asamasi = mevcut.get(
                    "uretim_asamasi",
                    "Hazırlık"
                )

            siparis = Siparis(
                siparis_no=siparis_no,
                musteri_kodu=musteri.musteri_kodu,
                musteri_adi=musteri.musteri_adi,
                urun_kodu=urun["urun_kodu"],
                urun_adi=urun["mermer_adi"],
                urun_turu=urun["urun_turu"],
                uzunluk_cm=self.ui.girdiUzunluk.value(),
                genislik_cm=self.ui.girdiGenislik.value(),
                adet=self.ui.girdiAdet.value(),
                birim_fiyat=urun["birim_fiyat"],
                durum=durum,
                olusturma_tarihi=olusturma_tarihi
            )

            belge = siparis.belge_olustur()

            belge["uretim_asamasi"] = uretim_asamasi

            if mevcut is None:

                belge["stok_dusuldu"] = False

                self.veritabani.siparisler.insert_one(
                    belge
                )

                mesaj = "Yeni sipariş oluşturuldu."

            else:

                self.veritabani.siparisler.update_one(
                    {"siparis_no": siparis_no},
                    {"$set": belge}
                )

                mesaj = "Sipariş bilgileri güncellendi."

            self.siparisleri_yukle()
            self.formu_temizle()

            QMessageBox.information(
                self,
                "İşlem Başarılı",
                mesaj
            )

            self.ui.durumCubugu.showMessage(mesaj)

        except (ValueError, ArithmeticError) as hata:

            QMessageBox.warning(
                self,
                "Hesaplama Hatası",
                str(hata)
            )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def siparisleri_yukle(self):

        self.tum_siparisler = list(
            self.veritabani.siparisler.find().sort(
                "siparis_no", 1
            )
        )

        self.tabloyu_guncelle(
            self.tum_siparisler
        )

    def tabloyu_guncelle(self, siparisler):

        tablo = self.ui.tabloSiparisler

        tablo.setRowCount(0)

        for siparis in siparisler:

            satir = tablo.rowCount()

            tablo.insertRow(satir)

            uzunluk = self.ondalik_deger(
                siparis.get("uzunluk_cm", 0)
            )

            genislik = self.ondalik_deger(
                siparis.get("genislik_cm", 0)
            )

            tutar = self.ondalik_deger(
                siparis.get("tahmini_tutar", 0)
            )

            degerler = [
                siparis.get("siparis_no", ""),
                siparis.get("musteri_adi", ""),
                siparis.get("urun_adi", ""),
                f"{uzunluk} × {genislik} cm",
                str(siparis.get("adet", 0)),
                self.para_yaz(tutar),
                siparis.get("durum", "")
            ]

            for sutun, deger in enumerate(degerler):

                hucre = QTableWidgetItem(str(deger))

                hucre.setTextAlignment(
                    Qt.AlignCenter
                )

                tablo.setItem(satir, sutun, hucre)

        tablo.resizeColumnsToContents()

    def secili_siparisi_getir(self):

        satir = self.ui.tabloSiparisler.currentRow()

        if satir < 0:

            QMessageBox.information(
                self,
                "Sipariş Seçilmedi",
                "Düzenlemek için tablodan bir sipariş seçin."
            )

            return

        hucre = self.ui.tabloSiparisler.item(satir, 0)

        if hucre is None:
            return

        siparis_no = hucre.text()

        siparis = self.veritabani.siparisler.find_one({
            "siparis_no": siparis_no
        })

        if siparis is None:
            return

        if (
            siparis.get("stok_dusuldu", False)
            or siparis.get("uretim_asamasi") == "Tamamlandı"
        ):

            QMessageBox.warning(
                self,
                "Sipariş Kilitli",
                "Tamamlanmış sipariş düzenlenemez."
            )

            return

        musteri_sira = self.ui.secimMusteri.findData(
            siparis.get("musteri_kodu")
        )

        urun_sira = self.ui.secimUrun.findData(
            siparis.get("urun_kodu")
        )

        if musteri_sira < 0 or urun_sira < 0:

            QMessageBox.warning(
                self,
                "Bilgi Eksik",
                "Siparişin müşterisi veya ürünü bulunamadı."
            )

            return

        self.secili_siparis_no = siparis_no

        self.ui.secimMusteri.setCurrentIndex(
            musteri_sira
        )

        self.ui.secimUrun.setCurrentIndex(
            urun_sira
        )

        self.ui.girdiUzunluk.setValue(
            float(
                self.ondalik_deger(
                    siparis.get("uzunluk_cm", 0)
                )
            )
        )

        self.ui.girdiGenislik.setValue(
            float(
                self.ondalik_deger(
                    siparis.get("genislik_cm", 0)
                )
            )
        )

        self.ui.girdiAdet.setValue(
            int(siparis.get("adet", 1))
        )

        self.ui.secimSiparisDurumu.setCurrentText(
            siparis.get("durum", "Beklemede")
        )

        self.tutari_hesapla()

        self.ui.dugmeSiparisiKaydet.setText(
            "SİPARİŞİ GÜNCELLE"
        )

        self.ui.durumCubugu.showMessage(
            f"{siparis_no} düzenleme için hazır."
        )

    def siparisi_sil(self):

        satir = self.ui.tabloSiparisler.currentRow()

        if satir < 0:

            QMessageBox.information(
                self,
                "Sipariş Seçilmedi",
                "Silmek için tablodan bir sipariş seçin."
            )

            return

        hucre = self.ui.tabloSiparisler.item(satir, 0)

        if hucre is None:
            return

        siparis_no = hucre.text()

        try:

            siparis = self.veritabani.siparisler.find_one({
                "siparis_no": siparis_no
            })

            if siparis is None:
                return

            if (
                siparis.get("stok_dusuldu", False)
                or siparis.get("uretim_asamasi") == "Tamamlandı"
            ):

                QMessageBox.warning(
                    self,
                    "Sipariş Silinemez",
                    "Tamamlanmış sipariş silinemez. "
                    "Stok hareketi bulunduğu için kayıt korunmalıdır."
                )

                return

            cevap = QMessageBox.question(
                self,
                "Sipariş Sil",
                f"{siparis_no} numaralı siparişi silmek istiyor musunuz?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if cevap != QMessageBox.Yes:
                return

            self.veritabani.siparisler.delete_one({
                "siparis_no": siparis_no
            })

            self.veritabani.uretimler.delete_many({
                "siparis_no": siparis_no
            })

            self.siparisleri_yukle()
            self.formu_temizle()

            self.ui.durumCubugu.showMessage(
                "Sipariş kaydı silindi."
            )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def ara(self):

        aranan = (
            self.ui.girdiMusteriSiparisAra.text()
            .strip()
            .casefold()
        )

        sonuc = []

        for siparis in self.tum_siparisler:

            siparis_no = str(
                siparis.get("siparis_no", "")
            ).casefold()

            musteri_adi = str(
                siparis.get("musteri_adi", "")
            ).casefold()

            if (
                aranan in siparis_no
                or aranan in musteri_adi
            ):

                sonuc.append(siparis)

        self.tabloyu_guncelle(sonuc)

        self.ui.durumCubugu.showMessage(
            f"{len(sonuc)} sipariş bulundu."
        )

    def aramayi_temizle(self):

        self.ui.girdiMusteriSiparisAra.clear()

        self.tabloyu_guncelle(
            self.tum_siparisler
        )

        self.ui.durumCubugu.showMessage(
            "Arama temizlendi."
        )


if __name__ == "__main__":

    uygulama = QApplication(sys.argv)

    pencere = MusteriSiparisMain()
    pencere.show()

    sys.exit(uygulama.exec_())
