"""Menüdeki 6 işlemin çalışıp çalışmadığını otomatik kontrol eder.

Gerçek data/cihazlar.csv dosyasına dokunmaz; geçici bir dosya kullanır.
Çalıştırma:  python kontrol.py
"""

import builtins
import contextlib
import io
import sys
import tempfile
from pathlib import Path

import main
import veri_islemleri


def calistir(girdiler):
    """main() fonksiyonunu verilen girdilerle çalıştırır, ekran çıktısını döndürür."""
    # Her senaryo boş ve geçici bir CSV ile başlar.
    veri_islemleri.DOSYA_YOLU = Path(tempfile.mkdtemp()) / "cihazlar.csv"

    kuyruk = iter(girdiler)
    cikti = io.StringIO()

    def sahte_input(mesaj=""):
        cikti.write(mesaj)
        try:
            yanit = next(kuyruk)
        except StopIteration:
            raise EOFError
        cikti.write(yanit + "\n")
        return yanit

    eski_input = builtins.input
    builtins.input = sahte_input
    try:
        with contextlib.redirect_stdout(cikti):
            main.main()
    finally:
        builtins.input = eski_input
    return cikti.getvalue()


def kontrol_et(basarisiz, aciklama, kosul):
    print(f"  [{'OK' if kosul else 'HATA'}] {aciklama}")
    if not kosul:
        basarisiz.append(aciklama)


def main_kontrol():
    print(f"Test edilen main.py: {Path(main.__file__).resolve()}\n")
    basarisiz = []

    print("Senaryo 1: 6 menü işlemi")
    cikti = calistir([
        "1", "Buzdolabi", "150", "24", "",   # 1. cihaz ekle
        "1", "Klima", "1200", "6", "",       # 1. cihaz ekle
        "2", "",                             # 2. listele
        "4", "",                             # 4. tüketim analizi
        "5", "2,5", "",                      # 5. fatura
        "6", "",                             # 6. öneriler
        "3", "2", "",                        # 3. cihaz sil
        "2", "",                             # silme sonrası liste
        "0",
    ])
    kontrol_et(basarisiz, "1: cihazlar eklendi", "Klima başarıyla eklendi" in cikti)
    kontrol_et(basarisiz, "2: liste görünüyor", "1. Buzdolabi | 150 W" in cikti)
    kontrol_et(basarisiz, "4: tüketim raporu görünüyor", "Günlük toplam: 10.80 kWh" in cikti)
    kontrol_et(basarisiz, "4: en çok tüketen cihaz görünüyor", "En çok tüketen cihaz: Klima" in cikti)
    kontrol_et(basarisiz, "5: fatura sonucu görünüyor", "Tahmini enerji bedeli: 810.00 TL" in cikti)
    kontrol_et(basarisiz, "6: öneriler görünüyor", "--- TASARRUF ÖNERİLERİ ---" in cikti and "En yüksek tahmini tüketim Klima" in cikti)
    kontrol_et(basarisiz, "3: cihaz silindi", "Klima silindi." in cikti)

    print("\nSenaryo 2: nan girdisi reddedilmeli")
    cikti = calistir(["1", "Hayalet", "nan", "100", "2", "", "2", "", "0"])
    kontrol_et(basarisiz, "nan reddedildi", "Lütfen geçerli bir sayı girin." in cikti)
    kontrol_et(basarisiz, "listede 'nan W' yok", "nan W" not in cikti)

    print("\nSenaryo 3: ondalıklı sıra numarasıyla silme yapılmamalı")
    cikti = calistir([
        "1", "Birinci", "100", "1", "",
        "1", "Ikinci", "200", "2", "",
        "3", "1.5", "",
        "2", "",
        "0",
    ])
    kontrol_et(basarisiz, "tam sayı uyarısı verildi", "tam sayı" in cikti)
    kontrol_et(basarisiz, "hiçbir cihaz silinmedi", "silindi." not in cikti and "2. Ikinci | 200 W" in cikti.split("tam sayı")[-1])

    print("\nSenaryo 4: buzdolabına 'süreyi azaltın' önerisi verilmemeli")
    cikti = calistir(["1", "Buzdolabi", "150", "24", "", "6", "", "0"])
    kontrol_et(basarisiz, "mantıksız öneri yok", "ihtiyaç duyduğunuz kadar" not in cikti)

    print()
    if basarisiz:
        print(f"{len(basarisiz)} kontrol BAŞARISIZ.")
        sys.exit(1)
    print("Tüm kontroller başarılı.")


if __name__ == "__main__":
    main_kontrol()
