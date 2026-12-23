# Karar Kaydı

Son güncelleme: 2026-12-23

Her kararın durumu şunlardan biridir:

- **Onaylandı** — birlikte kararlaştırıldı.
- **Öneri** — sunuldu, açık onay bekliyor.
- **Denenecek** — cihazda ölçüm yapılmadan kesinleşmeyecek.

## Cihazın durumu (2026-12-19 ve 2026-12-21 incelemesi)

| Alan | Değer |
|---|---|
| Cihaz | NVIDIA Jetson AGX Orin Developer Kit, 8 çekirdek, 64 GB (61 GiB kullanılabilir) |
| İşletim sistemi | Ubuntu 24.04.5, çekirdek 6.8.12-tegra |
| L4T / JetPack | R39.2.2 (JetPack 7.2.2 serisi) |
| CUDA | 13.2 (nvcc 13.2.86) |
| TensorRT | 11.4.1 |
| Python | 3.12.3 (venv desteği kurulu) |
| PyTorch | Kurulu değil |
| Dahili disk (eMMC) | 54 GB, %67 dolu |
| SSD | 1 TB NVMe, `/data` altında, 870 GB boş |
| Docker | 29.10 ve NVIDIA runtime kurulu; veri dizini eMMC'de (varsayılan) |
| Güç modları | MAXN, 15W, 30W, 50W; inceleme sırasında 30W |
| Takas alanı | 2 GB |

---

## K1 — Model adayları · Onaylandı (2026-12-21)

**Karar:** İki model cihazda aynı Türkçe test setiyle ölçülecek, kazanan tek model nihai sistemde kullanılacak.

| | Birincil | İkincil |
|---|---|---|
| Model | Gemma 4 26B-A4B | Qwen4-35B-A3B |
| Yapı | Seyrek (MoE), ~4B etkin | Seyrek (MoE), 3B etkin |
| Lisans | Apache 2.0 | Apache 2.0 |
| AGX Orin 64GB hızı (yayımlanmış) | 18 – 26 token/sn | ~25 – 31 token/sn |
| Bellek | ~24 GB | ~24 – 35 GB |
| Seçilme nedeni | Türkçe kanıtı en güçlü aile; görsel skoru belgeli (MMMU-Pro 73.8) | En yeni nesil; en hızlı; ileride video için uygun |
| Zayıf yanı | Video testlerinde zayıf | Görsel ve Türkçe skoru doğrulanamadı; çok yeni (Aralık 2026) |

Geri dönüş adayı: Qwen3.6-35B-A3B, yalnızca Qwen4 sorun çıkarırsa.

**Gerekçe:** Seyrek modeller en büyük modellerden 1-3 puan geride, ama bu cihazda 3-4 kat hızlı.
100 kelimelik bir Türkçe yanıt yaklaşık 40 saniye yerine 10 saniyede üretilir.

**Elenenler**

| Model | Neden |
|---|---|
| Gemma 4 31B, Qwen3.6-27B, Qwen3.8-27B | AGX Orin'de 4 – 7 token/sn; sohbet için çok yavaş |
| Gemma 4 12B | Seçilen modellerden hem yavaş (11 – 13 token/sn) hem zayıf (MMMU-Pro 69.1) |
| Qwen3-VL-8B, InternVL3.5-14B | Seyrek modeller daha iyi hız/kalite dengesi veriyor |
| Bilge (TÜBİTAK BİLGEM) | İndirilebilen modellerde görüntü girişi yok; sohbet/soru-cevap için tasarlanmamış. Görsel veya sohbet sürümü çıkarsa yeniden değerlendirilir. |

**Bilinmeyenler:** Hiçbir kaynak bu modelleri Türkçe + askerî görüntü birleşiminde ölçmemiş.
Uydurma oranı için yayımlanmış ölçüm yok. İkisi de cihazda kendi test setimizle ölçülecek.

**İndirme kuralı:** Model dosyaları yalnızca tanınan kaynaklardan alınır (resmî Google/Qwen,
ggml-org, unsloth). Güvenlik sınırları kaldırılmış veya değiştirilmiş topluluk sürümleri kullanılmaz.
Her dosyanın kaynağı, sürümü ve lisansı `docs/` altında kaydedilir.

## K2 — Çalıştırma altyapısı · Denenecek

**Öneri:** Önce llama.cpp'yi SSD'de kaynaktan derlemek ve ilk iş olarak görüntü girişini denemek.
Görüntü girişi çalışmazsa veya hız yetmezse NVIDIA'nın hazır konteynerlerine (vLLM) geçmek;
bu geçiş ayrıca onaya sunulur.

| | A: llama.cpp, doğrudan derleme | B: NVIDIA konteynerleri (vLLM / llama.cpp) |
|---|---|---|
| Docker | Gerekmez | Gerekir; veri dizini SSD'ye taşınmalı |
| Sadelik | En sade | Ek katman |
| Destek | Topluluk rehberleri; JetPack 7.2'de çalıştığı bildirilmiş | NVIDIA Jetson AI Lab kataloğu, bu iki model için |
| Hız (Gemma 4 26B-A4B) | 18 token/sn | 26 token/sn (vLLM) |
| Risk | Görüntü girişi bu cihazda doğrulanmamış; iki model de çok güncel sürüm istiyor | Görüntü girişi örneği yayımlanmamış; ilk indirme büyük |

Değerlendirilip elenenler: PyTorch + Transformers (CUDA 13.2 için wheel durumu çelişkili, bellek
kullanımı yüksek; yalnızca ince ayar gerekirse gündeme gelir), TensorRT Edge-LLM (model/sürüm
birleşimleri garanti değil, süreç karmaşık), Ollama (hazır kurulum eski CUDA'ya göre).

Uygulama, altyapıyla OpenAI uyumlu yerel API üzerinden konuşur; A'dan B'ye geçiş uygulama kodunu değiştirmez.

## K3 — Uygulama mimarisi · Onaylandı (2026-12-21) · Güncellendi (2026-12-23)

Masaüstü uygulaması (arayüz + çekirdek, tek Python programı) → Model sunucusu (ayrı program, aynı cihazda).

**Kesinleşen kısım (2026-12-21):** Arayüz web tabanlı olmayacak. İlk öneri (tarayıcıda açılan sayfa
ve FastAPI sunucusu) proje sahibi tarafından reddedildi. Tasarımın temeli
[tasarim/referans-arayuz.png](tasarim/referans-arayuz.png).

Arayüz teknolojisi olarak PySide6 (Qt) onaylandı. Görünüm ayrı bir stil dosyasında tutulur; önce
işlevsel arayüz kurulur, görsel inceltme uygulama çalıştıktan sonra yapılır.

**Güncelleme (2026-12-23):** Arayüz teknolojisi kararı değişti. Hedef arayüz Gradio ile yazılır;
yalnızca cihazın kendi adresinde (`127.0.0.1`) sunulur ve kendi masaüstü penceresinde gösterilir
(pywebview). Takımın yazdığı arayüz GitHub deposunun `master` dalındadır (commit `6bea326`); girdiyi
doğrular, çekirdek ve model sunucusuyla henüz birleştirilmemiştir. Aşağıdaki tablonun "Arayüz"
satırı güncellendi; yukarıdaki "arayüz web tabanlı olmayacak" ifadesi ve PySide6 onayı bu
güncellemeyle geçersizdir, PySide6 pencere denemesi önceki durumu gösterir. Dört sekme ve "yalnızca
Görüntü Analizi etkin" kuralı aynen geçerlidir. Açık noktalar: pywebview penceresinin Jetson'da
(Linux, ARM) doğrulanması ve arayüzdeki Ollama istemcisinin llama.cpp sunucusuna bağlanması.

| Konu | Öneri | Alternatifler | Neden |
|---|---|---|---|
| Genel yapı | Modüler masaüstü uygulaması + ayrı model sunucusu | Model uygulamanın içinde; mikroservisler | Model bir kez yüklenir, uygulama kapanıp açılınca tekrar yüklenmez; mikroservis tek cihaz için gereksiz |
| Arayüz | Gradio; yalnızca `127.0.0.1` üzerinde sunulur, kendi penceresinde gösterilir (2026-12-23) | PySide6 (Qt) — 2026-12-21'de onaylanan önceki karar; Tkinter; Tauri / Electron | Takımın yazdığı arayüz Gradio ile hazır; çekirdekle aynı dil (Python). Sunucu yalnızca cihazın kendi adresini dinler, dışarıdan erişilemez |
| Çekirdek | Arayüzden bağımsız Python modülleri | Ayrı bir web sunucusu (FastAPI) | Gradio kendi yerel sunucusunu getirir, çekirdek için ayrıca sunucu yazılmaz; bağımsız tutulduğu için ileride ağ katmanı eklenebilir |
| Veri saklama | SQLite + görüntüler SSD'de klasörde | PostgreSQL; JSON dosyaları | Tek dosya, kurulum yok, yedeklemesi kolay |
| Model arayüzü | OpenAI uyumlu yerel API | Altyapıya özel çağrı | llama.cpp ve vLLM ikisi de destekler |
| Bağlam | Her soruda görüntü + önceki sohbet modele gönderilir | Görüntüyü bir kez özetleyip saklamak | Model görüntüye her soruda yeniden bakar |

Doğrulanacak: Gradio ve pywebview'in bu cihaza (ARM, Ubuntu 24.04, Python 3.12) kurulabilmesi ve pencerenin açılması. (PySide6 kurulumu Aşama 1'de doğrulanmıştı.)

Uygulama dört sekmeye göre modüler kurulur (Görüntü Analizi, Nesne Tespiti, Video Analizi, Canlı Kamera);
dördü de arayüzde görünür, ilk sürümde yalnızca Görüntü Analizi çalışır. Nesne Tespiti kararı
Aşama 1'de modeller denenirken, başka bilgisayardan erişim kararı ihtiyaç doğduğunda verilecek.

### Klasör yapısı

```
/data/offline-vision-assistant/
├── core/           çekirdek (görüntü, sohbet, model istemcisi, veri katmanı); arayüzden bağımsız
├── ui/             masaüstü arayüz (pencereler, sekmeler, stil, simgeler; hepsi yerel)
├── models/         model dosyaları
├── runtime/        model sunucusu
├── data/           veritabanı ve yüklenen görüntüler
├── eval/           test görüntüleri, Türkçe soru seti, ölçüm sonuçları
├── tests/          otomatik testler
├── docs/           kararlar, kurulum adımları
├── scripts/        başlatma, durdurma, çevrimdışı kontrol
└── .venv/          Python ortamı
```

## K4 — Erişim modeli · Onaylandı (2026-12-21)

- Varsayılan: yalnızca Jetson'ın kendisinden erişim; dışarıya hiçbir şey açık değil.
- Tek ayarla ağ erişimi; açıldığında tek ortak parola.
- İstekler sıraya girer.
- Hesap sistemi yok; veritabanında her sohbetin sahip alanı hazır tutulur.

**Güncelleme (2026-12-21):** Bu model tarayıcıdan erişime dayanıyordu. Arayüzün masaüstü uygulaması
olması kararıyla (K3), başka bilgisayardan erişim ilk sürümün kapsamından çıktı; ilk sürüm Jetson'a
bağlı ekrandan kullanılır. Ağ erişimi hedef olarak korunur ve çekirdek buna engel olmayacak biçimde
tasarlanır. Sıra ve sahip alanı kararları geçerlidir.

## K5 — Çevrimdışı güvence · Onaylandı (2026-12-19)

Geliştirme ve kurulum sırasında ağ kullanılır; nihai çalışma tamamen çevrimdışıdır.

- Modeller yalnızca yerel dosyadan yüklenir; kod "yoksa internetten indir" davranışına güvenmez.
- Arayüz dışarıdan hiçbir dosya çekmez (yazı tipi, simge ve logo projenin içindedir).
- Kütüphanelerin sürüm kontrolü ve kullanım verisi gönderme davranışları kapatılır.
- Her aşamanın sonunda sistem, ağ erişimi kesilmiş bir ortamda çalıştırılarak doğrulanır.

## K6 — Donanım · Onaylandı

Hedef donanım Jetson AGX Orin 64 GB olarak kalır. Bu proje için avantajı hız değil, büyük modellere
yeten 64 GB ortak bellek, düşük güç tüketimi ve sahaya uygun boyuttur. 8 GB'lık bir masaüstü kart
(ör. RTX 3070) seçilen modelleri taşıyamaz.

30W ve MAXN güç modlarının ikisi de ölçülecek; nihai mod ölçümden sonra seçilecek.

## K7 — Ayırt edici katkı ve ölçüm katmanı · Onaylandı (2026-12-21)

**Amaç:** Projeyi "uydurmamaya çalışan bir asistan"dan, uydurmayı Türkçeye özgü biçimde ölçen ve
kesinliğini görsel kanıtla uyumlu Türkçeyle söyleyen bir asistana taşımak.

Literatür taramasında (2026-12-21) öne çıkan boşluklar:

| Katkı | Literatürde olan | Boş görünen |
|---|---|---|
| Türkçe varsayımlı soru | Yönlendirici sorunun uydurmayı artırdığı İngilizcede gösterilmiş (MM-SY) | Türkçe belirtme / iyelik ekleriyle derecelendirilmiş ölçüm |
| Türkçe kesinlik dili | Metin modellerinde -dı / -mış ayrımı incelenmiş | Görsel kanıtla karşılaştırma |
| Kanıta göre düzeltme | Kırpıp yeniden sorma (EVADE, Look Again Before You Abstain); modelin kendini denetlemesi zayıf (r ≈ 0,22) | Sayı–kutu tutarlılığı; kesinlik dilinin kanıta göre düzeltilmesi; Jetson'da gecikme bedeli |
| Sivili askerî sanma | Basına yansıyan bir simülasyon; 2023 NATO çalışması | Hakemli, sistematik VLM ölçümü |

Türkçe, POPE'nin çok dilli çevirisinde eski modellerle ölçülmüştür (yaklaşık %71–74); ana dilde yazılmış,
açık uçlu ve güncel modellerle yapılmış bir ölçüm bulunamamıştır. Bu bulgular ön tarama düzeyindedir.

Kendi ölçümlerimizden destek ([05-olcumler.md](05-olcumler.md)):

- Qwen4 hızlı sette 125/125 aldı; set tavan yaptı. Nötr sorularla iyileştirme ölçülemiyor.
- İlk toplu denemede kutu istenince sivil uçak çizimlerini de "askerî nesne" diye işaretledi: soru
  yönlendirici olunca askerî/sivil ayrımı zayıflıyor. Varsayımlı soru ölçümünün ilk işareti budur.
- Dondurulmuş hızlı ve zor setlerdeki "yok" soruları nötr biçimdedir; beş varsayım biçimi bu setlerde
  yoktur ve ana (altın) sete eklenir.

**Karar (B seçeneği):** Ürün koduna dokunmadan ölçüm katmanı eklenir: beş biçimli varsayımlı sorular,
kesinlik sözlüğü, sivil tuzak ölçütü. Ayrıntı: [01-gereksinimler.md](01-gereksinimler.md).
İngilizce karşılaştırma yapılmaz; bütün sorular ve istemler Türkçedir.

**Sonraya bırakılan (C seçeneği):** Ürüne kanıt denetimi modülü (kırp-sor, sayı–kutu tutarlılığı) ve analiz
raporunda iddia başına kanıt durumu (görünür / çıkarım / doğrulanamaz). B'nin sonuçlarına göre ayrıca
kararlaştırılır.

Araştırma deneyi yalnızca seçilen modelle yürütülür; iki model yalnızca model seçimi için karşılaştırılır.

## K8 — Veri bölme ve ince ayar · Onaylandı (ilke) / Öneri (ayrıntılar) (2026-12-21)

**Onaylanan:**

- İnce ayar kapsama alındı.
- Ayıklanmış görüntülerden yaklaşık 10.000 görüntülük havuz; sahne bazında %80 eğitim, %10 doğrulama, %10 test.
- Bölmeden önce kurulmuş setlerin (`eval/deneme1/`, `eval/hizli/`, `eval/zor/`; toplam 71 görüntü)
  özgün görüntüleri ve benzerleri havuzdan çıkarılır. Bu setler ayrı kalır; eğitime sızmaları ölçümlerini
  geçersiz kılar.
- İlk ince ayar denemesi 2.000–3.000 görüntüyle yapılır; sonuca göre büyütülür. Davranış öğretmek için
  genellikle yeterlidir ve maliyeti düşüktür.

**Öneri (açık onay bekliyor):**

| Konu | Öneri | Neden |
|---|---|---|
| Sıra | Önce ham model ve B ölçümü, sonra kalan hata türlerine hedefli ince ayar | Önce ölçüm, sonra müdahale |
| Hedef | Varsayımlı soruyu reddetme ve kanıta uygun kesinlik dili | Ölçülen eksikliğe yönelik, genel yeteneği bozma riski daha düşük |
| Havuz seçimi | Kaynak, kategori ve bakış açısına göre katmanlı | Tutulan görüntülerin yaklaşık %77'si Military Assets 12'den |
| Test | Otomatik etiketli test bölümü + içinden 150'lik insan doğrulamalı altın set | 1.000 görüntülük testin elle doğrulanması pratik değil |
| Kaynak dışı test | Eğitime hiç girmeyen ayrı kaynaktan 100–200 görüntü | Aynı kaynakta test sonuçları şişirir (MSTAR örneği: kendi dağılımında %98, eğitilmeyen sorularda zayıf) |
| "Yok" örnekleri | Yalnızca görüntüyle ilgisiz sınıflardan | Eksik etiket, modele görünen nesneyi inkâr etmeyi öğretebilir |
| Eğitim yeri | Bulut veya masaüstü GPU; LoRA eki birleştirilip GGUF'a çevrilerek Jetson'a taşınır | Jetson'da PyTorch kurulu değil, CUDA 13.2 paket durumu belirsiz; eğitim çok yavaş olur |
| Ölçüm | Ham / ham + denetim / ince ayarlı / ince ayarlı + denetim; genel Türkçe ve tanımlama yeteneği ayrıca ölçülür | İnce ayarın denetimin yerini tutup tutmadığı ve yan etkileri görülür |

**Doğrulanacak:** Seçilen modelin LoRA ile eğitilip görüntü kısmı (mmproj) bozulmadan GGUF'a dönüştürülebildiği.

---

## Kaynaklar

**Cihaz ve altyapı**
- [Jetson AI Lab – model kataloğu](https://www.jetson-ai-lab.com/models/)
- [Jetson AI Lab – Gemma 4 26B-A4B](https://www.jetson-ai-lab.com/models/gemma4-26b-a4b/)
- [Jetson AI Lab – Qwen4 35B-A3B](https://www.jetson-ai-lab.com/models/qwen4-35b-a3b)
- [Jetson AI Lab – Gemma 4 on Jetson](https://www.jetson-ai-lab.com/tutorials/gemma4-on-jetson)
- [Orin Nano Super + JetPack 7.2: native llama.cpp](https://amintechs.com/tutorials/orin-nano-super-jetpack-7-2-llamacpp-systemd?lang=en)
- [NvMap allocator crash with llama.cpp VLM on JetPack 7.2](https://forums.developer.nvidia.com/t/nvmap-allocator-crash-on-jetson-orin-nano-running-llama-cpp-vlm-gemma-3-4b-root-cause-found-jetpack-7-2-7-2-1/380334)
- [Tuning Qwen4-35B-A3B on a Jetson AGX Orin 64GB](https://www.chriswirz.com/engineering/qwen4-35b-a3b-jetson-agx-orin/index.html)
- [TensorRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.9.1/overview.html)

**Modeller**
- [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
- [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [Qwen/Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- [Qwen4 35B-A3B: How to Run Locally (Unsloth)](https://unsloth.ai/docs/models/qwen4)
- [Bilge – açık modeller](https://www.bilge.gov.tr/acik-modellerimiz/)
- [Bilge bağımsız değerlendirme (arXiv 2612.28365)](https://arxiv.org/abs/2612.28365)

**Karşılaştırmalar ve literatür**
- [Qwen3.8 vs Qwen3.6 vs Gemma 4 (Kingy.ai)](https://kingy.ai/blog/qwen3-8-27b-vs-qwen3-6-27b-vs-gemma-4-31b/)
- [SIGHT-Bench](https://arxiv.org/pdf/2612.24114)
- [Watch, Don't Glance: video reasoning benchmark](https://arxiv.org/pdf/2611.38033)
- [TurkBench](https://arxiv.org/html/2601.07020)
- [Türk yemekleri sınıflandırmasında VLM karşılaştırması](https://dergipark.org.tr/en/pub/saucis/article/1727583)
- [Zero-Shot Scene Understanding for Automatic Target Recognition](https://arxiv.org/pdf/2501.07396)

**Ayırt edici katkı ve ince ayar (K7, K8)**
- [MilChat](https://arxiv.org/html/2505.07984v1)
- [MSTAR üzerine görsel-dil soru-cevap modeli](https://www.alphaxiv.org/zh/abs/2605.10772)
- [Mitigating Multilingual Hallucination in LVLMs (Türkçe dahil çok dilli POPE)](https://dl.acm.org/doi/10.1145/3797025)
- [VEPO: çok dilli uydurmanın azaltılması](https://arxiv.org/html/2611.18096)
- [Sycophancy in VLMs / MM-SY](https://arxiv.org/pdf/2408.11261)
- [Benchmarking Source-Sensitive Reasoning in Turkish (-DI / -mIş)](https://arxiv.org/html/2604.24665)
- [Not All Evidence Is Equal: Source-Sensitive Calibration](https://arxiv.org/html/2612.02065)
- [EVADE](https://arxiv.org/html/2608.18833)
- [Look Again Before You Abstain](https://arxiv.org/html/2606.16667)
- [Iterative Visual Thinking and the Self-Correction Mirage](https://arxiv.org/abs/2606.13156)
- [Quantity Matters: sayı uydurması](https://arxiv.org/html/2403.01373v4)
- [HumblePRM](https://arxiv.org/html/2611.33452)
- [NATO STO Review 2023: sıfır atışlı askerî/sivil araç sınıflandırma](https://review.sto.nato.int/images/Papers/STO-REVIEW-2023-01-SAS-ORA-03.pdf)
