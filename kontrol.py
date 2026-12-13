"""Menüdeki 9 işlemin ve veri katmanının çalışıp çalışmadığını otomatik kontrol eder.

Gerçek data/cihazlar.csv dosyasına dokunmaz; geçici dosya ve klasör kullanır.
Çalıştırma:  python kontrol.py
"""

import builtins
import contextlib
import io
import math
import sys
import tempfile
from pathlib import Path

import hesaplama
import main
import rapor
import veri_islemleri
from cihaz import Cihaz

GECICI = Path(tempfile.mkdtemp())


def calistir(girdiler, hata_turu=EOFError):
    """main() fonksiyonunu verilen girdilerle çalıştırır, ekran çıktısını döndürür."""
    # Her senaryo boş ve geçici bir CSV ile başlar; raporlar geçici klasöre yazılır.
    veri_islemleri.DOSYA_YOLU = GECICI / "cihazlar.csv"
    rapor.RAPOR_KLASORU = GECICI / "raporlar"
    if veri_islemleri.DOSYA_YOLU.exists():
        veri_islemleri.DOSYA_YOLU.unlink()

    kuyruk = iter(girdiler)
    cikti = io.StringIO()

    def sahte_input(mesaj=""):
        cikti.write(mesaj)
        try:
            yanit = next(kuyruk)
        except StopIteration:
            raise hata_turu
        cikti.write(yanit + "\n")
        return yanit

    eski_input = builtins.input
    builtins.input = sahte_input
    try:
        with contextlib.redirect_stdout(cikti):
            main.main()
    finally:
        builtins.input = eski_input
    return cikti.getvalue()


def kontrol_et(basarisiz, aciklama, kosul):
    print(f"  [{'OK' if kosul else 'HATA'}] {aciklama}")
    if not kosul:
        basarisiz.append(aciklama)


def yakin(a, b, tolerans=1e-9):
    """İki ondalıklı sayının tolerans içinde eşit olup olmadığını döndürür."""
    return math.isclose(a, b, rel_tol=0, abs_tol=tolerans)


def senaryo_1(basarisiz):
    print("Senaryo 1: 9 menü işlemi birlikte")
    cikti = calistir([
        "1", "Buzdolabı", "150", "24", "35", "", "",   # ekle (oran %35, bekleme 0)
        "1", "Klima", "1200", "6", "100", "", "",      # ekle (oran %100, bekleme 0)
        "2", "",                                       # listele
        "5", "",                                       # tüketim analizi
        "6", "e", "240", "2,5", "3", "",               # kademeli fatura
        "7", "2", "1", "2,5", "",                      # Klima için 1 saat azaltma
        "8", "",                                       # öneriler
        "9", "",                                       # raporu kaydet
        "3", "1", "", "100", "", "", "", "",           # Buzdolabı'nın gücünü 100 W yap
        "2", "",                                       # güncellenmiş listeyi gör
        "4", "2", "",                                  # Klima'yı sil
        "2", "",                                       # silme sonrası liste
        "0",
    ])
    kontrol_et(basarisiz, "1: iki cihaz eklendi",
               "Klima başarıyla eklendi" in cikti
               and "Buzdolabı başarıyla eklendi" in cikti)
    kontrol_et(basarisiz, "2: liste biçimi doğru",
               "1. Buzdolabı | 150 W | 24 saat/gün | çalışma oranı %35" in cikti)
    kontrol_et(basarisiz, "5: günlük toplam 8.46 kWh",
               "Günlük toplam: 8.46 kWh" in cikti)
    kontrol_et(basarisiz, "5: aylık toplam 253.80 kWh ve sıralama",
               "30 günlük toplam: 253.80 kWh" in cikti
               and "1. Klima: 216.00 kWh/ay (%85.1)" in cikti
               and "2. Buzdolabı: 37.80 kWh/ay (%14.9)" in cikti)
    kontrol_et(basarisiz, "5: en çok tüketen cihaz",
               "En çok tüketen cihaz: Klima (216.00 kWh/ay)" in cikti)
    kontrol_et(basarisiz, "6: kademeli tarife ilk kademe",
               "İlk kademe (240 kWh sınırı): 240.00 kWh x 2.50 TL = 600.00 TL" in cikti)
    kontrol_et(basarisiz, "6: kademeli tarife üst kademe",
               "Üst kademe: 13.80 kWh x 3.00 TL = 41.40 TL" in cikti)
    kontrol_et(basarisiz, "6: kademeli toplam fatura 641.40 TL",
               "Tahmini aylık fatura: 641.40 TL" in cikti)
    kontrol_et(basarisiz, "7: simülasyon günlük tüketimi",
               "Günlük tüketim: 7.200 kWh -> 6.000 kWh" in cikti)
    kontrol_et(basarisiz, "7: simülasyon aylık tasarrufu",
               "Aylık tasarruf: 36.00 kWh" in cikti
               and "Aylık parasal tasarruf: 90.00 TL" in cikti)
    kontrol_et(basarisiz, "8: öneriler görünüyor",
               "--- TASARRUF ÖNERİLERİ ---" in cikti
               and "En yüksek tahmini tüketim Klima" in cikti)
    rapor_dosyalari = sorted((GECICI / "raporlar").glob("rapor_*.txt"))
    rapor_icerigi = rapor_dosyalari[0].read_text(encoding="utf-8") if rapor_dosyalari else ""
    kontrol_et(basarisiz, "9: rapor dosyası oluşturuldu",
               len(rapor_dosyalari) == 1 and "Rapor kaydedildi:" in cikti)
    kontrol_et(basarisiz, "9: rapor içeriği doğru",
               "ELEKTRİK AKLI - TÜKETİM VE TASARRUF RAPORU" in rapor_icerigi
               and "Klima" in rapor_icerigi
               and "TASARRUF ÖNERİLERİ" in rapor_icerigi)
    kontrol_et(basarisiz, "3: cihaz düzenlendi",
               "Buzdolabı güncellendi." in cikti
               and "1. Buzdolabı | 100 W | 24 saat/gün | çalışma oranı %35" in cikti)
    kontrol_et(basarisiz, "4: cihaz silindi",
               "Klima silindi." in cikti
               and "Klima |" not in cikti.split("Klima silindi.")[-1])


def senaryo_2(basarisiz):
    print("\nSenaryo 2: nan ve aralık dışı girdiler reddedilmeli")
    cikti = calistir([
        "1", "Hayalet", "nan", "100", "25", "6", "0", "150", "35", "-1", "", "",
        "2", "", "0",
    ])
    kontrol_et(basarisiz, "nan reddedildi", "Lütfen geçerli bir sayı girin." in cikti)
    kontrol_et(basarisiz, "25 saat reddedildi", "Değer en fazla 24 olmalı." in cikti)
    kontrol_et(basarisiz, "%0 ve %150 oran reddedildi",
               "Değer en az 1 olmalı." in cikti and "Değer en fazla 100 olmalı." in cikti)
    kontrol_et(basarisiz, "negatif bekleme reddedildi", "Değer en az 0 olmalı." in cikti)
    kontrol_et(basarisiz, "geçerli değerlerle cihaz eklendi",
               "Hayalet | 100 W | 6 saat/gün | çalışma oranı %35" in cikti)
    kontrol_et(basarisiz, "listede 'nan W' yok", "nan W" not in cikti)


def senaryo_3(basarisiz):
    print("\nSenaryo 3: boş veya yinelenen cihaz adı engellenmeli")
    cikti = calistir([
        "1", "Buzdolabı", "150", "24", "35", "", "",
        "1", "", "buzdolabı", "Klima", "1200", "6", "100", "", "",
        "2", "", "0",
    ])
    kontrol_et(basarisiz, "boş ad reddedildi", "Cihaz adı boş olamaz." in cikti)
    kontrol_et(basarisiz, "yinelenen ad reddedildi (büyük/küçük harf duyarsız)",
               "Bu adda bir cihaz zaten var." in cikti)
    kontrol_et(basarisiz, "geçerli adla cihaz eklendi",
               "Klima başarıyla eklendi" in cikti
               and "1. Buzdolabı | 150 W" in cikti
               and "2. Klima | 1200 W" in cikti)


def senaryo_4(basarisiz):
    print("\nSenaryo 4: ondalıklı sıra numarasıyla silme yapılmamalı")
    cikti = calistir([
        "1", "Birinci", "100", "1", "100", "", "",
        "1", "İkinci", "200", "2", "100", "", "",
        "4", "1.5", "",
        "2", "", "0",
    ])
    kontrol_et(basarisiz, "tam sayı uyarısı verildi", "tam sayı" in cikti)
    kontrol_et(basarisiz, "hiçbir cihaz silinmedi",
               "silindi." not in cikti
               and "2. İkinci | 200 W" in cikti.split("tam sayı")[-1])


def senaryo_5(basarisiz):
    print("\nSenaryo 5: buzdolabına 'süreyi azaltın' önerisi verilmemeli")
    cikti = calistir(["1", "Buzdolabı", "150", "24", "35", "", "", "8", "", "0"])
    kontrol_et(basarisiz, "mantıksız süre önerisi yok",
               "ihtiyaç duyduğunuz kadar" not in cikti)
    kontrol_et(basarisiz, "en yüksek tüketici önerisi var",
               "En yüksek tahmini tüketim Buzdolabı" in cikti)


def senaryo_6(basarisiz):
    print("\nSenaryo 6: hesaplama fonksiyonları")
    buzdolabi = Cihaz("Buzdolabı", 150, 24, 0.35, 0)
    kontrol_et(basarisiz, "buzdolabı aktif tüketimi 1.26 kWh/gün",
               yakin(buzdolabi.aktif_tuketim(), 1.26))
    kontrol_et(basarisiz, "buzdolabı aylık tüketimi 37.8 kWh",
               yakin(buzdolabi.aylik_tuketim(), 37.8))

    televizyon = Cihaz("TV", 100, 4, 0.5, 10)
    kontrol_et(basarisiz, "aktif ve bekleme tüketimi ayrı hesaplanıyor",
               yakin(televizyon.aktif_tuketim(), 0.2)
               and yakin(televizyon.bekleme_tuketim(), 0.2)
               and yakin(televizyon.gunluk_tuketim(), 0.4)
               and yakin(televizyon.aylik_tuketim(), 12.0))
    kontrol_et(basarisiz, "aylık maliyet",
               yakin(televizyon.aylik_maliyet(2.5), 30.0))

    klima = Cihaz("Klima", 1200, 6, 1.0, 0)
    sonuc = hesaplama.tasarruf_simulasyonu(klima, 1, 2.5)
    kontrol_et(basarisiz, "simülasyon Klima için 36 kWh / 90 TL",
               yakin(sonuc["aylik_fark"], 36.0)
               and yakin(sonuc["aylik_tasarruf"], 90.0))

    sonuc = hesaplama.tasarruf_simulasyonu(televizyon, 2, 2.0)
    kontrol_et(basarisiz, "simülasyon bekleme tüketimini de hesaba katıyor",
               yakin(sonuc["yeni_gunluk"], 0.32)
               and yakin(sonuc["aylik_fark"], 2.4)
               and yakin(sonuc["aylik_tasarruf"], 4.8))

    kontrol_et(basarisiz, "kademeli_fatura sınır altı",
               yakin(hesaplama.kademeli_fatura(100, 240, 2.5, 3.0)["toplam"], 250.0))
    kontrol_et(basarisiz, "kademeli_fatura sınır üstü",
               yakin(hesaplama.kademeli_fatura(253.8, 240, 2.5, 3.0)["toplam"], 641.4))
    kontrol_et(basarisiz, "tahmini_fatura tek fiyat",
               yakin(hesaplama.tahmini_fatura([Cihaz("A", 1000, 10)], 2.0), 600.0))
    kontrol_et(basarisiz, "tahmini_fatura kademeli",
               yakin(hesaplama.tahmini_fatura([klima, buzdolabi], 2.5, 240, 3.0), 641.4))
    kontrol_et(basarisiz, "boş listede en çok tüketen None",
               hesaplama.en_cok_tuketen([]) is None
               and hesaplama.tuketim_siralamasi([]) == [])


def senaryo_7(basarisiz):
    print("\nSenaryo 7: bozuk ve eski biçim CSV dayanıklılığı")
    bozuk_yol = GECICI / "bozuk.csv"
    bozuk_yol.write_text(
        "ad,watt,gunluk_saat,calisma_orani,bekleme_watt\n"
        "Sağlam,100,4,0.5,10\n"
        "NegatifWatt,-5,2,1,0\n"
        "NanWatt,nan,2,1,0\n"
        "SonsuzWatt,inf,2,1,0\n"
        "UzunSaat,100,30,1,0\n"
        "KotuOran,100,5,0,0\n"
        "BuyukOran,100,5,1.5,0\n"
        "BosAd,,3,1,0\n"
        "NegatifBekleme,100,5,1,-2\n"
        "Eksik,100\n",
        encoding="utf-8",
    )
    veri_islemleri.DOSYA_YOLU = bozuk_yol
    cihazlar = veri_islemleri.cihazlari_yukle()
    kontrol_et(basarisiz, "yalnızca geçerli satır yüklendi",
               len(cihazlar) == 1 and cihazlar[0].ad == "Sağlam"
               and yakin(cihazlar[0].gunluk_tuketim(), 0.4))

    eski_yol = GECICI / "eski.csv"
    eski_yol.write_text("ad,watt,gunluk_saat\nEski Cihaz,200,5\n", encoding="utf-8")
    veri_islemleri.DOSYA_YOLU = eski_yol
    cihazlar = veri_islemleri.cihazlari_yukle()
    kontrol_et(basarisiz, "eski üç sütunlu CSV varsayılanlarla yüklendi",
               len(cihazlar) == 1 and cihazlar[0].ad == "Eski Cihaz"
               and yakin(cihazlar[0].calisma_orani, 1.0)
               and yakin(cihazlar[0].bekleme_watt, 0.0)
               and yakin(cihazlar[0].aylik_tuketim(), 30.0))

    veri_islemleri.DOSYA_YOLU = GECICI / "olmayan.csv"
    kontrol_et(basarisiz, "dosya yoksa boş liste",
               veri_islemleri.cihazlari_yukle() == [])

    kayit_yolu = GECICI / "kayit.csv"
    veri_islemleri.DOSYA_YOLU = kayit_yolu
    veri_islemleri.cihazlari_kaydet([Cihaz("Test", 50, 2, 0.5, 3)])
    veri_islemleri.DOSYA_YOLU = GECICI / "olmayan.csv"
    veri_islemleri.DOSYA_YOLU = kayit_yolu
    geri = veri_islemleri.cihazlari_yukle()
    kontrol_et(basarisiz, "kaydet-yükle turu tüm alanları koruyor",
               len(geri) == 1 and yakin(geri[0].calisma_orani, 0.5)
               and yakin(geri[0].bekleme_watt, 3.0))


def senaryo_8(basarisiz):
    print("\nSenaryo 8: Ctrl+C / EOF düzgün kapanış")
    cikti = calistir([])
    kontrol_et(basarisiz, "EOF ile düzgün kapanış",
               "Program kapatılıyor. Görüşmek üzere!" in cikti)
    cikti = calistir([], KeyboardInterrupt)
    kontrol_et(basarisiz, "Ctrl+C (KeyboardInterrupt) ile düzgün kapanış",
               "Program kapatılıyor. Görüşmek üzere!" in cikti)


def main_kontrol():
    print(f"Test edilen main.py: {Path(main.__file__).resolve()}\n")
    basarisiz = []
    senaryo_1(basarisiz)
    senaryo_2(basarisiz)
    senaryo_3(basarisiz)
    senaryo_4(basarisiz)
    senaryo_5(basarisiz)
    senaryo_6(basarisiz)
    senaryo_7(basarisiz)
    senaryo_8(basarisiz)

    print()
    if basarisiz:
        print(f"{len(basarisiz)} kontrol BAŞARISIZ.")
        sys.exit(1)
    print("Tüm kontroller başarılı.")


if __name__ == "__main__":
    main_kontrol()
