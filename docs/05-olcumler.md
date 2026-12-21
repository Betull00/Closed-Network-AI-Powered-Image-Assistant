# Ölçümler ve Model Denemeleri

Bu belge, cihaz üzerinde yapılan model denemelerinin ham sonuçlarını kaydeder.
Buradaki sonuçlar tek görüntüyle yapılmış ilk doğrulamalardır; model seçimi için yeterli değildir.

## 2026-12-21 — Qwen4-35B-A3B, ilk görüntü denemesi

| | |
|---|---|
| Model dosyaları | `unsloth/Qwen4-35B-A3B-GGUF`, sürüm `3260a77d6f04ad2a5b227b1915b6a1d148140fad`, UD-Q4_K_M (iki parça) + `mmproj-BF16.gguf`; Apache 2.0 |
| Sağlama toplamı | Üç dosya da beklenen SHA-256 değerleriyle eşleşti |
| Altyapı | llama.cpp v1.2.0 (yerel derleme), `llama-server` |
| Güç modu | MODE_30W |
| Görüntü | `eval/images/tank_01.jpg` (1280×850) |
| Betik | `scripts/model_denemesi.py`; ham çıktı `eval/sonuclar/qwen4_tank01_30w.json` |

Sunucu komutu:

```bash
runtime/llama.cpp/build/bin/llama-server \
  -m models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf \
  --mmproj models/qwen4-35b-a3b/mmproj-BF16.gguf \
  -ngl 999 -fa on --jinja -c 16384 -np 1 -ot per_layer_token_embd=CPU \
  --host 127.0.0.1 --port 8080 --reasoning off --image-min-tokens 1024
```

Not: `--reasoning-effort off` bu modelin şablonuyla çakışır ("Conflicting thinking settings");
düşünmeyi kapatmak için `--reasoning off` kullanılır.

### Sonuçlar

| Ölçüm | Değer |
|---|---|
| Model yükleme süresi | yaklaşık 50 s |
| Bellek (sunucu süreci) | yaklaşık 37 GB; sistemde 20 GB kullanılabilir kaldı |
| Yanıt üretme hızı | 8,6–11,8 token/s (ortalama yaklaşık 10) |
| Görüntünün işlenmesi | soru başına yaklaşık 11 s (yaklaşık 1.100 girdi tokeni) |
| Kısa yanıt (evet/hayır) | 13–15 s |
| Uzun yanıt (300–380 token) | 44–49 s |
| Sıcaklık | 47 °C → 51 °C |

| Soru | Sonuç |
|---|---|
| Genel tanımlama | Doğru: çöl renkli tank kulesi, silah sistemi, duman atıcılar. "Nestle" yazılı kutuyu da okudu (görüntüde gerçekten var). |
| Tank var mı? | Doğru (evet) |
| Uçak veya helikopter var mı? | Doğru (hayır) |
| Kaç asker görünüyor? | Doğru (asker yok dedi; uydurmadı) |
| Renk ve donanım | Büyük ölçüde doğru; "gövdeye gömülü top", "termal görüş" gibi görüntüden doğrulanamayan ayrıntılar da ekledi |
| Konum (sınırlayıcı kutu) | Verdi: `[16, 122, 1000, 845]`, 0–1000 ölçeğinde. Çizildiğinde tank kulesini doğru çerçeveliyor (`eval/sonuclar/qwen4_tank01_kutu.jpg`). |

### Değerlendirme

- llama.cpp'de görüntü girişi bu modelle çalışıyor; K2 kararındaki ilk koşul sağlandı.
- Türkçe akıcı ve doğru.
- Model nesne konumu verebiliyor; "Nesne Tespiti" sekmesi ve "kanıtlı yanıt" fikri ek model olmadan denenebilir.
- Hız 30W modunda beklenenin (yaklaşık 30 token/s) altında; MAXN modunda ölçülmeli.
- Her soruda görüntünün yeniden işlenmesi yaklaşık 11 s ekliyor; aynı sohbet içinde önbellekle giderilebilir.
