# Kurulum Kaydı

Bu belge, cihazda yapılan kurulumları yeniden üretilebilecek biçimde kaydeder.
Tüm yollar `/data/offline-vision-assistant` (SSD) altındadır; sistem ayarlarına dokunulmamıştır.

## Python ortamı (2026-12-21)

```bash
cd /data/offline-vision-assistant
python3 -m venv .venv
export PIP_CACHE_DIR=/data/offline-vision-assistant/.cache/pip
.venv/bin/pip install -r requirements.txt
```

| Bileşen | Sürüm | Not |
|---|---|---|
| Python | 3.12.3 | Sistemde kurulu olan |
| PySide6-Essentials | 6.12.1 | ARM için hazır paket; derleme gerekmedi. Lisans: LGPLv3 |
| shiboken6 | 6.12.1 | PySide6 bağımlılığı |

İndirilen paket çevrimdışı yeniden kurulum için `.cache/wheels/` altında saklanır.

Not (2026-12-23): Arayüz aracı Gradio olarak değişti (K3 güncellemesi). Gradio ve pywebview bu cihaza
henüz kurulmadı; kurulduğunda bu tabloya ve `requirements.txt` dosyasına eklenecek.

Doğrulama: `.venv/bin/python scripts/pencere_denemesi.py` — Qt 6.12.1, X11 üzerinde pencere açıldı,
Türkçe karakterler doğru göründü.

## Model sunucusu: llama.cpp (2026-12-21)

| Alan | Değer |
|---|---|
| Kaynak | https://github.com/ggml-org/llama.cpp |
| Sürüm | v1.2.0 (16 Aralık 2026), commit `7b923e60af99239b876f33c192b736623ab573cf` |
| Lisans | MIT |
| Konum | `runtime/llama.cpp` (kaynak), `runtime/llama.cpp/build/bin` (programlar) |
| Derleyici | GCC 13.3.0, CUDA 13.2.86 |
| Derleme süresi | 29 dakika (6 çekirdek) |

```bash
cd /data/offline-vision-assistant/runtime
git clone --depth 1 --branch v1.2.0 https://github.com/ggml-org/llama.cpp.git llama.cpp
cd llama.cpp
export PATH=/usr/local/cuda/bin:$PATH
cmake -B build -DCMAKE_BUILD_TYPE=Release \
  -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=87 \
  -DCMAKE_CUDA_COMPILER=/usr/local/cuda/bin/nvcc \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_OPENSSL=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_UI=OFF
cmake --build build --config Release -j 6
```

Ayarların gerekçesi:

- `GGML_CUDA=ON`, `CMAKE_CUDA_ARCHITECTURES=87`: GPU hızlandırma, Jetson Orin'e özel.
- `LLAMA_OPENSSL=OFF`: programın internetten dosya indirme yeteneği derlenmez. Model dosyaları ayrıca
  indirilip yerelden verilir. `llama-server` curl veya ssl kitaplıklarına bağlı değildir.
- `LLAMA_USE_PREBUILT_UI=OFF`, `LLAMA_BUILD_UI=OFF`: gömülü web arayüzü indirilmez ve derlenmez;
  arayüzümüz masaüstü uygulamasıdır.

Doğrulama:

```
$ runtime/llama.cpp/build/bin/llama-server --list-devices
Available devices:
  CUDA0: Orin (62813 MiB, 57903 MiB free)
```

## Ağ gözlemi (2026-12-21)

Geliştirme ağında ölçülen indirme hızları: Hugging Face ~7 MB/sn, genel bağlantı ~10 MB/sn,
PyPI ve GitHub ~80-100 KB/sn. Büyük indirmeler planlanırken dikkate alınmalıdır.
