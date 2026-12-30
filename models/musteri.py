from datetime import datetime


class Musteri:

    def __init__(
        self,
        musteri_kodu,
        musteri_adi,
        telefon,
        olusturma_tarihi=None
    ):

        self.musteri_kodu = str(musteri_kodu or "").strip()
        self.musteri_adi = str(musteri_adi or "").strip()
        self.telefon = str(telefon or "").strip()

        if not self.musteri_kodu:
            raise ValueError("Müşteri kodu boş olamaz.")

        if not self.musteri_adi:
            raise ValueError("Müşteri adı boş olamaz.")

        if not self.telefon:
            raise ValueError("Telefon numarası boş olamaz.")

        self.olusturma_tarihi = (
            olusturma_tarihi
            if olusturma_tarihi is not None
            else datetime.now()
        )

    def belge_olustur(self):

        return {
            "musteri_kodu": self.musteri_kodu,
            "musteri_adi": self.musteri_adi,
            "telefon": self.telefon,
            "olusturma_tarihi": self.olusturma_tarihi
        }

    @classmethod
    def belgeden_olustur(cls, belge):

        return cls(
            belge.get("musteri_kodu", ""),
            belge.get("musteri_adi", ""),
            belge.get("telefon", ""),
            belge.get("olusturma_tarihi")
        )