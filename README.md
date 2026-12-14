# Elektrik AKLI

Elektrik Tüketim Alışkanlığı Analiz Sistemi

## Amaç
Elektrikli cihazların güç ve günlük kullanım süresinden tahmini enerji tüketimi hesaplamak, aylık maliyet tahmini yapmak ve basit tasarruf önerileri sunmak.

## Gereksinimler
- Python 3.9 veya üzeri
- Harici Python kütüphanesi gerekmez.

## Çalıştırma
Proje klasöründe terminal açın ve şu komutu çalıştırın:

```bash
python main.py
```

## Hesaplama
- Günlük tüketim (kWh) = Watt × günlük saat / 1000
- Aylık tüketim = günlük tüketim × 30
- Tahmini enerji bedeli = aylık tüketim × kullanıcının girdiği TL/kWh fiyatı

## Veri
Cihaz kayıtları `data/cihazlar.csv` dosyasında saklanır.

## Sınırlar
Hesaplamalar cihazın girilen nominal gücünün belirtilen süre boyunca sabit kullanıldığı varsayımına dayanır. Gerçek tüketim ve fatura; cihazın çalışma döngüsüne, tarife yapısına, vergilere ve diğer bedellere göre farklı olabilir.

## Kontrol
Menüdeki işlemlerin çalıştığını otomatik denemek için:

```bash
python kontrol.py
```

Bu script gerçek `data/cihazlar.csv` dosyasına dokunmaz, geçici bir dosya kullanır.
