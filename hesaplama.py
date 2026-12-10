"""Tüketim, kademeli fatura ve tasarruf simülasyonu hesaplamaları."""

from cihaz import AYLIK_GUN, Cihaz

def toplam_gunluk_tuketim(cihazlar):
    """Tüm cihazların günlük tüketim toplamını kWh olarak döndürür."""
    return sum(cihaz.gunluk_tuketim() for cihaz in cihazlar)

def toplam_aylik_tuketim(cihazlar):
    """Tüm cihazların 30 günlük tüketim toplamını kWh olarak döndürür."""
    return sum(cihaz.aylik_tuketim() for cihaz in cihazlar)

def tuketim_siralamasi(cihazlar):
    """Cihazları (cihaz, aylık kWh, yüzde) üçlüleri olarak çoktan aza sıralar."""
    toplam = toplam_aylik_tuketim(cihazlar)
    sirali = sorted(cihazlar, key=lambda c: c.aylik_tuketim(), reverse=True)
    yuzde = lambda c: c.aylik_tuketim() / toplam * 100 if toplam > 0 else 0.0
    return [(c, c.aylik_tuketim(), yuzde(c)) for c in sirali]

def en_cok_tuketen(cihazlar):
    """Aylık tüketimi en yüksek cihazı döndürür; liste boşsa None verir."""
    return max(cihazlar, key=lambda c: c.aylik_tuketim()) if cihazlar else None

def kademeli_fatura(tuketim_kwh, kademe_siniri, ilk_fiyat, ust_fiyat=None):
    """İlk kademe_siniri kWh'e kadar ilk_fiyatı, aşan kısmı ust_fiyatı uygular."""
    ust_fiyat = ilk_fiyat if ust_fiyat is None else ust_fiyat
    tuketim = max(0.0, tuketim_kwh)
    ilk_kwh, ust_kwh = min(tuketim, kademe_siniri), max(0.0, tuketim - kademe_siniri)
    ilk_tutar, ust_tutar = ilk_kwh * ilk_fiyat, ust_kwh * ust_fiyat
    return {
        "tuketim": tuketim, "ilk_kwh": ilk_kwh, "ilk_tutar": ilk_tutar,
        "ust_kwh": ust_kwh, "ust_tutar": ust_tutar, "toplam": ilk_tutar + ust_tutar,
    }

def tahmini_fatura(cihazlar, birim_fiyat, kademe_siniri=None, ust_fiyat=None):
    """Aylık tüketimin tahmini faturasını TL olarak döndürür."""
    tuketim = toplam_aylik_tuketim(cihazlar)
    if kademe_siniri is None:
        return tuketim * birim_fiyat
    return kademeli_fatura(tuketim, kademe_siniri, birim_fiyat, ust_fiyat)["toplam"]

def tasarruf_simulasyonu(cihaz, azaltilan_saat, birim_fiyat=0.0):
    """Günlük kullanım azalınca oluşan kWh ve TL farkını hesaplar.

    Aktif süre azalırken boşta kalma süresi arttığı için bekleme tüketimi de
    hesaba katılır.
    """
    yeni_saat = max(0.0, cihaz.gunluk_saat - max(0.0, azaltilan_saat))
    yeni = Cihaz(cihaz.ad, cihaz.watt, yeni_saat, cihaz.calisma_orani, cihaz.bekleme_watt)
    gunluk_fark = cihaz.gunluk_tuketim() - yeni.gunluk_tuketim()
    aylik_fark = gunluk_fark * AYLIK_GUN
    return {
        "eski_gunluk": cihaz.gunluk_tuketim(), "yeni_gunluk": yeni.gunluk_tuketim(),
        "gunluk_fark": gunluk_fark, "aylik_fark": aylik_fark,
        "aylik_tasarruf": aylik_fark * birim_fiyat,
    }
