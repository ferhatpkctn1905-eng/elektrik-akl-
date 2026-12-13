"""Elektrik AKLI uygulamasının başlangıç noktası."""

from arayuz import cihaz_adi_al, duraklat, evet_hayir_al, menu_goster, oran_yuzdesi_al, sayi_al
from cihaz import Cihaz
from hesaplama import (en_cok_tuketen, kademeli_fatura, tahmini_fatura,
                       tasarruf_simulasyonu as tasarruf_hesapla, toplam_aylik_tuketim,
                       toplam_gunluk_tuketim, tuketim_siralamasi)
from oneriler import tasarruf_onerileri
from rapor import raporu_kaydet
from veri_islemleri import cihazlari_kaydet, cihazlari_yukle

KADEME_SINIRI_VARSAYILAN = 240.0

def _cihaz_ozeti(cihaz):
    return (f"{cihaz.ad} | {cihaz.watt:g} W | {cihaz.gunluk_saat:g} saat/gün | "
            f"çalışma oranı %{cihaz.calisma_orani * 100:g} | bekleme {cihaz.bekleme_watt:g} W | "
            f"{cihaz.gunluk_tuketim():.3f} kWh/gün | {cihaz.aylik_tuketim():.2f} kWh/ay")

def cihazlari_listele(cihazlar):
    """Kayıtlı cihazları ve tahmini tüketimlerini ekrana yazdırır."""
    if not cihazlar:
        print("Henüz kayıtlı cihaz yok.")
        return
    print("\n--- KAYITLI CİHAZLAR ---")
    for sira, cihaz in enumerate(cihazlar, start=1):
        print(f"{sira}. {_cihaz_ozeti(cihaz)}")

def _sira_sec(cihazlar, mesaj):
    """Cihazları gösterip geçerli bir tam sayı sıra numarası seçtirir."""
    cihazlari_listele(cihazlar)
    if not cihazlar:
        return None
    secim = sayi_al(mesaj, 1, len(cihazlar))
    if secim != int(secim):
        print("Lütfen sıra numarasını tam sayı olarak girin.")
        return None
    return int(secim) - 1

def cihaz_ekle(cihazlar):
    """Yeni cihaz bilgilerini alır, doğrular ve kaydeder."""
    ad = cihaz_adi_al("Cihaz adı: ", [c.ad for c in cihazlar])
    watt = sayi_al("Cihaz gücü (Watt): ", minimum=0.01)
    saat = sayi_al("Günlük kullanım süresi (0-24 saat): ", 0, 24)
    oran = oran_yuzdesi_al("Çalışma oranı (%1-100) [100]: ", varsayilan=1.0)
    bekleme = sayi_al("Bekleme tüketimi (Watt) [0]: ", minimum=0, varsayilan=0.0)
    cihazlar.append(Cihaz(ad, watt, saat, oran, bekleme))
    if cihazlari_kaydet(cihazlar):
        print(f"{ad} başarıyla eklendi ve kaydedildi.")
    else:
        cihazlar.pop()  # Kayıt başarısızsa liste ile dosya ayrılmasın.
        print("Cihaz eklenemedi.")

def cihaz_duzenle(cihazlar):
    """Seçilen cihazı, boş bırakılan alanları koruyarak günceller."""
    sira = _sira_sec(cihazlar, "Düzenlenecek cihazın sıra numarası: ")
    if sira is None:
        return
    cihaz = cihazlar[sira]
    print(f"\nMevcut bilgiler: {_cihaz_ozeti(cihaz)}")
    print("Değiştirmek istemediğiniz alanlarda Enter'a basın.")
    diger_adlar = [d.ad for i, d in enumerate(cihazlar) if i != sira]
    ad = cihaz_adi_al(f"Cihaz adı [{cihaz.ad}]: ", diger_adlar, varsayilan=cihaz.ad)
    watt = sayi_al(f"Cihaz gücü (Watt) [{cihaz.watt:g}]: ", 0.01, varsayilan=cihaz.watt)
    saat = sayi_al(f"Günlük kullanım süresi (0-24 saat) [{cihaz.gunluk_saat:g}]: ",
                   0, 24, varsayilan=cihaz.gunluk_saat)
    oran = oran_yuzdesi_al(f"Çalışma oranı (%1-100) [%{cihaz.calisma_orani * 100:g}]: ",
                           varsayilan=cihaz.calisma_orani)
    bekleme = sayi_al(f"Bekleme tüketimi (Watt) [{cihaz.bekleme_watt:g}]: ",
                      minimum=0, varsayilan=cihaz.bekleme_watt)
    eski = (cihaz.ad, cihaz.watt, cihaz.gunluk_saat, cihaz.calisma_orani, cihaz.bekleme_watt)
    cihaz.ad, cihaz.watt, cihaz.gunluk_saat = ad, watt, saat
    cihaz.calisma_orani, cihaz.bekleme_watt = oran, bekleme
    if cihazlari_kaydet(cihazlar):
        print(f"{cihaz.ad} güncellendi.")
    else:  # Kayıt başarısızsa cihazı eski değerlerine geri döndür.
        cihaz.ad, cihaz.watt, cihaz.gunluk_saat, cihaz.calisma_orani, cihaz.bekleme_watt = eski
        print("Değişiklik kaydedilemedi, cihaz eski haline döndürüldü.")

def cihaz_sil(cihazlar):
    """Kullanıcının seçtiği cihazı listeden siler."""
    sira = _sira_sec(cihazlar, "Silinecek cihazın sıra numarası: ")
    if sira is None:
        return
    silinen = cihazlar.pop(sira)
    if cihazlari_kaydet(cihazlar):
        print(f"{silinen.ad} silindi.")
    else:
        cihazlar.insert(sira, silinen)
        print("Silme işlemi kaydedilemedi, cihaz listede bırakıldı.")

def tuketim_raporu(cihazlar):
    """Günlük/aylık toplam tüketimi ve sıralamayı gösterir."""
    if not cihazlar:
        print("Önce cihaz eklemelisiniz.")
        return
    print("\n--- TÜKETİM RAPORU ---")
    print(f"Günlük toplam: {toplam_gunluk_tuketim(cihazlar):.2f} kWh")
    print(f"30 günlük toplam: {toplam_aylik_tuketim(cihazlar):.2f} kWh")
    print("Sıralama (aylık tüketime göre):")
    for sira, (cihaz, aylik, yuzde) in enumerate(tuketim_siralamasi(cihazlar), start=1):
        print(f"  {sira}. {cihaz.ad}: {aylik:.2f} kWh/ay (%{yuzde:.1f})")
    cihaz = en_cok_tuketen(cihazlar)
    print(f"En çok tüketen cihaz: {cihaz.ad} ({cihaz.aylik_tuketim():.2f} kWh/ay)")

def fatura_hesapla(cihazlar):
    """Tek fiyatlı veya kademeli tarifeyle tahmini aylık faturayı hesaplar."""
    if not cihazlar:
        print("Önce cihaz eklemelisiniz.")
        return
    tuketim = toplam_aylik_tuketim(cihazlar)
    if evet_hayir_al("Kademeli tarife uygulansın mı? (e/h) [e]: "):
        sinir = sayi_al(f"Aylık kademe sınırı (kWh) [{KADEME_SINIRI_VARSAYILAN:g}]: ",
                        0.01, varsayilan=KADEME_SINIRI_VARSAYILAN)
        ilk_fiyat = sayi_al("İlk kademe birim fiyatı (TL/kWh): ", minimum=0)
        ust_fiyat = sayi_al(f"Üst kademe birim fiyatı (TL/kWh) [{ilk_fiyat:g}]: ",
                            minimum=0, varsayilan=ilk_fiyat)
        sonuc = kademeli_fatura(tuketim, sinir, ilk_fiyat, ust_fiyat)
        print(f"\nTahmini aylık tüketim: {tuketim:.2f} kWh")
        print(f"İlk kademe ({sinir:g} kWh sınırı): {sonuc['ilk_kwh']:.2f} kWh x "
              f"{ilk_fiyat:.2f} TL = {sonuc['ilk_tutar']:.2f} TL")
        print(f"Üst kademe: {sonuc['ust_kwh']:.2f} kWh x {ust_fiyat:.2f} TL = "
              f"{sonuc['ust_tutar']:.2f} TL")
        print(f"Tahmini aylık fatura: {sonuc['toplam']:.2f} TL")
    else:
        fiyat = sayi_al("Elektrik birim fiyatı (TL/kWh): ", minimum=0)
        print(f"\nTahmini aylık tüketim: {tuketim:.2f} kWh")
        print(f"Tahmini enerji bedeli: {tahmini_fatura(cihazlar, fiyat):.2f} TL")
    print("Not: Bu sonuç yalnızca girilen birim fiyatlarla yapılan tahmindir.")

def tasarruf_simulasyonu(cihazlar):
    """Seçilen cihazın kullanımı azaltılırsa oluşacak tasarrufu gösterir."""
    sira = _sira_sec(cihazlar, "Simülasyon yapılacak cihazın sıra numarası: ")
    if sira is None:
        return
    cihaz = cihazlar[sira]
    if cihaz.gunluk_saat <= 0:
        print(f"{cihaz.ad} için günlük kullanım süresi 0 olduğundan simülasyon yapılamıyor.")
        return
    azaltma = sayi_al(f"Günde kaç saat azaltmak istiyorsunuz? (0-{cihaz.gunluk_saat:g}) [1]: ",
                      0, cihaz.gunluk_saat, varsayilan=min(1.0, cihaz.gunluk_saat))
    fiyat = sayi_al("Elektrik birim fiyatı (TL/kWh): ", minimum=0)
    sonuc = tasarruf_hesapla(cihaz, azaltma, fiyat)
    print(f"\n--- TASARRUF SİMÜLASYONU: {cihaz.ad} ---")
    print(f"Günlük tüketim: {sonuc['eski_gunluk']:.3f} kWh -> {sonuc['yeni_gunluk']:.3f} kWh")
    print(f"Günlük tasarruf: {sonuc['gunluk_fark']:.3f} kWh")
    print(f"Aylık tasarruf: {sonuc['aylik_fark']:.2f} kWh")
    print(f"Aylık parasal tasarruf: {sonuc['aylik_tasarruf']:.2f} TL")

def onerileri_goster(cihazlar):
    """Tasarruf önerilerini ekrana yazdırır."""
    print("\n--- TASARRUF ÖNERİLERİ ---")
    for sira, oner in enumerate(tasarruf_onerileri(cihazlar), start=1):
        print(f"{sira}. {oner}")

def raporu_dosyaya_kaydet(cihazlar):
    """Analiz raporunu TXT dosyasına kaydeder ve dosya yolunu yazdırır."""
    yol = raporu_kaydet(cihazlar)
    if yol is not None:
        print(f"Rapor kaydedildi: {yol}")

def main():
    """Programın ana akışını yönetir."""
    cihazlar = cihazlari_yukle()
    print("Elektrik AKLI'na hoş geldiniz!")
    islemler = {
        "1": cihaz_ekle, "2": cihazlari_listele, "3": cihaz_duzenle,
        "4": cihaz_sil, "5": tuketim_raporu, "6": fatura_hesapla,
        "7": tasarruf_simulasyonu, "8": onerileri_goster, "9": raporu_dosyaya_kaydet,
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
                print("Geçersiz seçim. 0-9 arasında bir seçenek girin.")
    except (EOFError, KeyboardInterrupt):
        print("\nProgram kapatılıyor. Görüşmek üzere!")

if __name__ == "__main__":
    main()
