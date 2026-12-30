from pymongo import MongoClient
from pymongo.errors import PyMongoError


class VeritabaniYoneticisi:

    def __init__(self):

        self.baglanti = None

        try:
            self.baglanti = MongoClient(
                "mongodb://127.0.0.1:27017/",
                serverSelectionTimeoutMS=3000
            )

            if not self.baglantiyi_kontrol_et():
                raise ConnectionError(
                    "MongoDB bağlantısı kurulamadı."
                )

        except ConnectionError:
            if self.baglanti is not None:
                self.baglanti.close()

            raise

        except PyMongoError as hata:
            if self.baglanti is not None:
                self.baglanti.close()

            raise ConnectionError(
                "MongoDB sunucusuna bağlanılamadı. "
                "MongoDB Server'ın çalıştığını kontrol edin."
            ) from hata

        self.veritabani = self.baglanti["mermer_stok_takip"]

        self.mermerler = self.veritabani["mermer_stok"]
        self.musteriler = self.veritabani["musteriler"]
        self.siparisler = self.veritabani["siparisler"]
        self.uretimler = self.veritabani["uretimler"]

    def baglantiyi_kontrol_et(self):

        try:
            sonuc = self.baglanti.admin.command("ping")

            return sonuc.get("ok") == 1.0

        except PyMongoError as hata:
            raise ConnectionError(
                "MongoDB bağlantısı kontrol edilemedi."
            ) from hata

    def baglantiyi_kapat(self):

        if self.baglanti is not None:
            self.baglanti.close()