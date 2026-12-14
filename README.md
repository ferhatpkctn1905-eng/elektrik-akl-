# Elektrik AKLI

Elektrik Tüketim Alışkanlığı Analiz Sistemi

## Amaç
Elektrikli cihazların gücü, günlük kullanım süresi, çalışma oranı ve bekleme
tüketiminden tahmini enerji tüketimini hesaplamak; kademeli tarife ile aylık
maliyet tahmini yapmak, tasarruf simülasyonu ve kural tabanlı öneriler sunmak.

## Özellikler
- Cihaz ekleme, listeleme, düzenleme ve silme (boş veya yinelenen ad engellenir)
- Çalışma oranı (%1-100) ve bekleme tüketimi (Watt) desteği
- Günlük/aylık tüketim analizi, yüzdelik sıralama ve en çok tüketen cihaz
- Tek fiyatlı veya kademeli tarife ile aylık fatura tahmini
- Tasarruf simülasyonu: "Günde 1 saat azaltırsam?" sorusuna kWh ve TL cevabı
- Kural tabanlı tasarruf önerileri
- CSV ile kalıcı kayıt (eski üç sütunlu CSV dosyalarıyla uyumlu)
- TXT rapor kaydetme (`raporlar/` klasörü)

## Gereksinimler
- Python 3.9 veya üzeri
- Harici Python kütüphanesi gerekmez.

## Çalıştırma
Proje klasöründe terminal açın ve şu komutu çalıştırın:

```bash
python main.py
```

### Menü
1. Yeni cihaz ekle
2. Cihazları listele
3. Cihazı düzenle
4. Cihazı sil
5. Tüketim analizi
6. Tahmini fatura hesapla
7. Tasarruf simülasyonu
8. Tasarruf önerilerini göster
9. Raporu dosyaya kaydet
0. Çıkış

## Hesaplama
- Aktif tüketim (kWh/gün) = Watt × günlük saat × çalışma oranı ÷ 1000
- Bekleme tüketimi (kWh/gün) = bekleme Watt × (24 − günlük saat) ÷ 1000
- Günlük tüketim = aktif tüketim + bekleme tüketimi
- Aylık tüketim = günlük tüketim × 30
- Kademeli fatura: kademe sınırına kadar ilk fiyat, aşan kısım üst fiyat ile çarpılır.
- Tasarruf simülasyonu, azalan aktif süreyle birlikte artan bekleme süresini de hesaba katar.

## Veri
Cihaz kayıtları `data/cihazlar.csv` dosyasında şu sütunlarla saklanır:
`ad, watt, gunluk_saat, calisma_orani, bekleme_watt`.
Eski `ad, watt, gunluk_saat` biçimindeki dosyalar da yüklenebilir; eksik
alanlar için çalışma oranı 1.0, bekleme tüketimi 0.0 kabul edilir.

## Sınırlar
Hesaplamalar girilen değerlere göre tahminidir. Gerçek tüketim ve fatura;
cihazın çalışma döngüsüne, tarife yapısına, vergilere ve diğer bedellere göre
farklılık gösterebilir.

## Kontrol
Menüdeki işlemlerin ve veri katmanının çalıştığını otomatik denemek için:

```bash
python kontrol.py
```

Bu script gerçek `data/cihazlar.csv` dosyasına dokunmaz; geçici dosya ve
klasör kullanır.
