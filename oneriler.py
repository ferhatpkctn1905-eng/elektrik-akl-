"""Kullanım bilgilerine göre basit tasarruf önerileri üretir."""


def tasarruf_onerileri(cihazlar):
    """Cihazların gücü ve günlük kullanımına göre öneri listesi döndürür."""
    oneriler = []

    if not cihazlar:
        return ["Öneri oluşturmak için önce en az bir cihaz ekleyin."]

    for cihaz in cihazlar:
        # 24 saat çalışan cihazlarda (ör. buzdolabı) süre kısaltma önerisi anlamsızdır.
        if 5 <= cihaz.gunluk_saat < 24 and cihaz.watt >= 100:
            oneriler.append(
                f"{cihaz.ad}: Günlük kullanım süresini gerçekten ihtiyaç "
                "duyduğunuz kadar tutmayı değerlendirin."
            )
        if cihaz.watt >= 1000 and cihaz.gunluk_saat >= 1:
            oneriler.append(
                f"{cihaz.ad}: Yüksek güçlü bir cihaz. Kullanım bittikten "
                "sonra kapalı olduğundan emin olun."
            )

    en_yuksek = max(cihazlar, key=lambda cihaz: cihaz.aylik_tuketim())
    oneriler.append(
        f"En yüksek tahmini tüketim {en_yuksek.ad} cihazında "
        f"({en_yuksek.aylik_tuketim():.2f} kWh/ay). Öncelikle bu cihazın "
        "kullanım alışkanlığını inceleyin."
    )

    if len(oneriler) == 1:
        oneriler.insert(
            0,
            "Kullanmadığınız cihazları kapatın; ancak buzdolabı gibi "
            "sürekli çalışması gereken cihazların fişini çekmeyin."
        )

    return oneriler
