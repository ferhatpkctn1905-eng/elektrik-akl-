"""Menü gösterimi ve kullanıcı girdilerinin doğrulanmasını sağlar."""

import math

MENU_SECENEKLERI = ("1. Yeni cihaz ekle\n2. Cihazları listele\n3. Cihazı düzenle\n"
                    "4. Cihazı sil\n5. Tüketim analizi\n6. Tahmini fatura hesapla\n"
                    "7. Tasarruf simülasyonu\n8. Tasarruf önerilerini göster\n"
                    "9. Raporu dosyaya kaydet\n0. Çıkış")

def sayi_al(mesaj, minimum=None, maksimum=None, varsayilan=None):
    """Geçerli ve sonlu bir sayı alır; boş girişte varsayılanı döndürür."""
    while True:
        ham = input(mesaj).strip()
        if ham == "" and varsayilan is not None:
            return varsayilan
        try:
            deger = float(ham.replace(",", "."))
        except ValueError:
            print("Lütfen geçerli bir sayı girin.")
            continue
        # "nan" ve "inf" float() için geçerlidir ama gerçek bir değer değildir.
        if not math.isfinite(deger):
            print("Lütfen geçerli bir sayı girin.")
        elif minimum is not None and deger < minimum:
            print(f"Değer en az {minimum:g} olmalı.")
        elif maksimum is not None and deger > maksimum:
            print(f"Değer en fazla {maksimum:g} olmalı.")
        else:
            return deger

def cihaz_adi_al(mesaj, yasak_adlar=(), varsayilan=None):
    """Boş olmayan ve listede yinelenmeyen bir cihaz adı alır."""
    yasak = {ad.casefold() for ad in yasak_adlar}
    while True:
        ad = input(mesaj).strip()
        if not ad:
            if varsayilan is not None:
                return varsayilan
            print("Cihaz adı boş olamaz.")
        elif ad.casefold() in yasak:
            print("Bu adda bir cihaz zaten var.")
        else:
            return ad

def oran_yuzdesi_al(mesaj, varsayilan=None):
    """Yüzde olarak girilen çalışma oranını 0-1 aralığındaki kesire çevirir."""
    yuzde = sayi_al(mesaj, 1, 100, None if varsayilan is None else varsayilan * 100)
    return yuzde / 100

def evet_hayir_al(mesaj, varsayilan=True):
    """Kullanıcıdan evet/hayır yanıtı alır; boş girişte varsayılanı döndürür."""
    while True:
        yanit = input(mesaj).strip().lower()
        if not yanit:
            return varsayilan
        if yanit in ("e", "evet", "y", "yes"):
            return True
        if yanit in ("h", "hayır", "hayir", "n", "no"):
            return False
        print("Lütfen 'e' veya 'h' girin.")

def menu_goster():
    """Ana menüyü ekrana yazdırır."""
    print("\n========== ELEKTRİK AKLI ==========")
    print(MENU_SECENEKLERI)

def duraklat():
    """Sonucun menüyle karışmaması için Enter bekler."""
    input("\nDevam etmek için Enter'a basın...")
