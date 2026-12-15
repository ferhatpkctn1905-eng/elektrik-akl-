"""Cihaz kayıtlarını CSV dosyasından okur ve CSV dosyasına yazar."""

import csv
import math
from pathlib import Path
from cihaz import Cihaz

DOSYA_YOLU = Path(__file__).parent / "data" / "cihazlar.csv"
ALANLAR = ["ad", "watt", "gunluk_saat"]


def cihazlari_yukle():
    """CSV dosyasındaki cihazları Cihaz nesneleri listesi olarak döndürür."""
    DOSYA_YOLU.parent.mkdir(parents=True, exist_ok=True)

    if not DOSYA_YOLU.exists():
        return []

    cihazlar = []
    try:
        with DOSYA_YOLU.open("r", newline="", encoding="utf-8-sig") as dosya:
            okuyucu = csv.DictReader(dosya)
            for satir in okuyucu:
                try:
                    ad = satir["ad"].strip()
                    watt = float(satir["watt"])
                    gunluk_saat = float(satir["gunluk_saat"])
                    if ad and math.isfinite(watt) and watt > 0 and 0 <= gunluk_saat <= 24:
                        cihazlar.append(Cihaz(ad, watt, gunluk_saat))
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
            for cihaz in cihazlar:
                yazici.writerow({
                    "ad": cihaz.ad,
                    "watt": cihaz.watt,
                    "gunluk_saat": cihaz.gunluk_saat
                })
        return True
    except OSError as hata:
        print(f"Dosya kaydedilemedi: {hata}")
        return False
