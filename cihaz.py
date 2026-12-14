"""Elektrikli cihaz modelini tanımlar."""


class Cihaz:
    """Bir elektrikli cihazın temel bilgilerini ve tüketimini tutar."""

    def __init__(self, ad, watt, gunluk_saat):
        self.ad = ad
        self.watt = watt
        self.gunluk_saat = gunluk_saat

    def gunluk_tuketim(self):
        """Cihazın tahmini günlük tüketimini kWh olarak döndürür."""
        return self.watt * self.gunluk_saat / 1000

    def aylik_tuketim(self):
        """30 günlük tahmini tüketimi kWh olarak döndürür."""
        return self.gunluk_tuketim() * 30
