from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from bson.decimal128 import Decimal128


class Siparis:

    def __init__(
        self,
        siparis_no,
        musteri_kodu,
        musteri_adi,
        urun_kodu,
        urun_adi,
        urun_turu,
        uzunluk_cm,
        genislik_cm,
        adet,
        birim_fiyat,
        durum="Beklemede",
        olusturma_tarihi=None
    ):

        self.siparis_no = str(siparis_no).strip()
        self.musteri_kodu = str(musteri_kodu).strip()
        self.musteri_adi = str(musteri_adi).strip()

        self.urun_kodu = str(urun_kodu).strip()
        self.urun_adi = str(urun_adi).strip()
        self.urun_turu = str(urun_turu).strip()

        self.uzunluk_cm = self.ondalik_yap(uzunluk_cm)
        self.genislik_cm = self.ondalik_yap(genislik_cm)
        self.birim_fiyat = self.ondalik_yap(birim_fiyat)

        try:

            adet_degeri = Decimal(
                str(adet).strip().replace(",", ".")
            )

            if (
                not adet_degeri.is_finite()
                or adet_degeri <= 0
                or adet_degeri != adet_degeri.to_integral_value()
            ):
                raise ValueError

            self.adet = int(adet_degeri)

        except (InvalidOperation, ValueError, TypeError):

            raise ValueError(
                "Sipariş adedi pozitif bir tam sayı olmalıdır."
            )

        self.durum = durum

        self.olusturma_tarihi = (
            olusturma_tarihi
            if olusturma_tarihi is not None
            else datetime.now()
        )

        if self.uzunluk_cm <= 0 or self.genislik_cm <= 0:

            raise ValueError(
                "Uzunluk ve genişlik sıfırdan büyük olmalıdır."
            )

        if self.birim_fiyat < 0:

            raise ValueError(
                "Birim fiyat negatif olamaz."
            )

    @staticmethod
    def ondalik_yap(deger):

        try:

            if isinstance(deger, Decimal128):
                sayi = deger.to_decimal()

            else:
                sayi = Decimal(
                    str(deger).strip().replace(",", ".")
                )

        except (InvalidOperation, ValueError, TypeError):

            raise ValueError(
                "Ölçü ve fiyat bilgileri geçerli olmalıdır."
            )

        if not sayi.is_finite():

            raise ValueError(
                "Ölçü ve fiyat bilgileri geçerli olmalıdır."
            )

        return sayi

    def alan_hesapla(self):

        alan = (
            self.uzunluk_cm * self.genislik_cm
        ) / Decimal("10000")

        return alan.quantize(
            Decimal("0.0001"),
            rounding=ROUND_HALF_UP
        )

    def toplam_alan_hesapla(self):

        toplam_alan = (
            self.uzunluk_cm
            * self.genislik_cm
            * Decimal(self.adet)
        ) / Decimal("10000")

        return toplam_alan.quantize(
            Decimal("0.0001"),
            rounding=ROUND_HALF_UP
        )

    def tutar_hesapla(self):

        tutar = (
            self.toplam_alan_hesapla()
            * self.birim_fiyat
        )

        return tutar.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    def belge_olustur(self):

        return {
            "siparis_no": self.siparis_no,
            "musteri_kodu": self.musteri_kodu,
            "musteri_adi": self.musteri_adi,
            "urun_kodu": self.urun_kodu,
            "urun_adi": self.urun_adi,
            "urun_turu": self.urun_turu,
            "uzunluk_cm": Decimal128(self.uzunluk_cm),
            "genislik_cm": Decimal128(self.genislik_cm),
            "alan_m2": Decimal128(self.alan_hesapla()),
            "toplam_alan_m2": Decimal128(
                self.toplam_alan_hesapla()
            ),
            "adet": self.adet,
            "birim_fiyat": Decimal128(self.birim_fiyat),
            "tahmini_tutar": Decimal128(
                self.tutar_hesapla()
            ),
            "durum": self.durum,
            "olusturma_tarihi": self.olusturma_tarihi,
            "guncelleme_tarihi": datetime.now()
        }