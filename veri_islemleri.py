"""Cihaz kayıtlarını CSV dosyasından okur ve CSV dosyasına yazar."""

import csv
import math
from pathlib import Path
from cihaz import Cihaz

DOSYA_YOLU = Path(__file__).parent / "data" / "cihazlar.csv"
ALANLAR = ["ad", "watt", "gunluk_saat", "calisma_orani", "bekleme_watt"]

def _sayi(metin, varsayilan=None):
    """CSV hücresini sonlu bir float'a çevirir; boş/eksikse varsayılanı verir."""
    if metin is None or str(metin).strip() == "":
        if varsayilan is None:
            raise ValueError("Boş sayı alanı")
        return varsayilan
    deger = float(str(metin).strip().replace(",", "."))
    if not math.isfinite(deger):
        raise ValueError("Sonlu olmayan sayı")
    return deger

def _satirdan_cihaz(satir):
    """CSV satırını doğrular ve Cihaz nesnesine dönüştürür; geçersizse hata verir."""
    if not isinstance(satir, dict):
        raise ValueError("Geçersiz satır")
    ad = (satir.get("ad") or "").strip()
    watt, saat = _sayi(satir.get("watt")), _sayi(satir.get("gunluk_saat"))
    # Eski üç sütunlu CSV dosyalarında bu alanlar yoktur; varsayılanlar kullanılır.
    oran = _sayi(satir.get("calisma_orani"), 1.0)
    bekleme = _sayi(satir.get("bekleme_watt"), 0.0)
    if not ad or watt <= 0 or not 0 <= saat <= 24 or not 0 < oran <= 1 or bekleme < 0:
        raise ValueError("Geçersiz cihaz değeri")
    return Cihaz(ad, watt, saat, oran, bekleme)

def cihazlari_yukle():
    """CSV'deki cihazları Cihaz listesi olarak döndürür; bozuk satırları atlar."""
    DOSYA_YOLU.parent.mkdir(parents=True, exist_ok=True)
    if not DOSYA_YOLU.exists():
        return []
    cihazlar = []
    try:
        with DOSYA_YOLU.open("r", newline="", encoding="utf-8-sig") as dosya:
            for satir in csv.DictReader(dosya):
                try:
                    cihazlar.append(_satirdan_cihaz(satir))
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError as hata:
        print(f"Dosya okunamadı: {hata}")
    return cihazlar

def cihazlari_kaydet(cihazlar):
    """Verilen cihaz listesini CSV dosyasına kaydeder."""
    DOSYA_YOLU.parent.mkdir(parents=True, exist_ok=True)
    try:
        with DOSYA_YOLU.open("w", newline="", encoding="utf-8-sig") as dosya:
            yazici = csv.DictWriter(dosya, fieldnames=ALANLAR)
            yazici.writeheader()
            for c in cihazlar:
                yazici.writerow({"ad": c.ad, "watt": c.watt, "gunluk_saat": c.gunluk_saat,
                                 "calisma_orani": c.calisma_orani, "bekleme_watt": c.bekleme_watt})
        return True
    except OSError as hata:
        print(f"Dosya kaydedilemedi: {hata}")
        return False
