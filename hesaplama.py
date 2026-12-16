"""Elektrik tüketimi ve tahmini maliyet hesaplamalarını içerir."""


def toplam_gunluk_tuketim(cihazlar):
    """Tüm cihazların günlük tüketim toplamını kWh olarak döndürür."""
    return sum(cihaz.gunluk_tuketim() for cihaz in cihazlar)


def toplam_aylik_tuketim(cihazlar):
    """Tüm cihazların 30 günlük tüketim toplamını kWh olarak döndürür."""
    return sum(cihaz.aylik_tuketim() for cihaz in cihazlar)


def en_cok_tuketen(cihazlar):
    """Aylık tüketimi en yüksek cihazı döndürür; liste boşsa None verir."""
    if not cihazlar:
        return None
    return max(cihazlar, key=lambda cihaz: cihaz.aylik_tuketim())


def tahmini_fatura(cihazlar, birim_fiyat):
    """Aylık tahmini tüketim ile kWh birim fiyatını çarpar."""
    return toplam_aylik_tuketim(cihazlar) * birim_fiyat
