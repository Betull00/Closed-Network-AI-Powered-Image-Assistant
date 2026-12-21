# Gereksinimler

Son güncelleme: 2026-12-21

Bu belge, proje tanıtım raporundan ve sonrasındaki görüşmelerden çıkarılan gereksinimleri toplar.
Kararların gerekçeleri için [02-kararlar.md](02-kararlar.md) dosyasına bakın.

## Amaç

Savunma sanayii alanındaki fotoğrafları analiz eden, kullanıcının bu görüntüler hakkında
Türkçe doğal dilde soru sorabildiği ve yanıtları tamamen yerel üreten bir asistan.
Hedef donanım NVIDIA Jetson AGX Orin; nihai çalışma ortamı internetsiz kapalı ağdır.

## Fonksiyonel gereksinimler

| No | Gereksinim |
|---|---|
| F1 | Kullanıcı sisteme görüntü (JPG/PNG) yükleyebilir. |
| F2 | Yüklenen görüntü için sistem otomatik bir genel açıklama üretir (nesneler ve sahne). |
| F3 | Kullanıcı görüntü hakkında Türkçe soru sorar, sistem Türkçe yanıt verir. |
| F4 | Aynı görüntü hakkında art arda soru sorulabilir; önceki sorular ve yanıtlar bağlam olarak korunur. |
| F5 | Sistem görüntüde bulunmayan bilgiyi kesinmiş gibi sunmaz; emin olmadığında bunu söyler. |
| F6 | Görüntüler, sohbetler ve analiz sonuçları yerel diskte saklanır ve sonradan açılabilir. |
| F7 | Yanıt üretilirken kullanıcıya akarak gösterilir. |
| F8 | Aynı anda gelen istekler sıraya alınır; bekleyen kullanıcı sırada olduğunu görür. |
| F9 | Arayüz, tek tıkla sorulabilen hazır Türkçe sorular önerir. |
| F10 | Görüntü dosyadan seçilerek, sürüklenerek veya panodan yapıştırılarak yüklenebilir. |
| F11 | Bir sohbet kopyalanabilir, silinebilir ve dosyaya aktarılabilir. |
| F12 | Arayüz, modelin durumunu (yükleniyor, hazır, yanıt üretiyor) gösterir. |
| F13 | Sistem her görüntü için yapılandırılmış bir Türkçe analiz raporu üretir (nesne türleri, sayılar, ortam, dikkat çeken ayrıntılar); rapor dosyaya aktarılabilir. (Onay: 2026-12-21) |

## Arayüz

Arayüz **web tabanlı değildir**; kendi penceresinde açılan bir masaüstü uygulamasıdır.
Tasarımın temeli proje sahibinin verdiği referans görseldir:
[tasarim/referans-arayuz.png](tasarim/referans-arayuz.png). Marka adı NEXORAI'dir ve proje
sahibine aittir; logo geliştirilebilir.

Tasarımdaki dört sekmenin ilk sürümdeki durumu:

| Sekme | İlk sürüm |
|---|---|
| Görüntü Analizi | Etkin |
| Nesne Tespiti | Görünür ama pasif; ayrıca kararlaştırılacak |
| Video Analizi | Görünür ama pasif; sonraki aşama |
| Canlı Kamera | Görünür ama pasif; sonraki aşama |

### Kapsanan görüntü kategorileri

Askerî araçlar, askerî personel, askerî ekipmanlar, silah sistemleri, hava araçları.

Tanıma düzeyi **tür düzeyidir** ("tank", "zırhlı personel taşıyıcı", "helikopter").
Kesin model adı ("Leopard 2A4") bir gereksinim değildir.

## Fonksiyonel olmayan gereksinimler

| No | Gereksinim |
|---|---|
| N1 | Çalışma anında internet bağlantısı gerekmez; hiçbir veri cihaz dışına gönderilmez. |
| N2 | Sistem Jetson AGX Orin (64 GB) üzerinde çalışır. |
| N3 | Hız ve doğruluk birlikte, donanımın elverdiği en iyi düzeyde olmalıdır. Sabit bir rakam belirlenmedi; denge ölçümle bulunacak. |
| N4 | Projeyle ilgili her şey (kod, modeller, veriler, ortamlar, önbellekler) SSD'de `/data/offline-vision-assistant` altında durur. |
| N5 | Kullanılan model, veri seti ve bileşenlerin lisansları doğrulanır ve belgelenir. Proje araştırma amaçlıdır; ticari lisans şart değildir. |
| N6 | Yapı sade, modüler ve belgelenmiş olmalıdır; gereksiz teknoloji kullanılmaz. |
| N7 | Her aşama, çalışan bir çıktı ve test sonucuyla tamamlanır. |

## Erişim ve kullanıcılar

- Kullanıcılar arasında gizlilik ayrımı yoktur; kişiye özel hesap sistemi kapsam dışıdır.
- İlk sürümde uygulama Jetson'ın kendisinde, cihaza bağlı ekrandan kullanılır.
- Aynı kapalı ağdaki başka bilgisayarlardan erişim (ortak parolayla) hedef olarak durur, ancak
  masaüstü arayüz kararı nedeniyle ilk sürümün kapsamında değildir. Çekirdek, arayüzden bağımsız
  tutulur; böylece bu erişim sonradan çekirdeği değiştirmeden eklenebilir.
- Veritabanı, ileride hesap eklenebilmesi için her sohbetin bir sahibi olacak biçimde tasarlanır.

## Kapsam dışı

| Konu | Durum |
|---|---|
| Termal / kızılötesi görüntü | Kesinlikle yok |
| Video dosyaları ve canlı kamera | İlk sürümde yok; çok sonraki bir aşamada değerlendirilebilir |
| Kişiye özel kullanıcı hesapları | Yok |
| Kesin model adı tanıma | Gereksinim değil |
| Model ince ayarı (fine-tuning) | Yalnızca değerlendirme sonucu yetersiz çıkarsa ayrıca kararlaştırılır |

## Veri seti

Veri setleri önce **değerlendirme** için kullanılır. Aranan özellikler: hedef kategorileri kapsaması,
doğrudan indirilebilir olması, lisansının açık ve doğrulanabilir olması.

İndirme koşulu (2026-12-21 güncellemesi): ücretsiz hesapla oturum açmayı gerektiren kaynaklar
(Kaggle, Roboflow, Hugging Face) kabul edilir; bunları proje sahibi kendi tarayıcısından indirir.
Özel izin başvurusu veya e-posta yazışması gerektiren kaynaklar kabul edilmez. Her kaynağın lisansı
ayrıca doğrulanır ve `eval/KAYNAKLAR.md` içinde kaydedilir.

Bakış açısı (2026-12-21 kararı): İHA görüntüleri kapsam içindedir; uydu görüntüleri kapsam dışıdır.
Değerlendirme setinde hedeflenen dağılım: yerden çekim yaklaşık %60, İHA (eğik veya tepeden) yaklaşık
%35, uydu yaklaşık %5. Uydu görüntüleri yalnızca modelin sınırını görmek içindir ve puanlamaya
girmez. Sonuçlar bakış açısına göre ayrı ayrı raporlanır. Nesnenin insan gözüyle seçilemediği
kareler (çok uzak, duman içinde) sete alınmaz.

Yayın hedefi yoktur (2026-12-21); bu nedenle görüntülerin yeniden dağıtılabilir lisanslı olması
şart değildir, cihazda değerlendirme için kullanılabilir olmaları yeterlidir.

Veri setlerinin hazır eğitim/test bölmeleri kullanılmaz: incelenen üç setin üçünde de bölümler
arasında aynı veya neredeyse aynı görüntüler bulunmuştur. Bölme, sahne bazında proje içinde yapılır.
Otomatik ayıklama raporları `eval/ayiklama/` altındadır.

Değerlendirme setinin boyutu (onay: 2026-12-21): istem ayarı için 25 görüntülük hızlı set (kategori
başına 5, yaklaşık 125 soru) ve 150 görüntülük ana set (kategori başına 25 ve 25 sivil "tuzak"
görüntü, yaklaşık 750 soru). Soru türleri: açık tanımlama, var olan nesne, var olmayan nesne, sayma,
özellik, takip sorusu. Etiketler insan gözüyle doğrulanır; set, modeller denenmeden önce dondurulur.

## Açık konular

| Konu | Ne zaman kararlaştırılacak |
|---|---|
| "Nesne Tespiti" sekmesinin kapsamı ve yöntemi; yanıtın görüntü üzerinde işaretlenerek kanıtlanması ("kanıtlı yanıt") fikri | Model doğrulamasından sonra |
| Başka bilgisayardan erişimin biçimi (uygulama kurulumu / uzak masaüstü / ağ katmanı) | İhtiyaç doğduğunda |
| Nihai ortamda bağlantı türü (kablolu / Wi-Fi) ve sabit adres | Sonlandırma aşamasında |
| Nihai güç modu (30W / MAXN) | Performans ölçümünden sonra |
