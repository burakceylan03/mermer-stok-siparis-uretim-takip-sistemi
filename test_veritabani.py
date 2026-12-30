from database import VeritabaniYoneticisi


veritabani = VeritabaniYoneticisi()

if veritabani.baglantiyi_kontrol_et():
    print("MongoDB bağlantısı başarılı.")
    print("Veritabanı: mermer_stok_takip")

veritabani.baglantiyi_kapat()