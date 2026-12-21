# Offline Vision Assistant

Kapalı ağda, NVIDIA Jetson AGX Orin üzerinde tamamen yerel çalışan, savunma sanayii
görüntülerini analiz eden ve Türkçe soru-cevap yapan yapay zekâ asistanı.

**Durum:** Aşama 1 (altyapı ve model doğrulaması) sürüyor. Proje iskeleti, Python ortamı, PySide6 ve model sunucusu (llama.cpp) hazır; modeller henüz indirilmedi.

## Belgeler

| Belge | İçerik |
|---|---|
| [docs/01-gereksinimler.md](docs/01-gereksinimler.md) | Fonksiyonel ve fonksiyonel olmayan gereksinimler, kapsam, açık konular |
| [docs/02-kararlar.md](docs/02-kararlar.md) | Cihaz durumu, model seçimi, altyapı, mimari, erişim ve çevrimdışı kararları; kaynaklar |
| [docs/03-yol-haritasi.md](docs/03-yol-haritasi.md) | Aşamalar, adımlar ve bitti sayılma ölçütleri |
| [docs/04-kurulum.md](docs/04-kurulum.md) | Cihazda yapılan kurulumlar, sürümler ve komutlar |

## Temel ilkeler

- Geliştirme çevrimiçi, nihai çalışma tamamen çevrimdışı.
- Projeyle ilgili her şey bu klasörde (SSD) durur.
- Önce analiz ve karar, sonra kod; her aşama test edilmeden bir sonrakine geçilmez.
