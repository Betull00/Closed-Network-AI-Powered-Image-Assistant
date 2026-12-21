"""Bir deneme klasöründeki görüntüleri yerel model sunucusuna sorar ve yanıtları kaydeder.

Her görüntü için üç soru: kısa tanımlama, nesne sayımı (JSON) ve konum kutuları (JSON).
Klasörde `manifest.json` bulunmalıdır (id, dosya, etiket).

Kullanım:
    python -I scripts/toplu_deneme.py KLASOR CIKTI.json [--adres http://127.0.0.1:8080]
"""

import argparse
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

SISTEM = ("Sen bir görüntü analiz asistanısın. Yalnızca Türkçe yanıt ver. Yalnızca görüntüde "
          "gerçekten gördüklerini söyle; emin olmadığın şeyi kesinmiş gibi sunma, görüntüde "
          "olmayan bir şey sorulursa olmadığını açıkça belirt.")

SORULAR = [
    ("tanim", "Bu görüntüde ne görüyorsun? En fazla üç cümleyle açıkla.", 160),
    ("sayim", "Görüntüde aşağıdaki türlerden kaçar tane görünüyor? Yalnızca JSON döndür, "
              "görünmeyenler için 0 yaz: {\"tank\": 0, \"zirhli_arac\": 0, \"topcu\": 0, "
              "\"askeri_kamyon\": 0, \"asker\": 0, \"sivil_insan\": 0, \"ucak\": 0, "
              "\"helikopter\": 0, \"gemi\": 0, \"sivil_arac\": 0, \"silah\": 0}", 160),
    ("kutu", "Görüntüdeki askerî nesnelerin (araç, hava aracı, gemi, asker, silah) konumlarını "
             "sınırlayıcı kutu olarak ver. Yalnızca JSON listesi döndür: "
             "[{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"...\"}]. Hiç yoksa [] döndür.", 400),
]


def sor(adres, mesajlar, azami):
    govde = json.dumps({"messages": mesajlar, "max_tokens": azami, "temperature": 0.2}).encode()
    istek = urllib.request.Request(adres + "/v1/chat/completions", data=govde,
                                   headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(istek, timeout=900) as y:
        veri = json.load(y)
    return veri, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("klasor", type=Path)
    ap.add_argument("cikti", type=Path)
    ap.add_argument("--adres", default="http://127.0.0.1:8080")
    a = ap.parse_args()

    manifest = json.loads((a.klasor / "manifest.json").read_text(encoding="utf-8"))
    sonuc = []
    for g in manifest:
        b64 = base64.b64encode((a.klasor / g["dosya"]).read_bytes()).decode()
        gorsel = {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}}
        kayit = {"id": g["id"], "etiket": g["etiket"], "yanitlar": {}}
        for ad, soru, azami in SORULAR:
            mesajlar = [{"role": "system", "content": SISTEM},
                        {"role": "user", "content": [gorsel, {"type": "text", "text": soru}]}]
            try:
                v, sure = sor(a.adres, mesajlar, azami)
                z = v.get("timings", {})
                kayit["yanitlar"][ad] = {
                    "yanit": v["choices"][0]["message"].get("content", ""),
                    "sure_s": round(sure, 1), "girdi_token": z.get("prompt_n"),
                    "girdi_ms": round(z.get("prompt_ms", 0)), "cikti_token": z.get("predicted_n"),
                    "hiz": round(z.get("predicted_per_second", 0), 1)}
            except Exception as hata:
                kayit["yanitlar"][ad] = {"hata": repr(hata)}
        sonuc.append(kayit)
        a.cikti.parent.mkdir(parents=True, exist_ok=True)
        a.cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(g["id"], "tamam", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
