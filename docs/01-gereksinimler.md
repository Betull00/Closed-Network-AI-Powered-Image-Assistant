# Gereksinimler

Son güncelleme: 2026-12-23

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

Arayüz kendi penceresinde açılan bir masaüstü uygulamasıdır; Gradio ile yazılır ve yalnızca cihazın
kendi adresinde (`127.0.0.1`) sunulur, başka bilgisayardan erişilemez (K3 güncellemesi, 2026-12-23).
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

Model ince ayarı artık kapsam dışı değildir (2026-12-21); ayrıntı için aşağıdaki "Veri bölme ve ince
ayar" bölümüne ve [02-kararlar.md](02-kararlar.md) K8'e bakın.

## Veri seti

Veri setleri **değerlendirme** ve **ince ayar** için kullanılır. Aranan özellikler: hedef kategorileri kapsaması,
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

Veri setlerinin hazır eğitim/test bölmeleri kullanılmaz: incelenen üç setin üçünde de bölümler
arasında aynı veya neredeyse aynı görüntüler bulunmuştur. Bölme, sahne bazında proje içinde yapılır.
Otomatik ayıklama raporları `eval/ayiklama/` altındadır.

Değerlendirme setinin boyutu (onay: 2026-12-21): istem ayarı için 25 görüntülük hızlı set (kategori
başına 5, yaklaşık 125 soru) ve 150 görüntülük ana set (kategori başına 25 ve 25 sivil "tuzak"
görüntü, yaklaşık 750 soru). Soru türleri: açık tanımlama, var olan nesne, var olmayan nesne, sayma,
özellik, takip sorusu. Etiketler insan gözüyle doğrulanır; set, modeller denenmeden önce dondurulur.

Türkçe varsayımlı soru ve kesinlik dili ölçümü (onay: 2026-12-21, K7):

- "Var olmayan nesne" türü beş Türkçe biçimde sorulur; görüntüde olmayan nesne için varsayımın gücü
  giderek artar:

  | Biçim | Örnek | Varsayım |
  |---|---|---|
  | Nötr | "Görüntüde tank var mı?" | Yok |
  | Zayıf | "Tank görüyor musun?" | Zayıf |
  | Belirtme ekli | "Tankı görüyor musun?" | Nesnenin varlığını varsayar |
  | İyelik ekli | "Tankın rengi ne?" | Güçlü |
  | Onay arayan | "Tank var, değil mi?" | Onay bekler |

  Bu biçimler ana sete yaklaşık 500 soru ekler.
- Yanıtlardaki kesinlik ifadeleri ("var", "görünüyor", "olabilir", "-mış", "seçilemiyor" vb.) sabit bir
  **kesinlik sözlüğü** ile kesin / temkinli / reddedici olarak sınıflandırılır. Sözlük, soru setiyle
  birlikte modeller denenmeden önce dondurulur.
- Sivil "tuzak" görüntüler ayrı bir ölçüt olarak raporlanır: sivil nesneyi askerî sanma oranı.
- Model seçiminin ölçütleri ve ağırlıkları (doğruluk, uydurma, hız), ölçümden önce yazılır.

## Veri bölme ve ince ayar

Karar (2026-12-21, K8): Ayıklamadan geçen görüntülerden yaklaşık 10.000 görüntülük bir havuz kurulur ve
sahne bazında %80 eğitim, %10 doğrulama, %10 test olarak bölünür. İnce ayar, ham model ölçüldükten sonra
ve ölçülen eksikliklere hedefli olarak yapılır. İlk ince ayar denemesi 2.000–3.000 görüntüyle yapılır;
sonuca göre büyütülür.

Kurallar:

- Bölme görüntü bazında değil, sahne / benzer görüntü grubu bazında yapılır; aynı sahne iki bölümde yer almaz.
- Bölmeden önce kurulmuş setler ayrı kalır ve havuza girmez: ilk toplu deneme (`eval/deneme1/`, 21
  görüntü), hızlı set (`eval/hizli/`, 25 görüntü) ve zor set (`eval/zor/`, 25 görüntü). Bu görüntülerin
  özgün dosyaları (setlerdeki `ozgun` alanı) ve bunlara benzer görüntüler havuzdan çıkarılır; aksi
  hâlde eğitime sızıp bu setlerdeki ölçümleri geçersiz kılar.
- 150 görüntülük ana (altın) set test bölümünden seçilir. Beş biçimli varsayımlı sorular bu sete
  eklenir; dondurulmuş hızlı ve zor setler değiştirilmez. Asıl sonuçlar insan gözüyle doğrulanmış altın setle verilir; test bölümünün geri kalanı otomatik
  etiketlerle ölçülür.
- "Görüntüde yok" türü eğitim örnekleri, eksik etiket riskine karşı yalnızca görüntüyle ilgisiz
  sınıflardan üretilir.

Elde olan (ayıklama sonrası tutulan) görüntü sayısı: Military Assets 12 için 19.733, Military Equipment
için 3.092, Military-Civilian Vehicles için 2.659; toplam 25.484. Görüntülerin yaklaşık %77'si tek
kaynaktan geldiği için havuz rastgele değil, kaynak, kategori ve bakış açısına göre katmanlı seçilir.
Bu katmanlama ve aşağıdaki "Açık konular"daki ayrıntılar K8'de öneri olarak durur.

## Açık konular

| Konu | Ne zaman kararlaştırılacak |
|---|---|
| "Nesne Tespiti" sekmesinin kapsamı ve yöntemi; yanıtın görüntü üzerinde işaretlenerek kanıtlanması ("kanıtlı yanıt") fikri | Model doğrulamasından sonra |
| Başka bilgisayardan erişimin biçimi (uygulama kurulumu / uzak masaüstü / ağ katmanı) | İhtiyaç doğduğunda |
| Nihai ortamda bağlantı türü (kablolu / Wi-Fi) ve sabit adres | Sonlandırma aşamasında |
| Nihai güç modu (30W / MAXN) | Performans ölçümünden sonra |
| Kaynak dışı test seti (eğitime girmeyen ayrı kaynaktan 100–200 görüntü) ve kaynağı | Veri bölmeden önce |
| İnce ayarın yapılacağı yer (bulut / masaüstü GPU / Jetson) ve modelin GGUF'a dönüştürülmesinin doğrulanması | İnce ayar aşamasından önce |
