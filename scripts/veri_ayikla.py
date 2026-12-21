"""Bir görüntü klasörünü otomatik ölçütlerle ayıklar ve sonucu CSV olarak yazar.

Hiçbir dosyayı silmez veya değiştirmez; yalnızca her görüntü için "tut" / "ele" kararı
ve gerekçesini raporlar.

Kullanım:
    python -I scripts/veri_ayikla.py GORUNTU_KLASORU CIKTI.csv [--min-kenar 300]

Ölçütler:
    bozuk         dosya açılamıyor veya çözülemiyor
    kucuk         kısa kenar eşikten küçük
    oran          en-boy oranı 3:1'den aşırı
    kopya         başka bir dosyayla bayt bayt aynı
    benzer        başka bir görüntüyle algısal olarak neredeyse aynı (yeniden boyutlanmış,
                  yeniden sıkıştırılmış kopya veya ardışık video karesi)
"""

import argparse
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

UZANTILAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MAKS_ORAN = 3.0
BENZERLIK_ESIGI = 4  # 64 bitlik parmak izinde en fazla bu kadar bit farkı "benzer" sayılır


def parmak_izi(goruntu: Image.Image) -> int:
    """Fark tabanlı 64 bitlik algısal parmak izi (dHash)."""
    kucuk = goruntu.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    p = kucuk.tobytes()
    bitler = 0
    for satir in range(8):
        for sutun in range(8):
            sol = p[satir * 9 + sutun]
            sag = p[satir * 9 + sutun + 1]
            bitler = (bitler << 1) | (1 if sol > sag else 0)
    return bitler


def incele(yol: Path) -> dict:
    kayit = {"dosya": yol.name, "genislik": 0, "yukseklik": 0, "bayt": yol.stat().st_size,
             "sha1": "", "iz": None, "karar": "tut", "gerekce": "", "eslesen": ""}
    try:
        veri = yol.read_bytes()
        kayit["sha1"] = hashlib.sha1(veri).hexdigest()
        with Image.open(yol) as g:
            g.load()
            kayit["genislik"], kayit["yukseklik"] = g.size
            kayit["iz"] = parmak_izi(g)
    except Exception as hata:  # bozuk veya desteklenmeyen dosya
        kayit["karar"], kayit["gerekce"] = "ele", "bozuk"
        kayit["eslesen"] = type(hata).__name__
    return kayit


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("klasor", type=Path)
    ap.add_argument("cikti", type=Path)
    ap.add_argument("--min-kenar", type=int, default=300)
    a = ap.parse_args()

    dosyalar = sorted(p for p in a.klasor.rglob("*") if p.suffix.lower() in UZANTILAR)
    kayitlar = [incele(p) for p in dosyalar]

    # Boyut ve oran
    for k in kayitlar:
        if k["karar"] != "tut":
            continue
        kisa, uzun = sorted((k["genislik"], k["yukseklik"]))
        if kisa < a.min_kenar:
            k["karar"], k["gerekce"] = "ele", "kucuk"
        elif uzun / max(kisa, 1) > MAKS_ORAN:
            k["karar"], k["gerekce"] = "ele", "oran"

    # Birebir kopyalar: her gruptan ilki kalır
    gorulen: dict[str, str] = {}
    for k in kayitlar:
        if k["karar"] != "tut":
            continue
        if k["sha1"] in gorulen:
            k["karar"], k["gerekce"], k["eslesen"] = "ele", "kopya", gorulen[k["sha1"]]
        else:
            gorulen[k["sha1"]] = k["dosya"]

    # Algısal olarak benzerler: çözünürlüğü yüksek olan kalır
    adaylar = sorted((k for k in kayitlar if k["karar"] == "tut"),
                     key=lambda k: -(k["genislik"] * k["yukseklik"]))
    tutulan: list[dict] = []
    for k in adaylar:
        es = next((t for t in tutulan if (t["iz"] ^ k["iz"]).bit_count() <= BENZERLIK_ESIGI), None)
        if es is not None:
            k["karar"], k["gerekce"], k["eslesen"] = "ele", "benzer", es["dosya"]
        else:
            tutulan.append(k)

    a.cikti.parent.mkdir(parents=True, exist_ok=True)
    with a.cikti.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dosya", "genislik", "yukseklik", "bayt", "karar", "gerekce", "eslesen"])
        for k in kayitlar:
            w.writerow([k["dosya"], k["genislik"], k["yukseklik"], k["bayt"],
                        k["karar"], k["gerekce"], k["eslesen"]])

    sayim = Counter(k["gerekce"] or "tut" for k in kayitlar)
    print(f"toplam: {len(kayitlar)}")
    for ad in ("tut", "bozuk", "kucuk", "oran", "kopya", "benzer"):
        print(f"  {ad:8s} {sayim.get(ad, 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
