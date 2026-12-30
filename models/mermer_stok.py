from decimal import Decimal, InvalidOperation
from bson.decimal128 import Decimal128


class MermerStok:

    def __init__(
        self,
        urun_kodu,
        mermer_adi,
        urun_turu,
        renk,
        kalinlik,
        olcu,
        stok_miktari,
        kritik_stok,
        birim_fiyat,
        depo_konumu
    ):

        self.urun_kodu = str(urun_kodu).strip()
        self.mermer_adi = str(mermer_adi).strip()
        self.urun_turu = str(urun_turu).strip()

        self.renk = str(renk or "").strip()
        self.kalinlik = str(kalinlik or "").strip()
        self.olcu = str(olcu or "").strip()
        self.depo_konumu = str(depo_konumu or "").strip()

        if not self.urun_kodu or not self.mermer_adi or not self.urun_turu:
            raise ValueError(
                "Ürün kodu, mermer adı ve ürün türü zorunludur."
            )

        self.stok_miktari = self.ondalik_yap(stok_miktari)
        self.kritik_stok = self.ondalik_yap(kritik_stok)
        self.birim_fiyat = self.ondalik_yap(birim_fiyat)

        if (
            self.stok_miktari < 0
            or self.kritik_stok < 0
            or self.birim_fiyat < 0
        ):
            raise ValueError(
                "Stok ve fiyat bilgileri negatif olamaz."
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
                "Sayısal alanlara geçerli değerler girilmelidir."
            )

        if not sayi.is_finite():

            raise ValueError(
                "Sayısal alanlara geçerli değerler girilmelidir."
            )

        return sayi

    def belge_olustur(self):

        return {
            "urun_kodu": self.urun_kodu,
            "mermer_adi": self.mermer_adi,
            "urun_turu": self.urun_turu,
            "renk": self.renk,
            "kalinlik": self.kalinlik,
            "olcu": self.olcu,
            "stok_miktari": Decimal128(self.stok_miktari),
            "kritik_stok": Decimal128(self.kritik_stok),
            "birim_fiyat": Decimal128(self.birim_fiyat),
            "depo_konumu": self.depo_konumu
        }

    @classmethod
    def belgeden_olustur(cls, belge):

        return cls(
            belge.get("urun_kodu", ""),
            belge.get("mermer_adi", ""),
            belge.get("urun_turu", ""),
            belge.get("renk", ""),
            belge.get("kalinlik", ""),
            belge.get("olcu", ""),
            belge.get("stok_miktari", 0),
            belge.get("kritik_stok", 0),
            belge.get("birim_fiyat", 0),
            belge.get("depo_konumu", "")
        )