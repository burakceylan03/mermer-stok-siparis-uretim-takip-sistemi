
import sys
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

from screens.uretim_takibi import Ui_UretimTakibi
from screens.asama_gecmisi_main import AsamaGecmisiMain
from database import VeritabaniYoneticisi
from models import Uretim


class UretimTakibiMain(QMainWindow):

    URETIM_ASAMALARI = [
        "Hazırlık",
        "Kesim",
        "İşleme",
        "Parlatma",
        "Kalite Kontrol",
        "Tamamlandı"
    ]

    def __init__(self):
        super().__init__()

        self.ui = Ui_UretimTakibi()
        self.ui.setupUi(self)

        self.veritabani = VeritabaniYoneticisi()

        self.tum_siparisler = []
        self.goruntulenen_siparisler = []
        self.secili_siparis_no = None

        self.baglantilari_kur()
        self.siparisleri_yukle()

        self.ui.durumCubugu.showMessage(
            "Üretim Takibi ekranı hazır."
        )

    def baglantilari_kur(self):

        self.ui.dugmeAra.clicked.connect(
            self.siparis_ara
        )

        self.ui.dugmeAramayiTemizle.clicked.connect(
            self.aramayi_temizle
        )

        self.ui.dugmeAsamaGuncelle.clicked.connect(
            self.asamayi_guncelle
        )

        self.ui.dugmeAsamaGecmisi.clicked.connect(
            self.asama_gecmisini_ac
        )

        self.ui.tabloUretim.itemSelectionChanged.connect(
            self.secim_degisti
        )

    def ondalik_deger(self, deger):

        if isinstance(deger, Decimal128):
            return deger.to_decimal()

        return Decimal(str(deger or 0))

    def siparisleri_yukle(self):

        try:

            belgeler = list(
                self.veritabani.siparisler.find().sort(
                    "siparis_no", 1
                )
            )

            for belge in belgeler:

                if not belge.get("uretim_asamasi"):

                    asama = "Hazırlık"

                    self.veritabani.siparisler.update_one(
                        {"_id": belge["_id"]},
                        {"$set": {"uretim_asamasi": asama}}
                    )

                    belge["uretim_asamasi"] = asama

                elif belge.get("uretim_asamasi") == "Başlatılmadı":

                    asama = "Hazırlık"

                    self.veritabani.siparisler.update_one(
                        {"_id": belge["_id"]},
                        {"$set": {"uretim_asamasi": asama}}
                    )

                    belge["uretim_asamasi"] = asama

            self.tum_siparisler = belgeler

            self.tabloyu_guncelle(
                self.tum_siparisler
            )

        except Exception as hata:

            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                str(hata)
            )

    def tabloyu_guncelle(self, siparisler):

        tablo = self.ui.tabloUretim

        tablo.setRowCount(0)

        self.secili_siparis_no = None
        self.goruntulenen_siparisler = siparisler

        self.ui.etiketSeciliSiparisDeger.clear()
        self.ui.etiketMevcutAsamaDeger.clear()

        for siparis in siparisler:

            satir = tablo.rowCount()
            tablo.insertRow(satir)

            degerler = [
                siparis.get("siparis_no", ""),
                siparis.get("musteri_adi", ""),
                siparis.get("urun_adi", ""),
                siparis.get("durum", "Beklemede"),
                siparis.get("uretim_asamasi", "Hazırlık")
            ]

            for sutun, deger in enumerate(degerler):

                hucre = QTableWidgetItem(str(deger))
                hucre.setTextAlignment(Qt.AlignCenter)

                tablo.setItem(satir, sutun, hucre)

        tablo.resizeColumnsToContents()

        self.ui.etiketListeBilgisi.setVisible(
            len(siparisler) == 0
        )

        if len(siparisler) == 0:

            self.ui.etiketListeBilgisi.setText(
                "Görüntülenecek sipariş bulunamadı."
            )

    def secim_degisti(self):

        satir = self.ui.tabloUretim.currentRow()

        if satir < 0:

            self.secili_siparis_no = None

            self.ui.etiketSeciliSiparisDeger.clear()
            self.ui.etiketMevcutAsamaDeger.clear()

            return

        hucre = self.ui.tabloUretim.item(satir, 0)

        if hucre is None:
            return

        siparis_no = hucre.text()

        siparis = next(
            (
                kayit for kayit in self.goruntulenen_siparisler
                if kayit.get("siparis_no") == siparis_no
            ),
            None
        )

        if siparis is None:
            return

        self.secili_siparis_no = siparis_no

        mevcut_asama = siparis.get(
            "uretim_asamasi",
            "Hazırlık"
        )

        self.ui.etiketSeciliSiparisDeger.setText(
            siparis_no
        )

        self.ui.etiketMevcutAsamaDeger.setText(
            mevcut_asama
        )

        yeni_sira = self.ui.secimYeniAsama.findText(
            mevcut_asama
        )

        if yeni_sira >= 0:

            self.ui.secimYeniAsama.setCurrentIndex(
                yeni_sira
            )

    def siparis_ara(self):

        aranan = (
            self.ui.girdiSiparisArama.text()
            .strip()
            .casefold()
        )

        sonuc = []

        for siparis in self.tum_siparisler:

            siparis_no = str(
                siparis.get("siparis_no", "")
            ).casefold()

            musteri = str(
                siparis.get("musteri_adi", "")
            ).casefold()

            if aranan in siparis_no or aranan in musteri:

                sonuc.append(siparis)

        self.tabloyu_guncelle(sonuc)

        self.ui.durumCubugu.showMessage(
            f"{len(sonuc)} sipariş bulundu."
        )

    def aramayi_temizle(self):

        self.ui.girdiSiparisArama.clear()

        self.tabloyu_guncelle(
            self.tum_siparisler
        )

        self.ui.durumCubugu.showMessage(
            "Arama temizlendi."
        )

    def siparis_alani_hesapla(self, siparis):

        toplam_alan = siparis.get("toplam_alan_m2")

        if toplam_alan is not None:

            alan = self.ondalik_deger(toplam_alan)

        else:

            uzunluk = self.ondalik_deger(
                siparis.get("uzunluk_cm", 0)
            )

            genislik = self.ondalik_deger(
                siparis.get("genislik_cm", 0)
            )

            adet = Decimal(
                str(siparis.get("adet", 1))
            )

            alan = (
                uzunluk * genislik * adet
            ) / Decimal("10000")

        alan = alan.quantize(
            Decimal("0.0001"),
            rounding=ROUND_HALF_UP
        )

        if alan <= 0:

            raise ValueError(
                "Siparişin toplam alanı geçersiz."
            )

        return alan

    def stok_dusumunu_yap(
        self,
        siparis_no,
        siparis,
        eski_asama,
        aciklama
    ):

        urun_kodu = siparis.get("urun_kodu")

        if not urun_kodu:

            raise ValueError(
                "Siparişe ait mermer ürün kodu bulunamadı."
            )

        toplam_alan = self.siparis_alani_hesapla(
            siparis
        )

        # Siparişin stok düşümünü sadece bir kez başlat.

        kilit = self.veritabani.siparisler.update_one(
            {
                "siparis_no": siparis_no,
                "uretim_asamasi": eski_asama,
                "stok_dusuldu": {"$ne": True},
                "stok_dusum_isleniyor": {"$ne": True}
            },
            {
                "$set": {
                    "stok_dusum_isleniyor": True
                }
            }
        )

        if kilit.matched_count == 0:

            raise ValueError(
                "Stok düşümü daha önce yapılmış veya başka bir işlem sürüyor."
            )

        stok_dusuldu_mu = False
        gecmis_kaydi_id = None

        try:

            mermer = self.veritabani.mermerler.find_one({
                "urun_kodu": urun_kodu
            })

            if mermer is None:

                raise ValueError(
                    "Siparişte kullanılan mermer stok kaydı bulunamadı."
                )

            mevcut_stok = self.ondalik_deger(
                mermer.get("stok_miktari", 0)
            )

            if mevcut_stok < toplam_alan:

                raise ValueError(
                    "Yetersiz stok!\n"
                    f"Mevcut stok: {mevcut_stok} m²\n"
                    f"Gereken miktar: {toplam_alan} m²"
                )

            # MongoDB üzerinde atomik stok düşümü.

            sonuc = self.veritabani.mermerler.update_one(
                {
                    "urun_kodu": urun_kodu,
                    "stok_miktari": {
                        "$gte": Decimal128(toplam_alan)
                    }
                },
                {
                    "$inc": {
                        "stok_miktari": Decimal128(-toplam_alan)
                    }
                }
            )

            if sonuc.matched_count == 0:

                raise ValueError(
                    "Stok miktarı başka bir işlem sırasında değişti. "
                    "Güncel stok miktarını kontrol edin."
                )

            stok_dusuldu_mu = True

            tarih = datetime.now()

            # Stok düşümü geçmişini oluştur.

            uretim = Uretim(
                siparis_no=siparis_no,
                onceki_asama=eski_asama,
                yeni_asama="Tamamlandı",
                aciklama=(
                    aciklama
                    + " "
                    + str(toplam_alan)
                    + " m² stoktan düşüldü."
                ),
                tarih=tarih
            )

            gecmis_sonuc = self.veritabani.uretimler.insert_one(
                uretim.belge_olustur()
            )

            gecmis_kaydi_id = gecmis_sonuc.inserted_id

            # Siparişi tamamlandı olarak işaretle.

            sonuc = self.veritabani.siparisler.update_one(
                {
                    "siparis_no": siparis_no,
                    "uretim_asamasi": eski_asama,
                    "stok_dusum_isleniyor": True,
                    "stok_dusuldu": {"$ne": True}
                },
                {
                    "$set": {
                        "uretim_asamasi": "Tamamlandı",
                        "durum": "Tamamlandı",
                        "stok_dusuldu": True,
                        "stok_dusulen_m2": Decimal128(toplam_alan),
                        "stok_dusum_tarihi": tarih,
                        "guncelleme_tarihi": tarih
                    },
                    "$unset": {
                        "stok_dusum_isleniyor": ""
                    }
                }
            )

            if sonuc.matched_count == 0:

                raise ValueError(
                    "Sipariş tamamlandı olarak kaydedilemedi."
                )

        except Exception:

            # Hata olursa stok miktarını eski hâline getir.

            try:

                if gecmis_kaydi_id is not None:

                    self.veritabani.uretimler.delete_one({
                        "_id": gecmis_kaydi_id
                    })

                if stok_dusuldu_mu:

                    self.veritabani.mermerler.update_one(
                        {"urun_kodu": urun_kodu},
                        {
                            "$inc": {
                                "stok_miktari": Decimal128(toplam_alan)
                            }
                        }
                    )

                self.veritabani.siparisler.update_one(
                    {"siparis_no": siparis_no},
                    {
                        "$unset": {
                            "stok_dusum_isleniyor": ""
                        }
                    }
                )

            except Exception:
                pass

            raise

        return toplam_alan

    def asamayi_guncelle(self):

        if not self.secili_siparis_no:

            QMessageBox.information(
                self,
                "Sipariş Seçilmedi",
                "Aşamasını güncellemek için tablodan bir sipariş seçin."
            )

            return

        siparis_no = self.secili_siparis_no

        siparis = self.veritabani.siparisler.find_one({
            "siparis_no": siparis_no
        })

        if siparis is None:

            QMessageBox.warning(
                self,
                "Sipariş Bulunamadı",
                "Seçilen sipariş bulunamadı."
            )

            return

        if siparis.get("stok_dusuldu", False):

            QMessageBox.information(
                self,
                "İşlem Tamamlandı",
                "Bu siparişin stok düşümü daha önce yapılmış."
            )

            return

        eski_asama = siparis.get(
            "uretim_asamasi",
            "Hazırlık"
        )

        yeni_asama = self.ui.secimYeniAsama.currentText()

        if yeni_asama not in self.URETIM_ASAMALARI:

            QMessageBox.warning(
                self,
                "Geçersiz Aşama",
                "Lütfen geçerli bir üretim aşaması seçin."
            )

            return

        if eski_asama == yeni_asama:

            QMessageBox.information(
                self,
                "Bilgi",
                "Sipariş zaten seçilen üretim aşamasında."
            )

            return

        # Artık aşamalar arasında sıra zorunluluğu yoktur.

        aciklama, onay = QInputDialog.getText(
            self,
            "Aşama Açıklaması",
            "Aşama değişikliği için açıklama girin:"
        )

        if not onay:
            return

        aciklama = aciklama.strip()

        if not aciklama:

            QMessageBox.warning(
                self,
                "Eksik Açıklama",
                "Açıklama alanı boş bırakılamaz."
            )

            return

        if yeni_asama == "Tamamlandı":

            yeni_durum = "Tamamlandı"

        elif yeni_asama == "Hazırlık":

            yeni_durum = "Beklemede"

        else:

            yeni_durum = "Üretimde"

        try:

            # Tamamlandı seçildiğinde stoktan düş.

            if yeni_asama == "Tamamlandı":

                alan = self.stok_dusumunu_yap(
                    siparis_no,
                    siparis,
                    eski_asama,
                    aciklama
                )

                mesaj = (
                    "Sipariş başarıyla tamamlandı.\n\n"
                    + str(alan)
                    + " m² stoktan düşüldü."
                )

            else:

                tarih = datetime.now()

                uretim = Uretim(
                    siparis_no=siparis_no,
                    onceki_asama=eski_asama,
                    yeni_asama=yeni_asama,
                    aciklama=aciklama,
                    tarih=tarih
                )

                gecmis = self.veritabani.uretimler.insert_one(
                    uretim.belge_olustur()
                )

                sonuc = self.veritabani.siparisler.update_one(
                    {
                        "siparis_no": siparis_no,
                        "uretim_asamasi": eski_asama,
                        "stok_dusuldu": {"$ne": True},
                        "stok_dusum_isleniyor": {"$ne": True}
                    },
                    {
                        "$set": {
                            "uretim_asamasi": yeni_asama,
                            "durum": yeni_durum,
                            "guncelleme_tarihi": tarih
                        }
                    }
                )

                if sonuc.matched_count == 0:

                    self.veritabani.uretimler.delete_one({
                        "_id": gecmis.inserted_id
                    })

                    raise ValueError(
                        "Sipariş başka bir işlem sırasında değişmiş. "
                        "Listeyi yenileyip tekrar deneyin."
                    )

                mesaj = (
                    "Üretim aşaması "
                    + yeni_asama
                    + " olarak güncellendi."
                )

            self.siparisleri_yukle()

            QMessageBox.information(
                self,
                "İşlem Başarılı",
                mesaj
            )

            self.ui.durumCubugu.showMessage(
                "Üretim işlemi başarıyla kaydedildi."
            )

        except Exception as hata:

            QMessageBox.warning(
                self,
                "İşlem Gerçekleştirilemedi",
                str(hata)
            )

            self.siparisleri_yukle()

    def asama_gecmisini_ac(self):

        if not self.secili_siparis_no:

            QMessageBox.information(
                self,
                "Sipariş Seçilmedi",
                "Geçmişini görüntülemek için tablodan bir sipariş seçin."
            )

            return

        pencere = AsamaGecmisiMain(
            self.secili_siparis_no,
            self.veritabani,
            self
        )

        pencere.exec_()


if __name__ == "__main__":

    uygulama = QApplication(sys.argv)

    pencere = UretimTakibiMain()
    pencere.show()

    sys.exit(uygulama.exec_())
