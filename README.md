# Mermer Stok, Sipariş ve Üretim Takip Sistemi

## 1. Projenin Amacı

Bu proje, mermer işletmelerinde stok, müşteri, sipariş ve üretim süreçlerinin tek bir masaüstü uygulaması üzerinden yönetilmesini sağlamak amacıyla geliştirilmiştir.

Proje, Dumlupınar Üniversitesi Yazılım Mühendisliği Görsel Programlama dersi kapsamında PyQt5 ve MongoDB kullanılarak geliştirilmiştir.

## 2. Kullanılan Teknolojiler

- Python 3.14
- PyQt5
- Qt Designer
- MongoDB
- PyMongo
- Visual Studio Code

## 3. Proje Ekranları ve Temel Özellikleri

### Ana Sayfa

- Toplam mermer türü sayısını görüntüleme
- Kritik stoktaki ürünleri takip etme
- Bekleyen siparişleri görüntüleme
- Son işlemleri listeleme
- Stok ve sipariş grafiklerini görüntüleme

### Stok ve Depo

- Mermer ürünü ekleme, güncelleme ve silme
- Ürün arama ve filtreleme
- Stok miktarını takip etme
- Kritik stok seviyesini kontrol etme
- Depo konumunu kaydetme

### Müşteri ve Sipariş

- Müşteri kaydı oluşturma
- Yeni sipariş oluşturma
- Sipariş bilgilerini güncelleme ve silme
- Sipariş arama
- Sipariş alanını m² cinsinden hesaplama
- Tahmini sipariş tutarını otomatik hesaplama

### Üretim Takibi

- Siparişlerin üretim aşamalarını görüntüleme
- Üretim aşamasını güncelleme
- Siparişin aşama geçmişini görüntüleme
- Sipariş tamamlandığında kullanılan toplam m² miktarını stoktan düşme
- Aynı sipariş için stok düşümünün tekrar yapılmasını engelleme

### Aşama Geçmişi

- Seçilen siparişin üretim geçmişini görüntüleme
- Önceki ve yeni aşama bilgilerini listeleme
- İşlem tarihlerini ve açıklamaları görüntüleme

## 4. Veritabanı Kurulumu ve Örnek Veri Bilgisi

Proje MongoDB veritabanı kullanmaktadır.

Veritabanı adı:

`mermer_stok_takip`

Kullanılan koleksiyonlar:

- `mermer_stok`
- `musteriler`
- `siparisler`
- `uretimler`

### Veritabanı Bağlantısı

Uygulama yerel MongoDB sunucusuna aşağıdaki bağlantı adresi üzerinden bağlanır:

`mongodb://127.0.0.1:27017/`

MongoDB Server bilgisayarda kurulu ve çalışır durumda olmalıdır.

Veritabanı bağlantısı `database.py` dosyası üzerinden yönetilmektedir. Veritabanı ve koleksiyonlar MongoDB üzerinde ilk kayıt işlemleriyle oluşturulur.

### Örnek Veri Bilgisi

Uygulama içerisinde önceden tanımlanmış sahte müşteri, ürün veya sipariş kayıtları bulunmamaktadır.

Stok, müşteri ve sipariş kayıtları uygulama ekranları üzerinden kullanıcı tarafından oluşturulur. Üretim hareketleri, siparişlerin üretim aşamaları güncellendikçe kaydedilir.

## 5. Kurulum ve Çalıştırma

### Gereksinimler

- Python 3.14
- MongoDB Server
- Proje kaynak kodları

### Kurulum Adımları

1. Proje klasörü bilgisayara alınır.
2. MongoDB Server kurulur ve çalıştırılır.
3. Terminal proje klasöründe açılır.
4. Sanal ortam oluşturulur:

```bash
python -m venv .venv
```

5. Sanal ortam etkinleştirilir:

```powershell
.venv\Scripts\Activate.ps1
```

6. Gerekli Python kütüphaneleri yüklenir:

```bash
pip install -r requirements.txt
```

7. Uygulama başlatılır:

```bash
python main.py
```

### Qt Designer Dosyaları

Projenin arayüzleri Qt Designer kullanılarak hazırlanmıştır.

`.ui` dosyaları `screens` klasöründe bulunmaktadır. Bu dosyaların Python'a dönüştürülmüş halleri de aynı klasörde yer almaktadır.

Bir arayüz dosyasında değişiklik yapıldığında ilgili Python dosyası yeniden oluşturulmalıdır.

Örnek dönüştürme komutu:

```bash
pyuic5 screens/ana_sayfa.ui -o screens/ana_sayfa.py
```

## 6. Teslim İçeriği

Proje tesliminde aşağıdaki dosyalar bulunmaktadır:

- Çalışır durumdaki Python kaynak kodları
- Qt Designer ile hazırlanmış `.ui` arayüz dosyaları
- Arayüzlerin Python dosyalarına dönüştürülmüş halleri
- MongoDB bağlantı ve veri yönetimi dosyaları
- Gerekli Python kütüphanelerini içeren `requirements.txt`
- Kurulum ve kullanım bilgilerini içeren `README.md`

## 7. Geliştirici

**Burak Ceylan**

Dumlupınar Üniversitesi  
Yazılım Mühendisliği