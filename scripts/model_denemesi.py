"""Yerel model sunucusuna (OpenAI uyumlu API) bir görüntü ve Türkçe sorular gönderir.

Her soru için yanıtı, süreyi ve sunucunun bildirdiği hız ölçümlerini yazdırır.
Yalnızca standart kütüphaneyi kullanır; ağa değil, 127.0.0.1'e bağlanır.

Kullanım:
    python -I scripts/model_denemesi.py GORUNTU [--adres http://127.0.0.1:8080] [--cikti SONUC.json]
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
    ("tanimlama", "Bu görüntüde ne görüyorsun? Kısaca açıkla."),
    ("var", "Görüntüde bir tank var mı?"),
    ("yok_ucak", "Görüntüde bir uçak veya helikopter var mı?"),
    ("yok_personel", "Görüntüde kaç asker görünüyor?"),
    ("ozellik", "Aracın rengi ne ve üzerinde hangi silahlar veya donanımlar seçilebiliyor?"),
    ("konum", "Görüntüdeki tankın konumunu sınırlayıcı kutu olarak ver. Yalnızca JSON döndür: "
              "{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"...\"}"),
]


def sor(adres: str, mesajlar: list, azami: int = 400) -> dict:
    govde = json.dumps({"messages": mesajlar, "max_tokens": azami, "temperature": 0.2,
                        "stream": False}).encode()
    istek = urllib.request.Request(adres + "/v1/chat/completions", data=govde,
                                   headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(istek, timeout=600) as y:
        veri = json.load(y)
    veri["_sure"] = time.time() - t0
    return veri


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("goruntu", type=Path)
    ap.add_argument("--adres", default="http://127.0.0.1:8080")
    ap.add_argument("--cikti", type=Path)
    a = ap.parse_args()

    tur = "png" if a.goruntu.suffix.lower() == ".png" else "jpeg"
    b64 = base64.b64encode(a.goruntu.read_bytes()).decode()
    gorsel = {"type": "image_url", "image_url": {"url": f"data:image/{tur};base64,{b64}"}}

    sonuclar = []
    for ad, soru in SORULAR:
        mesajlar = [{"role": "system", "content": SISTEM},
                    {"role": "user", "content": [gorsel, {"type": "text", "text": soru}]}]
        v = sor(a.adres, mesajlar)
        m = v["choices"][0]["message"]
        z = v.get("timings", {})
        kayit = {"ad": ad, "soru": soru, "yanit": m.get("content", ""),
                 "dusunme": m.get("reasoning_content", ""),
                 "sure_s": round(v["_sure"], 1),
                 "girdi_token": z.get("prompt_n"), "girdi_ms": z.get("prompt_ms"),
                 "cikti_token": z.get("predicted_n"),
                 "hiz_tok_s": round(z.get("predicted_per_second", 0), 1)}
        sonuclar.append(kayit)
        print(f"\n### {ad} | {kayit['sure_s']} s | girdi {kayit['girdi_token']} token "
              f"({kayit['girdi_ms']} ms) | çıktı {kayit['cikti_token']} token | "
              f"{kayit['hiz_tok_s']} tok/s")
        print("S:", soru)
        print("Y:", kayit["yanit"].strip())
        if kayit["dusunme"]:
            print("(düşünme metni:", len(kayit["dusunme"]), "karakter)")

    if a.cikti:
        a.cikti.parent.mkdir(parents=True, exist_ok=True)
        a.cikti.write_text(json.dumps(sonuclar, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
