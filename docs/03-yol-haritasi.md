# Geliştirme Yol Haritası

Son güncelleme: 2026-12-23

Kurallar:

- Her aşama, "bitti sayılma ölçütü" karşılanmadan kapanmaz.
- Her aşamaya ve cihazda değişiklik yapan her adıma başlamadan önce onay alınır.
- Her aşamanın sonunda sistem ağ erişimi kesilmiş ortamda da çalıştırılır.

| Aşama | Konu | Durum |
|---|---|---|
| 0 | Analiz ve kararlar | Tamamlandı (2026-12-21) |
| 1 | Altyapı ve model doğrulaması | Sürüyor (adım 1, 2 ve 7 tamam) |
| 2 | Değerlendirme seti ve model seçimi | Başlamadı |
| 2b | Veri bölme ve ince ayar | Başlamadı |
| 3 | Uygulama çekirdeği | Başlamadı |
| 4 | Arayüz ve entegrasyon | Başlamadı |
| 5 | Test ve değerlendirme | Başlamadı |
| 6 | Cihazda sonlandırma | Başlamadı |

---

## Aşama 0 — Analiz ve kararlar

- [x] Raporun analizi, gereksinimlerin çıkarılması
- [x] Cihazın donanım ve yazılım durumunun incelenmesi
- [x] Model araştırması ve iki adayın seçimi
- [x] Erişim modelinin kararlaştırılması
- [x] Uygulama mimarisinin onaylanması (K3)

**Bitti sayılma ölçütü:** [02-kararlar.md](02-kararlar.md) içindeki K3 onaylanmış.

## Aşama 1 — Altyapı ve model doğrulaması

Amaç: uygulama yazmadan önce, bir modelin bu cihazda bir görüntüye Türkçe yanıt verebildiğini kanıtlamak.

1. Proje klasör iskeleti, Python sanal ortamı ve git deposu (SSD'de). — tamamlandı (2026-12-21)
2. llama.cpp'nin SSD'de kaynaktan derlenmesi (CUDA 13.2, Orin için). — tamamlandı (2026-12-21): v1.2.0, GPU görülüyor. Ayrıntı: [04-kurulum.md](04-kurulum.md)
3. Qwen4-35B-A3B'nin indirilmesi; kaynak, sürüm ve lisansın kaydedilmesi. (Sıra 2026-12-21'de değişti: önce Qwen4.)
4. Tek bir görüntüyle Türkçe soru-cevap denemesi (komut satırından).
5. Aynı denemenin Gemma 4 26B-A4B ile tekrarı.
6. İlk hız ve bellek ölçümü (30W ve MAXN).
   Bu sırada modellerin nesne konumu (kutu) verip veremediği de denenir; Nesne Tespiti kararı buna göre verilir.
7. PySide6'nın bu cihaza kurulabildiğinin ve boş bir pencere açabildiğinin doğrulanması. — tamamlandı (2026-12-21): PySide6 6.12.1, Qt 6.12.1, X11 üzerinde pencere açıldı, Türkçe karakterler doğru.

**Karar noktası:** Görüntü girişi çalışmazsa veya hız yetersizse NVIDIA konteynerlerine geçiş onaya sunulur (K2).

**Bitti sayılma ölçütü:** İki model de bir test görüntüsüne Türkçe, anlamlı yanıt veriyor; hız ve bellek rakamları kaydedilmiş; PySide6 penceresi açılıyor.

## Aşama 2 — Değerlendirme seti ve model seçimi

1. Lisansı uygun, hesap gerektirmeyen veri setlerinin araştırılması ve onaya sunulması.
2. Yaklaşık 10.000 görüntülük havuzun katmanlı seçimi ve sahne bazında %80 / %10 / %10 bölme (K8).
   Daha önce kurulmuş setlerin (`eval/deneme1/`, `eval/hizli/`, `eval/zor/`) görüntüleri ve benzerleri
   havuzdan çıkarılır. Altın set test bölümünden seçilir.
3. Beş kategoriden test setleri (görüntüler + Türkçe sorular + beklenen yanıtlar):
   hızlı set (25 görüntü, 125 soru) — tamamlandı ve donduruldu (2026-12-21);
   zor set (25 görüntü, 125 soru: küçük, kalabalık, gizli, İHA, sivil tuzak) — tamamlandı ve donduruldu (2026-12-21);
   ana (altın) set (150 görüntü) — yapılacak.
4. "Görüntüde olmayan şey" soruları, beş Türkçe varsayım biçimiyle (K7); yalnızca ana sete eklenir,
   dondurulmuş setler değiştirilmez.
5. Kesinlik sözlüğü ve model seçim ölçütlerinin (ağırlıklarıyla) yazılması; soru seti ve sözlüğün dondurulması.
6. İki modelin aynı setle ölçülmesi: doğruluk, uydurma oranı, varsayım biçimine göre uydurma, kesinlik
   dili–doğruluk uyumu, sivili askerî sanma oranı, Türkçe kalitesi, hız, bellek.
7. Sonuç tablosu ve tek modelin seçimi.

**Bitti sayılma ölçütü:** Soru seti ve sözlük ölçümden önce dondurulmuş; ölçüm sonuçları `eval/` altında;
nihai model birlikte seçilmiş.

## Aşama 2b — Veri bölme ve ince ayar

Amaç: Aşama 2'de ölçülen eksikliklere (özellikle varsayımlı soruya boyun eğme ve kanıta uymayan kesinlik
dili) hedefli ince ayar. Ayrıntılar K8'de öneri olarak durur; aşamaya başlamadan önce onaylanır.

1. Kaynak dışı test setinin (100–200 görüntü) belirlenmesi.
2. Eğitim yeri kararı ve küçük bir denemeyle LoRA → birleştirme → GGUF → Jetson'da görüntü girişi zincirinin doğrulanması.
3. Eğitim bölümünden Türkçe soru-cevap verisinin üretilmesi ("yok" örnekleri yalnızca ilgisiz sınıflardan).
4. İlk ince ayar denemesi (2.000–3.000 görüntü).
5. Ölçüm: ham / ince ayarlı model, altın set, kaynak dışı test ve genel Türkçe/tanımlama soruları.
6. Sonuca göre büyütme, durdurma veya ince ayarlı modelin benimsenmesi.

**Bitti sayılma ölçütü:** İnce ayarlı model Jetson'da çevrimdışı çalışıyor; altın sette ve kaynak dışı
testte ham modelle karşılaştırması kaydedilmiş; benimsenip benimsenmeyeceği birlikte kararlaştırılmış.

## Aşama 3 — Uygulama çekirdeği

1. Model sunucusuyla konuşan istemci katmanı.
2. Görüntü yükleme, doğrulama ve saklama.
3. Sohbet mantığı: otomatik ilk açıklama, çok turlu bağlam, akan yanıt.
4. Veritabanı (sohbetler, mesajlar, görüntüler; sahip alanı hazır).
5. İstek sırası.
6. Uydurmayı azaltan Türkçe sistem istemi.
7. Otomatik testler (model olmadan, sahte yanıtlarla).

**Bitti sayılma ölçütü:** Çekirdek, arayüz olmadan (komut satırından) görüntü alıp art arda soruları yanıtlıyor; testler geçiyor.

## Aşama 4 — Arayüz ve entegrasyon

Temel: [tasarim/referans-arayuz.png](tasarim/referans-arayuz.png).

Durum (2026-12-23): Arayüz Gradio ile yazıldı (K3 güncellemesi; GitHub deposunun `master` dalı). Kalan iş
entegrasyondur: arayüzün çekirdeğe ve llama.cpp sunucusuna bağlanması, `main` dalıyla birleştirilmesi ve
pencerenin Jetson'da doğrulanması.

1. Ana pencere, üst şerit, tema ve dört sekmeli çalışma alanı (yalnızca Görüntü Analizi etkin).
2. Görüntü paneli: dosyadan seçme, sürükleyip bırakma, panodan yapıştırma.
3. Asistan paneli: önerilen sorular, akan yanıtlı sohbet, kopyala / sil / dosyaya aktar.
4. Geçmiş listesi ve "yeni analiz".
5. Model durumu ve sıra göstergesi.
6. Logo ve simgeler (hepsi yerel; logo için öneriler onaya sunulur).
7. Başlatma ve durdurma betikleri, masaüstü kısayolu.

**Bitti sayılma ölçütü:** Raporun üç kullanım senaryosu masaüstü uygulamasında uçtan uca çalışıyor.

## Aşama 5 — Test ve değerlendirme

1. Tam değerlendirme setiyle uçtan uca ölçüm.
2. Yanlış ve uydurma yanıtların incelenmesi; sistem isteminin iyileştirilmesi.
3. Uzun sohbetlerde bellek ve hız davranışı.
4. 30W ve MAXN karşılaştırması; nihai güç modunun seçimi.

**Bitti sayılma ölçütü:** Sonuç raporu yazılmış; bilinen sınırlar belgelenmiş.

## Aşama 6 — Cihazda sonlandırma

1. Model sunucusunun açılışta otomatik başlatılması.
2. Uygulamanın tek tıkla açılması (masaüstü kısayolu).
3. Model sunucusunun yalnızca yerel adresi dinlediğinin doğrulanması.
4. Ağ tamamen kapalıyken tam kullanım testi.
5. Kurulum ve kullanım belgeleri.
6. Raporun on başarı kriterinin tek tek doğrulanması.

**Bitti sayılma ölçütü:** On başarı kriterinin hepsi kanıtıyla işaretlenmiş.

---

## Sonraki aşamalar için notlar (kapsam dışı)

- Nesne Tespiti sekmesi (seçilen modelin kutu çıktısı verebildiği doğrulanırsa ek model gerekmeyebilir).
- Video Analizi ve Canlı Kamera sekmeleri.
- Aynı kapalı ağdaki başka bilgisayarlardan erişim.
- Kişiye özel kullanıcı hesapları.
- Kanıt denetimi modülü ve analiz raporunda iddia başına kanıt durumu (K7, C seçeneği; Aşama 2 sonuçlarına göre).
- Bilge'nin görsel veya sohbet sürümü çıkarsa yeniden değerlendirme.
