from datetime import datetime


class Uretim:

    def __init__(
        self,
        siparis_no,
        onceki_asama,
        yeni_asama,
        aciklama,
        tarih=None
    ):

        self.siparis_no = str(siparis_no or "").strip()
        self.onceki_asama = str(onceki_asama or "").strip()
        self.yeni_asama = str(yeni_asama or "").strip()
        self.aciklama = str(aciklama or "").strip()

        if not self.siparis_no:
            raise ValueError("Sipariş numarası boş olamaz.")

        if not self.onceki_asama:
            raise ValueError("Önceki üretim aşaması boş olamaz.")

        if not self.yeni_asama:
            raise ValueError("Yeni üretim aşaması boş olamaz.")

        if not self.aciklama:
            raise ValueError("Aşama açıklaması boş olamaz.")

        self.tarih = (
            tarih
            if tarih is not None
            else datetime.now()
        )

    def belge_olustur(self):

        return {
            "siparis_no": self.siparis_no,
            "onceki_asama": self.onceki_asama,
            "yeni_asama": self.yeni_asama,
            "aciklama": self.aciklama,
            "tarih": self.tarih
        }

    @classmethod
    def belgeden_olustur(cls, belge):

        return cls(
            belge.get("siparis_no", ""),
            belge.get("onceki_asama", ""),
            belge.get("yeni_asama", ""),
            belge.get("aciklama", ""),
            belge.get("tarih")
        )