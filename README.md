# NEXORAI

**Offline Intelligent Vision Workstation**  
**Kapalı Ağda Çalışan Görüntü Analiz Platformu**

NEXORAI, Python ve Gradio ile oluşturulmuş, yerel makinede çalışan modüler bir görüntü işleme arayüzü prototipidir. Uygulama; görüntü, nesne tespiti, video ve kamera senaryoları için ayrı çalışma alanları ile modüle göre değişen bir Analiz Asistanı arayüzü sunar.

> Arayüzdeki modül adları ve örnek sorular, ilgili analiz modellerinin etkin olduğu anlamına gelmez. Mevcut Gradio gönderme akışı girdileri doğrular; doğrulamadan sonra gerçek bir model yanıtı üretmez.

## Projenin amacı ve yaklaşımı

Proje, kapalı ağda kullanılabilecek bir görüntü analizi iş istasyonunun uygulama ve kullanıcı arayüzü temelini oluşturur. Gradio sunucusu `127.0.0.1:7870` adresine bağlanır ve `share=False` ile başlatılır. Bu ayarlar arayüzü makinenin yerel döngü arabiriminde sunar; diğer cihazlardan erişim yapılandırılmamıştır.

Depoda yerel bir Ollama adresi için yapılandırma ve ayrı bir istemci kodu bulunur. Ancak `app.py` içindeki Gradio analiz callback’i `process_request` fonksiyonunu kullanır; bu akış görsel ve soruyu doğrular, ardından model yanıtının alınamadığını bildirir. Dolayısıyla arayüzden gerçek VLM analizi yapıldığı varsayılmamalıdır. Tam çevrimdışı kullanım, gerekli tüm servis ve modellerin yerel olarak hazır olmasına bağlıdır.

## Teknolojiler ve araçlar

- **Python** — uygulama ve yardımcı servis kodları
- **Gradio 6.30.0** — Blocks tabanlı web arayüzü, bileşenler ve callback’ler
- **PyWebView 6.2.1** — Windows’ta Gradio arayüzünü masaüstü penceresinde açma
- **Pillow 12.3.0** — görüntü dosyalarının doğrulanması ve metadata okunması
- **PyYAML 6.x** — YAML yapılandırmasının yüklenmesi
- **pytest 8.x–9.x** — test paketi

Sürüm aralıkları `requirements.txt` dosyasında tanımlıdır.

## Uygulama altyapısı ve sorumluluk alanı

Bu README, NEXORAI’nin uygulama altyapısı ve arayüz katmanını açıklar:

- Gradio Blocks bileşen ağacının ve dört modül panelinin oluşturulması
- Modül navigasyonu, modüle özel asistan başlıkları, öneriler ve placeholder metinleri
- Tema renkleri, CSS ve tema değiştirme istemci kodu
- Gradio dosya bileşenleri, filepath akışı ve görüntü metadata gösterimi
- Asistan mesajının gönderilmesi, sohbet geçmişinin modüle göre tutulması ve dosya ekleme callback’i
- Tarayıcı başlatma ayarları ve PyWebView masaüstü launcher’ı

Model ve inference tarafındaki kod ayrı `src/assistant` dosyalarındadır. Bu dosyalar burada uygulama arayüzü sorumluluğu olarak sunulmamaktadır.

## Modüller

### Görüntü Analizi

Gradio `Image` bileşeniyle görsel seçme, önizleme ve dosya metadata bilgilerini görüntüleme akışını sağlar. Metadata; dosya adı, çözünürlük, format ve boyutu kapsar. Mevcut UI callback’i soruyu ve görsel dosyasını doğrular; model analizi üretmez.

### Nesne Tespiti

Görsel yükleme/önizleme alanı ve nesne tespiti senaryosuna özel asistan soruları sunar. Nesne tespit modeli veya gerçek tespit sonucu mevcut UI akışında etkin değildir.

### Video Analizi

Gradio `Video` yükleme bileşeni, video senaryosuna özel asistan metinleri ve giriş doğrulaması sunar. Video içeriğini analiz eden bir model veya kare/olay çıkarımı bu modülde bağlı değildir.

### Canlı Kamera

Gradio `Image` bileşeni webcam kaynağını destekler. Arayüz kameradan tek görüntü karesi alınmasına yönelik metin kullanır; sürekli canlı analiz gerçekleştirmez. Kamera erişimi tarayıcı veya WebView izinlerine bağlıdır.

## Kullanıcı arayüzü

- **Koyu ve açık tema:** İstemci tarafında tema düğmesiyle değişir. Seçim `localStorage`’da saklanır ve `/nx-theme` endpoint’i üzerinden aynı sunucu sürecindeki arayüz örnekleri arasında eşitlenir.
- **Modüler çalışma alanı:** Görüntü Analizi, Nesne Tespiti, Video Analizi ve Canlı Kamera panelleri ortak çalışma alanında gösterilir.
- **Analiz Asistanı:** Modüle göre başlık, karşılama mesajı, önerilen sorular ve placeholder metni değişir. Sohbet geçmişi modül anahtarıyla tutulur.
- **Görsel yükleme:** Gradio `Image` bileşenleri `filepath` türüyle çalışır; uygulama doğrulama ve metadata işlemlerinde Gradio’nun sağladığı dosya yolunu kullanır. Görüntü bileşenlerinde upload, webcam ve clipboard kaynakları tanımlıdır.
- **Sonuç gösterimi:** Ayrı bir analiz sonucu paneli yoktur. Gönderim callback’i kullanıcı mesajı ile uygulamanın doğrulama/yanıt durumunu sohbet geçmişine ekler; mevcut arayüz akışı gerçek model sonucu üretmez.
- **Tarayıcı ve masaüstü:** Aynı Gradio uygulaması tarayıcıda yerel adresten açılabilir veya Windows’ta PyWebView penceresinde görüntülenebilir.

## Proje klasör yapısı

```text
GoruntuAsistani/
├── app.py
├── desktop_launcher.py
├── requirements.txt
├── config/
│   └── config.yaml
├── src/
│   └── assistant/
│       ├── config.py
│       ├── inference_service.py
│       ├── ollama_client.py
│       ├── schemas.py
│       └── textnorm.py
└── tests/
    ├── test_app.py
    ├── test_config.py
    ├── test_inference_service.py
    └── test_textnorm.py
```

## Geliştirme ortamını kurma

Komutlar Windows PowerShell içindir. Proje klasöründe çalıştırın:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`pywebview` bağımlılığı yalnızca Windows için `requirements.txt` içinde koşullu tanımlanmıştır. Sanal ortam etkinleştirilince komutlarda kullanılan `python`, bu ortamı işaret eder.

## Uygulamayı çalıştırma

### Tarayıcı arayüzü

```powershell
python app.py
```

Uygulama `127.0.0.1:7870` adresinde başlatılır. Tarayıcıda şu adres açılabilir:

```text
http://127.0.0.1:7870/
```

Port kullanımda ise uygulama başka bir porta otomatik geçmez; Gradio başlatma hatası verir.

### Windows masaüstü arayüzü

```powershell
python desktop_launcher.py
```

Launcher, Gradio sunucusunu daemon thread içinde başlatır, `127.0.0.1:7870` portunu bekler ve ardından 1440 × 900 başlangıç boyutlu PyWebView penceresi açar. Tanımlı minimum pencere boyutu 1000 × 650’dir.

## Testleri çalıştırma

```powershell
python -m pytest -q
```

Testler yapılandırma yükleme ve doğrulamayı, soru normalizasyonunu, uygulama callback’lerini, modül asistan profillerini, görsel metadata işlemlerini ve inference istek doğrulamalarını kapsar. Testlerde model/servis davranışları uygun yerlerde mock edilir; test geçmesi gerçek modelin veya Ollama servisinin kurulu ve erişilebilir olduğunu göstermez.

## Geliştirme mimarisi ve dosya sorumlulukları

| Dosya | Sorumluluk |
|---|---|
| `app.py` | Gradio Blocks arayüzü, CSS ve tema istemci kodu, modül profilleri, UI callback’leri, metadata gösterimi ve `127.0.0.1:7870` launch ayarı |
| `desktop_launcher.py` | Gradio sunucusunu bekleme ve PyWebView penceresi açma |
| `config/config.yaml` | Uygulama, görsel sınırları, yerel VLM/Ollama adresi ve gizlilik alanlarını içeren YAML yapılandırması |
| `src/assistant/config.py` | YAML dosyasını yükleme ve görsel uzantı/boyut sınırlarını okuma |
| `src/assistant/schemas.py` | `AssistantRequest` ve `AssistantResponse` veri sınıfları |
| `src/assistant/textnorm.py` | Soru metnindeki boşlukları normalize etme |
| `src/assistant/inference_service.py` | İstek/görsel doğrulama ve ayrı `analyze_request` akışı |
| `src/assistant/ollama_client.py` | Yapılandırılmış yerel Ollama endpoint’ine HTTP isteği gönderen istemci kodu |
| `tests/` | Uygulama, yapılandırma, inference doğrulaması ve metin normalizasyonu testleri |

`app.py` içindeki aktif Gradio gönderim callback’i `process_request` kullanır. `inference_service.py` dosyasında Ollama çağrısını içeren ayrı `analyze_request` yolu bulunsa da, bu yol mevcut Gradio gönderim akışına bağlanmış değildir. Bu nedenle model entegrasyonu tamamlanmış/arayüzden kullanılabilir özellik olarak değerlendirilmemelidir.

## Yapılandırma notları

`config/config.yaml`, görüntüler için `.jpg`, `.jpeg`, `.png` ve `.webp` uzantılarını ve 10 MB üst sınırını tanımlar. Aynı dosyada yerel Ollama adresi (`127.0.0.1:11434`) ile model adı ayarı bulunur. Bu ayarların bulunması tek başına modelin kurulu, çalışır veya NEXORAI arayüzüne bağlı olduğunu göstermez.
