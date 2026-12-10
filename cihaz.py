"""Elektrikli cihaz modelini tanımlar."""

GUNDE_SAAT = 24
AYLIK_GUN = 30

class Cihaz:
    """Bir elektrikli cihazın temel bilgilerini ve tüketimini tutar."""

    def __init__(self, ad, watt, gunluk_saat, calisma_orani=1.0, bekleme_watt=0.0):
        self.ad = ad
        self.watt = watt
        self.gunluk_saat = gunluk_saat
        self.calisma_orani = calisma_orani
        self.bekleme_watt = bekleme_watt

    def aktif_tuketim(self):
        """Günlük aktif tüketimi kWh olarak döndürür."""
        return (self.watt * self.gunluk_saat * self.calisma_orani) / 1000

    def bekleme_tuketim(self):
        """Günlük bekleme tüketimini kWh olarak döndürür."""
        return self.bekleme_watt * (GUNDE_SAAT - self.gunluk_saat) / 1000

    def gunluk_tuketim(self):
        """Aktif ve bekleme tüketiminin günlük toplamını kWh olarak döndürür."""
        return self.aktif_tuketim() + self.bekleme_tuketim()

    def aylik_tuketim(self):
        """30 günlük tahmini tüketimi kWh olarak döndürür."""
        return self.gunluk_tuketim() * AYLIK_GUN

    def aylik_maliyet(self, birim_fiyat):
        """Aylık tüketimin tek birim fiyatla maliyetini TL olarak döndürür."""
        return self.aylik_tuketim() * birim_fiyat
