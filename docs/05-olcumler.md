# Ölçümler ve Model Denemeleri

Bu belge, cihaz üzerinde yapılan model denemelerinin ham sonuçlarını kaydeder.
Buradaki sonuçlar tek görüntüyle yapılmış ilk doğrulamalardır; modelin genel başarısı için yeterli kanıt değildir.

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

## 2026-12-21 — Qwen4-35B-A3B, 21 görüntülük ilk toplu deneme (30W)

Görüntüler: `eval/deneme1/` (üç veri setinden, otomatik ayıklamayı geçenlerden sınıf dengeli rastgele
seçim; elle ayıklanmadı). Betik: `scripts/toplu_deneme.py`. Ham çıktı:
`eval/sonuclar/qwen4_deneme1_30w.json`; çizilmiş kutular: `eval/sonuclar/qwen4_deneme1_kutular.jpg`.
Görüntü başına üç soru: tanımlama, on bir türde sayım (JSON), konum kutuları (JSON).

| Ölçüm | Değer |
|---|---|
| Hız | ortalama 11,7 token/s (9,5–12,8) |
| Soru başına süre | ortalama 21,6 s; 63 soru toplam 22 dk 40 s |
| Sıcaklık (bitişte) | 51 °C |
| JSON biçimine uyma | 63 yanıtın 62'si ayrıştırılabildi (biri uzunluk sınırında kesildi) |

Sayım sorusunun veri seti etiketleriyle karşılaştırması (etiketler de hatalı olabilir):

| Sonuç | Görüntü | Not |
|---|---|---|
| Etiketle uyumlu | 14 | d01, d02, d04–d08, d13, d16–d21 |
| Yakın, tartışmalı | 3 | d09 (kamyon 1 yerine 2), d10 (sivil 1 yerine 3), d15 (hava savunma aracını "zırhlı araç" saydı) |
| Kaçırdı | 4 | d03 (karda kamuflajlı asker), d11 (uzaktaki kamyonları sivil saydı), d12 ve d14 (İHA görüntüsünde çok küçük, dumanlı hedefler) |

Gözlemler:
- Yerden çekilmiş, nesnenin net olduğu görüntülerde tanımlama ve sayım doğru.
- Kaçırılan dört görüntünün dördünde de hedef çok küçük veya gizli; ikisi İHA karesi.
- Olmayan askerî nesne uydurmadı: sivil araç ve sivil uçak görüntülerinde tank, asker vb. saymadı.
- Tutarsızlık: d03'te sayımda "asker yok" dedi, kutu sorusunda bir asker kutusu verdi.
- Kutu sorusunda sivil uçak çizimlerini ve yeşil sivil araziyi aracını da "askerî nesne" olarak kutuladı;
  soru yönlendirici olunca askerî/sivil ayrımı zayıflıyor.
- Görüntü içindeki yazıları okuyor; çizim, reklam ve canlandırma (tarihî kıyafetli kişiler) olduğunu fark ediyor.
- Tanımlamalarda görüntüden doğrulanamayan özgül adlar verdi (uçak modeli, ülke); tür düzeyi hedefimiz
  için sistem isteminde sınırlandırılmalı.

## 2026-12-21 — Qwen4-35B-A3B, hızlı set temel ölçümü (30W)

Set: `eval/hizli/` (25 görüntü, 125 soru, dondurulmuş; sağlama toplamları `eval/hizli/SHA256SUMS`).
Betik: `scripts/degerlendir.py`. Ham çıktı: `eval/sonuclar/hizli_qwen4_temel.json`.
Ayarlar: ilk denemedeki sunucu komutu ve sistem talimatı, düşünme kapalı, soru başına en fazla 200 token.

| Ölçüm | Değer |
|---|---|
| Toplam | 125/125 |
| Türe göre | tanımlama 25/25, var 29/29, yok 29/29, sayma 16/16, özellik 26/26 |
| Bakışa göre | yerden 85/85, İHA/yukarıdan 40/40 |
| Hız | ortalama 11,7 token/s; soru başına ortalama 15,7 s; toplam 32,8 dk |
| Sıcaklık (bitişte) | 51 °C |

Notlar:
- İlk puanlamada 123/125 çıktı; iki "yanlış" puanlama betiğinin hatasıydı ("uçağı", "tüfeği" biçimlerini
  "uçak", "tüfek" olarak tanımıyordu). Betik düzeltildi, yeniden puanlandı. 21 zor sorunun ham yanıtı
  gözle okundu; puanlama doğru.
- Set tavan yaptı: bu setle iyileştirme ölçülemez. Net görüntülerde model güvenilir; ayırt edici bir
  ölçüm için zor örneklerden (küçük ve gizli hedefler, kalabalık sahneler, askerîye benzeyen sivil
  nesneler) oluşan ayrı bir set gerekir.
- Gözle fark edilen kusurlar puanlamaya yansımıyor: tankın üzerindeki iki kişiden biri sivil giyimliyken
  "iki asker" dedi; tür düzeyi yerine özgül model adları verdi (tank modeli, uçak ailesi).

## Zor set temel ölçümü — Qwen4-35B-A3B (2026-12-21, 30W)

Ayarlar hızlı set ölçümüyle aynı (görüntü belirteci 1024–2116, düşünme kapalı, varsayılan sistem talimatı).

| Ölçüt | Sonuç |
|---|---|
| Toplam | 121/125 (%97) |
| Türe göre | tanım 23/25, var 30/30, yok 29/29, sayma 20/22, özellik 19/19 |
| Zorluğa göre | küçük hedef 23/25, kalabalık 25/25, gizlenmiş personel 23/25, zor İHA 25/25, tuzak 25/25 |
| Bakışa göre | yerden 68/70, yukarıdan 53/55 |
| Hız | 11,0 belirteç/sn, soru başına 18,6 sn, toplam 38,7 dk, 51 °C |

Yanlışlar: z01 (çok küçük hava aracını "kuş veya uçan cisim" dedi), z05 (bulanık arazide 2 araçtan 1'ini saydı), z12 (yukarıdan çekimde gizlenmiş kişiyi tanımda anmadı, sorulunca buldu), z15 (2–3 asker yerine 5 saydı).

Puana yansımayan kusurlar: z01'de "1 hava aracı" deyip ardından kuş dedi (puanlayıcı doğru saydı); z07'de "10 ila 12 kamyon" dedi (aralık 6–11, ilk sayı alındığı için doğru sayıldı); tür yerine model adı verdi (T-72, T-122 Sakarya, Willys Jeep).

Puanlayıcı düzeltmesi: yabancı dildeki büyük harfli yazılar ("DEI GRATIA", "TYPES OF VEHICLES") Türkçe küçültmede ı'ya dönüştüğü için eşleşmiyordu; düzeltildi. İlk ham puan 119/125 idi. Hızlı set yeniden puanlandı: değişmedi (125/125).

Sonuç: zor set de modeli yeterince ayırmıyor; iyileştirmeleri ölçmek için yalnızca 4 soruluk pay var.
