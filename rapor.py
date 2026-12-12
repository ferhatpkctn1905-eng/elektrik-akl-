"""Cihaz analizini ve tasarruf önerilerini TXT raporu olarak kaydeder."""

from datetime import datetime
from pathlib import Path
from hesaplama import en_cok_tuketen, toplam_aylik_tuketim, toplam_gunluk_tuketim, tuketim_siralamasi
from oneriler import tasarruf_onerileri

RAPOR_KLASORU = Path(__file__).parent / "raporlar"

def rapor_metni(cihazlar, tarih=None):
    """Cihaz listesinden okunabilir bir TXT rapor içeriği üretir."""
    tarih = tarih or datetime.now()
    satirlar = [
        "=" * 60, "ELEKTRİK AKLI - TÜKETİM VE TASARRUF RAPORU", "=" * 60,
        f"Rapor tarihi : {tarih:%d.%m.%Y %H:%M}",
        f"Cihaz sayısı : {len(cihazlar)}", "",
    ]
    if cihazlar:
        satirlar.append("--- CİHAZLAR ---")
        for i, c in enumerate(cihazlar, start=1):
            satirlar.append(
                f"{i}. {c.ad} | {c.watt:g} W | {c.gunluk_saat:g} saat/gün | "
                f"çalışma oranı %{c.calisma_orani * 100:g} | bekleme {c.bekleme_watt:g} W"
            )
            satirlar.append(
                f"   Aktif: {c.aktif_tuketim():.3f} kWh/gün | Bekleme: {c.bekleme_tuketim():.3f} kWh/gün | "
                f"Toplam: {c.gunluk_tuketim():.3f} kWh/gün | {c.aylik_tuketim():.2f} kWh/ay"
            )
        satirlar += [
            "", "--- TÜKETİM ANALİZİ ---",
            f"Günlük toplam tüketim : {toplam_gunluk_tuketim(cihazlar):.2f} kWh",
            f"Aylık toplam tüketim  : {toplam_aylik_tuketim(cihazlar):.2f} kWh",
            "Sıralama:",
        ]
        for i, (c, aylik, yuzde) in enumerate(tuketim_siralamasi(cihazlar), start=1):
            satirlar.append(f"  {i}. {c.ad}: {aylik:.2f} kWh/ay (%{yuzde:.1f})")
        en_yuksek = en_cok_tuketen(cihazlar)
        if en_yuksek is not None:
            satirlar.append(
                f"En çok tüketen cihaz: {en_yuksek.ad} ({en_yuksek.aylik_tuketim():.2f} kWh/ay)"
            )
    else:
        satirlar.append("Henüz kayıtlı cihaz yok.")

    satirlar += ["", "--- TASARRUF ÖNERİLERİ ---"]
    for i, oner in enumerate(tasarruf_onerileri(cihazlar), start=1):
        satirlar.append(f"{i}. {oner}")
    satirlar += [
        "", "Not: Hesaplamalar girilen değerlere göre tahminidir; gerçek fatura",
        "tarife, vergi ve kullanım alışkanlıklarına göre farklılık gösterebilir.", "=" * 60,
    ]
    return "\n".join(satirlar) + "\n"

def raporu_kaydet(cihazlar, klasor=None):
    """Raporu zaman damgalı bir TXT dosyasına yazar; dosya yolunu döndürür."""
    hedef = Path(klasor) if klasor is not None else RAPOR_KLASORU
    try:
        hedef.mkdir(parents=True, exist_ok=True)
        zaman = datetime.now()
        yol = hedef / f"rapor_{zaman:%Y%m%d_%H%M%S}.txt"
        sayac = 1
        while yol.exists():
            yol = hedef / f"rapor_{zaman:%Y%m%d_%H%M%S}_{sayac}.txt"
            sayac += 1
        yol.write_text(rapor_metni(cihazlar, zaman), encoding="utf-8")
        return yol
    except OSError as hata:
        print(f"Rapor kaydedilemedi: {hata}")
        return None
