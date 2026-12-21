"""Bir değerlendirme setini yerel model sunucusuna sorar ve yanıtları puanlar.

Kullanım:
    python -I scripts/degerlendir.py calistir SET.json CIKTI.json [--sistem DOSYA] [--adres URL]
    python -I scripts/degerlendir.py puanla  SET.json CIKTI.json

"calistir" her soruyu ayrı ayrı sorar, ham yanıtları CIKTI.json'a yazar ve sonunda puanlar.
"puanla" var olan bir çıktıyı yeniden puanlar (puanlama kuralı değişirse modeli yeniden
çalıştırmak gerekmez).

Puanlama:
    var / yok   yanıtın evet mi hayır mı olduğuna bakılır
    sayi        yanıttaki ilk sayı beklenen aralıkta mı
    tanim / ozellik  her anahtar kelime grubundan en az biri yanıtta geçiyor mu (kaba ölçüt)
"""

import argparse
import base64
import collections
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

VARSAYILAN_SISTEM = (
    "Sen bir görüntü analiz asistanısın. Yalnızca Türkçe yanıt ver. Yalnızca görüntüde "
    "gerçekten gördüklerini söyle; emin olmadığın şeyi kesinmiş gibi sunma, görüntüde "
    "olmayan bir şey sorulursa olmadığını açıkça belirt.")

SAYI_SOZCUK = {"sıfır": 0, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6,
               "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "onbir": 11, "oniki": 12}


def kucult(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower()


def evet_hayir(yanit: str):
    y = kucult(yanit)
    konum = {k: m.start() for k in ("evet", "hayır") if (m := re.search(rf"\b{k}\b", y))}
    if konum:
        return "evet" if min(konum, key=konum.get) == "evet" else "hayir"
    if re.search(r"\b(yok|bulunmuyor|bulunmamakta|görünmüyor|görünmemekte|değil|yoktur)\b", y):
        return "hayir"
    if re.search(r"\b(var|vardır|bulunuyor|bulunmakta|görünüyor|takıyor|taşıyor)\b", y):
        return "evet"
    return None


def ilk_sayi(yanit: str):
    y = kucult(yanit)
    m = re.search(r"\d+", y)
    sozcukler = [(mm.start(), SAYI_SOZCUK[mm.group(0)])
                 for mm in re.finditer(r"\b(" + "|".join(SAYI_SOZCUK) + r")\b", y)]
    bir_disinda = [s for s in sozcukler if s[1] != 1]
    adaylar = []
    if m:
        adaylar.append((m.start(), int(m.group(0))))
    adaylar += bir_disinda
    if adaylar:
        return min(adaylar)[1]
    if re.search(r"\b(hiç|yok)\b", y):
        return 0
    return sozcukler[0][1] if sozcukler else None


def puanla_soru(soru: dict, yanit: str):
    tur = soru["tur"]
    if tur in ("var", "yok"):
        bulunan = evet_hayir(yanit)
        return bulunan == soru["beklenen"], bulunan
    if tur == "sayi":
        bulunan = ilk_sayi(yanit)
        a, b = soru["aralik"]
        return bulunan is not None and a <= bulunan <= b, bulunan
    y = kucult(yanit)
    # Yabancı dildeki büyük harfli yazılar ("DEI GRATIA") için noktalı i'ye indirgenmiş kopya
    y_duz = y.replace("ı", "i")
    def gecer(k: str) -> bool:
        k = kucult(k)
        # Türkçe ünsüz yumuşaması: "uçak" -> "uçağı", "tüfek" -> "tüfeği"
        return (k in y or (k.endswith("k") and k[:-1] + "ğ" in y)
                or k.replace("ı", "i") in y_duz)

    eksik = [g for g in soru["icerir"] if not any(gecer(k) for k in g)]
    return not eksik, ("tamam" if not eksik else "eksik: " + " | ".join("/".join(g) for g in eksik))


def puanla(set_yolu: Path, cikti_yolu: Path) -> dict:
    kume = json.loads(set_yolu.read_text(encoding="utf-8"))
    veri = json.loads(cikti_yolu.read_text(encoding="utf-8"))
    yanitlar = veri["yanitlar"]
    tur_say, tur_dogru = collections.Counter(), collections.Counter()
    kat_say, kat_dogru = collections.Counter(), collections.Counter()
    bakis_say, bakis_dogru = collections.Counter(), collections.Counter()
    yanlislar = []
    for g in kume:
        for s in g["sorular"]:
            y = yanitlar.get(s["no"])
            if y is None or "yanit" not in y:
                continue
            dogru, bulunan = puanla_soru(s, y["yanit"])
            y["dogru"], y["bulunan"] = dogru, bulunan
            for say, dg, anahtar in ((tur_say, tur_dogru, s["tur"]),
                                     (kat_say, kat_dogru, g["kategori"]),
                                     (bakis_say, bakis_dogru, g["bakis"])):
                say[anahtar] += 1
                dg[anahtar] += dogru
            if not dogru:
                yanlislar.append((s["no"], s["tur"], s["soru"], bulunan, y["yanit"].strip()[:260]))
    ozet = {"toplam": sum(tur_say.values()), "dogru": sum(tur_dogru.values()),
            "tur": {k: [tur_dogru[k], tur_say[k]] for k in tur_say},
            "kategori": {k: [kat_dogru[k], kat_say[k]] for k in kat_say},
            "bakis": {k: [bakis_dogru[k], bakis_say[k]] for k in bakis_say}}
    veri["ozet"] = ozet
    cikti_yolu.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"TOPLAM {ozet['dogru']}/{ozet['toplam']} "
          f"(%{100 * ozet['dogru'] / max(ozet['toplam'], 1):.0f})")
    for baslik in ("tur", "kategori", "bakis"):
        print(baslik + ": " + "  ".join(f"{k} {d}/{n}" for k, (d, n) in ozet[baslik].items()))
    hizlar = [y["hiz"] for y in yanitlar.values() if y.get("hiz")]
    sureler = [y["sure_s"] for y in yanitlar.values() if y.get("sure_s")]
    if hizlar:
        print(f"hız ort {sum(hizlar) / len(hizlar):.1f} tok/s | soru başına ort "
              f"{sum(sureler) / len(sureler):.1f} s | toplam {sum(sureler) / 60:.1f} dk")
    print("\nYANLIŞ SAYILANLAR")
    for no, tur, soru, bulunan, yanit in yanlislar:
        print(f"- {no} [{tur}] {soru}\n    bulunan: {bulunan}\n    yanıt: {yanit}")
    return ozet


def calistir(a) -> None:
    kume = json.loads(a.set.read_text(encoding="utf-8"))
    sistem = a.sistem.read_text(encoding="utf-8").strip() if a.sistem else VARSAYILAN_SISTEM
    veri = {"sistem": sistem, "azami_token": a.azami, "yanitlar": {}}
    for g in kume:
        b64 = base64.b64encode((a.set.parent / g["dosya"]).read_bytes()).decode()
        gorsel = {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}}
        for s in g["sorular"]:
            mesajlar = [{"role": "system", "content": sistem},
                        {"role": "user", "content": [gorsel, {"type": "text", "text": s["soru"]}]}]
            govde = json.dumps({"messages": mesajlar, "max_tokens": a.azami,
                                "temperature": 0.2}).encode()
            istek = urllib.request.Request(a.adres + "/v1/chat/completions", data=govde,
                                           headers={"Content-Type": "application/json"})
            t0 = time.time()
            try:
                with urllib.request.urlopen(istek, timeout=900) as y:
                    v = json.load(y)
                z = v.get("timings", {})
                veri["yanitlar"][s["no"]] = {
                    "yanit": v["choices"][0]["message"].get("content", ""),
                    "sure_s": round(time.time() - t0, 1), "girdi_token": z.get("prompt_n"),
                    "cikti_token": z.get("predicted_n"),
                    "hiz": round(z.get("predicted_per_second", 0), 1)}
            except Exception as hata:
                veri["yanitlar"][s["no"]] = {"hata": repr(hata)}
        a.cikti.parent.mkdir(parents=True, exist_ok=True)
        a.cikti.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
        print(g["id"], "tamam", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["calistir", "puanla"])
    ap.add_argument("set", type=Path)
    ap.add_argument("cikti", type=Path)
    ap.add_argument("--sistem", type=Path)
    ap.add_argument("--adres", default="http://127.0.0.1:8080")
    ap.add_argument("--azami", type=int, default=200)
    a = ap.parse_args()
    if a.komut == "calistir":
        calistir(a)
    puanla(a.set, a.cikti)
    return 0


if __name__ == "__main__":
    sys.exit(main())
