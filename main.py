"""Elektrik AKLI uygulamasının başlangıç noktası."""

import math

from cihaz import Cihaz
from veri_islemleri import cihazlari_yukle, cihazlari_kaydet
from hesaplama import (
    toplam_gunluk_tuketim,
    toplam_aylik_tuketim,
    en_cok_tuketen,
    tahmini_fatura
)
from oneriler import tasarruf_onerileri


def sayi_al(mesaj, minimum=None, maksimum=None):
    """Kullanıcıdan geçerli (sonlu) bir sayı alır."""
    while True:
        try:
            deger = float(input(mesaj).replace(",", "."))
        except ValueError:
            print("Lütfen geçerli bir sayı girin.")
            continue

        # "nan" ve "inf" float() için geçerlidir ama gerçek bir değer değildir.
        if not math.isfinite(deger):
            print("Lütfen geçerli bir sayı girin.")
            continue
        if minimum is not None and deger < minimum:
            print(f"Değer en az {minimum} olmalı.")
            continue
        if maksimum is not None and deger > maksimum:
            print(f"Değer en fazla {maksimum} olmalı.")
            continue
        return deger


def cihaz_ekle(cihazlar):
    """Yeni cihaz bilgilerini alır ve listeye ekler."""
    ad = input("Cihaz adı: ").strip()
    if not ad:
        print("Cihaz adı boş olamaz.")
        return

    watt = sayi_al("Cihaz gücü (Watt): ", minimum=0.01)
    saat = sayi_al("Günlük kullanım süresi (0-24 saat): ", 0, 24)

    cihazlar.append(Cihaz(ad, watt, saat))
    if cihazlari_kaydet(cihazlar):
        print(f"{ad} başarıyla eklendi ve kaydedildi.")
    else:
        # Kayıt başarısızsa bellekteki liste ile dosya birbirinden ayrılmasın.
        cihazlar.pop()
        print("Cihaz eklenemedi.")


def cihazlari_listele(cihazlar):
    """Kayıtlı cihazları ve tahmini tüketimlerini ekrana yazdırır."""
    if not cihazlar:
        print("Henüz kayıtlı cihaz yok.")
        return

    print("\n--- KAYITLI CİHAZLAR ---")
    for sira, cihaz in enumerate(cihazlar, start=1):
        print(
            f"{sira}. {cihaz.ad} | {cihaz.watt:g} W | "
            f"{cihaz.gunluk_saat:g} saat/gün | "
            f"{cihaz.gunluk_tuketim():.3f} kWh/gün"
        )


def cihaz_sil(cihazlar):
    """Kullanıcının seçtiği cihazı listeden siler."""
    cihazlari_listele(cihazlar)
    if not cihazlar:
        return

    secim = sayi_al("Silinecek cihazın sıra numarası: ", 1, len(cihazlar))
    if secim != int(secim):
        print("Lütfen sıra numarasını tam sayı olarak girin.")
        return

    sira = int(secim) - 1
    silinen = cihazlar.pop(sira)
    if cihazlari_kaydet(cihazlar):
        print(f"{silinen.ad} silindi.")
    else:
        cihazlar.insert(sira, silinen)
        print("Silme işlemi kaydedilemedi, cihaz listede bırakıldı.")


def tuketim_raporu(cihazlar):
    """Günlük ve aylık toplam tüketimi gösterir."""
    if not cihazlar:
        print("Önce cihaz eklemelisiniz.")
        return

    print("\n--- TÜKETİM RAPORU ---")
    print(f"Günlük toplam: {toplam_gunluk_tuketim(cihazlar):.2f} kWh")
    print(f"30 günlük toplam: {toplam_aylik_tuketim(cihazlar):.2f} kWh")

    cihaz = en_cok_tuketen(cihazlar)
    print(
        f"En çok tüketen cihaz: {cihaz.ad} "
        f"({cihaz.aylik_tuketim():.2f} kWh/ay)"
    )


def fatura_hesapla(cihazlar):
    """Kullanıcının girdiği kWh fiyatıyla tahmini aylık maliyeti hesaplar."""
    if not cihazlar:
        print("Önce cihaz eklemelisiniz.")
        return

    fiyat = sayi_al("Elektrik birim fiyatı (TL/kWh): ", minimum=0)
    tuketim = toplam_aylik_tuketim(cihazlar)
    tutar = tahmini_fatura(cihazlar, fiyat)

    print(f"Tahmini aylık tüketim: {tuketim:.2f} kWh")
    print(f"Tahmini enerji bedeli: {tutar:.2f} TL")
    print("Not: Bu sonuç yalnızca girilen birim fiyatla yapılan tahmindir.")


def onerileri_goster(cihazlar):
    """Tasarruf önerilerini ekrana yazdırır."""
    print("\n--- TASARRUF ÖNERİLERİ ---")
    for sira, oner in enumerate(tasarruf_onerileri(cihazlar), start=1):
        print(f"{sira}. {oner}")


def menu_goster():
    """Ana menüyü ekrana yazdırır."""
    print("\n========== ELEKTRİK AKLI ==========")
    print("1. Yeni cihaz ekle")
    print("2. Cihazları listele")
    print("3. Cihaz sil")
    print("4. Tüketim analizi")
    print("5. Tahmini fatura hesapla")
    print("6. Tasarruf önerilerini göster")
    print("0. Çıkış")


def duraklat():
    """Sonucun menüyle karışmaması için Enter bekler."""
    input("\nDevam etmek için Enter'a basın...")


def main():
    """Programın ana akışını yönetir."""
    cihazlar = cihazlari_yukle()
    print("Elektrik AKLI'na hoş geldiniz!")

    islemler = {
        "1": cihaz_ekle,
        "2": cihazlari_listele,
        "3": cihaz_sil,
        "4": tuketim_raporu,
        "5": fatura_hesapla,
        "6": onerileri_goster,
    }

    try:
        while True:
            menu_goster()
            secim = input("Seçiminiz: ").strip()

            if secim == "0":
                print("Program kapatılıyor. Görüşmek üzere!")
                break
            elif secim in islemler:
                islemler[secim](cihazlar)
                duraklat()
            else:
                print("Geçersiz seçim. 0-6 arasında bir seçenek girin.")
    except (EOFError, KeyboardInterrupt):
        print("\nProgram kapatılıyor. Görüşmek üzere!")


if __name__ == "__main__":
    main()
