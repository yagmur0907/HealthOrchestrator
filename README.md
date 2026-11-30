# HealthOrchestrator

## 1. Proje Hakkında

HealthOrchestrator, hastanelerin tıbbi sarf malzeme ihtiyaçlarını analiz
ederek stok, tüketim, tedarikçi ve bütçe bilgilerine dayalı sipariş
planı oluşturmayı amaçlayan çok ajanlı (multi-agent) bir karar destek
sistemi prototipidir.

Sistem, kullanıcıdan gelen talebi birden fazla uzman ajana dağıtır.
Ajanlar ortak bir durum (State) yapısı üzerinden haberleşir. LangGraph
iş akışını yönetir; Pydantic ajan çıktılarının beklenen veri yapısına
uygunluğunu doğrular.

> **Proje durumu:** Bu depo aktif geliştirme aşamasındadır. Mimari
> iskelet, ortak State, Pydantic şemaları, LangGraph akışı, örnek ajan
> modülleri için dosya yapısı ve temel testler hazırlanmıştır. Gerçek
> ajan davranışları, RAG entegrasyonu ve veri işleme adım adım
> geliştirilecektir.

## 2. Ana Senaryo

Örnek kullanıcı talebi:

> İstanbul'daki HOSPITAL_001 hastanesinin gelecek ayki tıbbi sarf
> malzeme ihtiyaçlarını belirle ve 100.000 TL bütçeye uygun sipariş
> planı oluştur.

Sistemden beklenenler:

1.  Hastane ve planlama dönemi bilgilerini almak.
2.  Mevcut stok ve geçmiş tüketim verilerini incelemek.
3.  İhtiyaç duyulan ürün miktarlarını hesaplamak.
4.  Tedarikçi ve birim fiyat bilgilerini değerlendirmek.
5.  Belirlenen bütçeyi aşmayan sipariş taslağı oluşturmak.
6.  Taslağı kurallara göre değerlendirmek.
7.  Gerekirse planı yeniden oluşturmak ve son raporu üretmek.

Bu proje bir prototiptir. Gerçek hastane sistemlerine bağlı değildir ve
mevcut CSV dosyaları gerçek hasta veya hastane verisi içermemelidir.
Geliştirme ve testlerde sentetik veri kullanılmalıdır.

## 3. Mimari Kararlar

  Konu                      Karar
  ------------------------- ------------------------------------------------
  Ana senaryo               Tıbbi sarf malzeme stok ve bütçe optimizasyonu
  İş akışı                  LangGraph
  Ortak durum               `HealthOrchestratorState` (`state.py`)
  Veri doğrulama            Pydantic
  LLM bağlantısı            Tek, ortak bağlantı modülü: `llm.py`
  Planner çıktısı           Pydantic ile yapılandırılmış çıktı
  RAG kaynakları            CSV verileri ve PDF/TXT dokümanları
  Parasal değerler          Tam sayı kuruş (`int`)
  Tarih biçimi              `YYYY-MM-DD`
  Maksimum yeniden deneme   3 yeniden deneme
  Maksimum değerlendirme    İlk deneme + 3 yeniden deneme = 4 deneme
  Test altyapısı            Python `unittest`

### 3.1 Temel tasarım ilkeleri

-   Ajanlar birbirleriyle doğrudan fonksiyon çağrıları üzerinden değil,
    LangGraph tarafından aktarılan ortak State üzerinden haberleşir.
-   Her ajan yalnızca kendi sorumluluğundaki State alanlarını üretir
    veya günceller.
-   Ajanlar, kendilerine ait olmayan ortak alanların adını veya veri
    tipini izinsiz değiştirmez.
-   Sayısal stok, ihtiyaç, fiyat ve bütçe hesaplamaları mümkün olduğunca
    deterministik Python fonksiyonlarıyla yapılır. LLM, hesap makinesi
    yerine geçmez.
-   Tüm ajan çıktıları ilgili Pydantic şemasıyla doğrulanır.
-   API anahtarları `.env` dosyasında tutulur; `.env` Git'e eklenmez.

## 4. Teknoloji ve Bağımlılıklar

-   Python 3.13.1 (ekipte aynı Python ana sürümünün kullanılması
    önerilir)
-   LangGraph
-   LangChain
-   LangChain OpenAI entegrasyonu
-   python-dotenv
-   pandas
-   Pydantic

Bağımlılıklar `requirements.txt` dosyasında tutulur. Yeni bir paket
gerektiğinde önce ekip içinde kararlaştırılmalı ve `requirements.txt`
dosyasına eklenmelidir.

## 5. Proje Klasör Yapısı

``` text
HealthOrchestrator/
├── agents/
│   ├── planner.py
│   ├── executor.py
│   └── evaluator.py
├── data/
│   ├── inventory.csv
│   ├── consumption.csv
│   └── suppliers.csv
├── prompts/
│   ├── planner.md
│   ├── executor.md
│   └── evaluator.md
├── rag/
│   ├── document_loader.py
│   ├── embeddings.py
│   └── retriever.py
├── tools/
│   ├── budget.py
│   ├── demand_forecast.py
│   ├── inventory.py
│   └── pricing.py
├── tests/
│   ├── test_graph.py
│   ├── test_schemas.py
│   ├── test_planner.py
│   ├── test_executor.py
│   └── test_evaluator.py
├── state.py
├── schemas.py
├── graph.py
├── llm.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

Dosyalar geliştirme sırasında genişletilebilir. Yeni dosya eklerken
mevcut sorumluluk ayrımını koruyun.

## 6. Ortak State Sözleşmesi

`state.py`, tüm ekibin uyması gereken ortak veri sözleşmesidir. Alan
adları ve türleri ekip kararı olmadan değiştirilmemelidir.

### 6.1 State alanları

  -----------------------------------------------------------------------
  Alan                    Tür                     Açıklama
  ----------------------- ----------------------- -----------------------
  `user_request`          `str`                   Kullanıcının doğal
                                                  dildeki talebi

  `hospital_id`           `str`                   İşlem yapılacak
                                                  hastanenin kimliği

  `budget_kurus`          `int`                   Toplam bütçe, kuruş
                                                  cinsinden

  `planning_period`       `PlanningPeriod`        Başlangıç ve bitiş
                                                  tarihleri

  `plan`                  `list[PlanTask]`        Planner tarafından
                          (opsiyonel)             oluşturulan görevler

  `retrieved_context`     `list[dict]`            RAG tarafından bulunan
                          (opsiyonel)             ilgili bağlam

  `execution_results`     `ExecutionResults`      Executor sipariş
                          (opsiyonel)             hesaplama sonucu

  `evaluation_result`     `EvaluationResult`      Evaluator onay ve
                          (opsiyonel)             değerlendirme sonucu

  `errors`                `list[str]` (opsiyonel) Düzeltme gerektiren
                                                  sorunlar

  `retry_count`           `int`                   Gerçekleştirilen
                                                  yeniden deneme sayısı

  `max_retries`           `int`                   İzin verilen yeniden
                                                  deneme sayısı;
                                                  başlangıçta 3

  `final_report`          `str` (opsiyonel)       Sürecin son raporu
  -----------------------------------------------------------------------

`NotRequired` ile tanımlanan alanlar başlangıç State'inde
bulunmayabilir; ilgili ajan çalıştığında üretilir.

### 6.2 İç içe veri yapıları

**PlanningPeriod**

``` python
{
    "start_date": "2026-12-01",
    "end_date": "2026-12-31"
}
```

**PlanTask**

``` python
{
    "task_id": "TASK_1",
    "description": "Hastanenin mevcut stoklarını incele",
    "required_data": ["inventory.csv"]
}
```

**PurchaseOrderItem**

``` python
{
    "item_id": "ITEM_001",
    "item_name": "Steril eldiven",
    "quantity": 100,
    "unit_price_kurus": 2500,
    "total_price_kurus": 250000,
    "supplier_id": "SUPPLIER_001",
    "supplier_name": "Örnek Tedarikçi",
    "unit": "kutu"
}
```

Tedarikçi ve birim alanları mevcut şemada isteğe bağlıdır.

**ExecutionResults**

``` python
{
    "purchase_order": [],
    "total_cost_kurus": 0,
    "remaining_budget_kurus": 10000000,
    "unmet_needs": []
}
```

**EvaluationResult**

``` python
{
    "approved": True,
    "feedback": "Sipariş planı onaylandı.",
    "issues": []
}
```

### 6.3 Para ve tarih kuralları

-   100.000 TL, `10_000_000` kuruş olarak saklanır.
-   `unit_price_kurus`, `total_price_kurus`, `total_cost_kurus`,
    `remaining_budget_kurus` alanları tam sayı olmalıdır.
-   Parasal hesaplarda kayan noktalı sayı (`float`) kullanmayın.
-   Tarihler ISO biçiminde `YYYY-MM-DD` olmalıdır.
-   Miktarlar negatif olamaz. Sıfır miktarın kabul edilip edilmeyeceği
    iş kuralına göre belirlenmelidir.

## 7. Ajan Görevleri ve Geliştirme Sözleşmeleri

Her ajan fonksiyonu `HealthOrchestratorState` almalı ve yalnızca
güncellediği alanları içeren bir sözlük döndürmelidir. Fonksiyon
isimleri ve dönüş anahtarları aşağıdaki sözleşmeyle aynı olmalıdır.

### 7.1 Planner Agent --- `agents/planner.py`

**Sorumlulukları** - Kullanıcı talebini ve planlama dönemini anlamak. -
İşi sıralı ve uygulanabilir alt görevlere ayırmak. - Her görev için
gerekli veri kaynaklarını belirtmek. - Önceki değerlendirme geri
bildirimini ve hata listesini dikkate alarak planı gerektiğinde
güncellemek.

**Girdi alanları** - `user_request` - `hospital_id` -
`planning_period` - Varsa `errors` ve `evaluation_result`

**Çıktı** - `plan: list[PlanTask]`

Örnek arayüz:

``` python
from state import HealthOrchestratorState

def planner_node(state: HealthOrchestratorState) -> dict:
    # Talebi analiz et ve görev planı oluştur.
    return {"plan": plan}
```

Planner, gerçek stok miktarlarını veya sipariş maliyetlerini
hesaplamamalıdır. Bu işlemler Executor ve ilgili araçların
sorumluluğundadır.

**Yapılandırılmış çıktı:** Planner çıktısı `PlannerOutput` Pydantic
modeliyle doğrulanmalıdır. Beklenen üst seviye yapı `{"plan": [...]}`
biçimindedir.

### 7.2 Executor Agent --- `agents/executor.py`

**Sorumlulukları** - Planner görevlerini yürütmek. - Hastane stok,
tüketim ve tedarikçi verilerini kullanmak. - İhtiyaç miktarlarını
belirlemek. - Tedarikçi fiyatlarını dikkate alarak bütçeye uygun sipariş
taslağı hazırlamak. - Karşılanamayan ihtiyaçları açıkça raporlamak.

**Girdi alanları** - `plan` - `hospital_id` - `planning_period` -
`budget_kurus` - Varsa `retrieved_context` - İlgili CSV kayıtları

**Çıktı** - `execution_results: ExecutionResults`

Örnek arayüz:

``` python
from state import HealthOrchestratorState

def executor_node(state: HealthOrchestratorState) -> dict:
    # İhtiyaç ve sipariş hesaplamalarını gerçekleştir.
    return {"execution_results": results}
```

**Önemli:** Stok, miktar, fiyat ve bütçe hesaplamalarını `tools/`
altındaki test edilebilir Python fonksiyonlarına ayırın. LLM'den hesap
sonucu uydurmasını istemeyin. Her sipariş kaleminde `total_price_kurus`,
miktar ile birim fiyatın çarpımına eşit olmalıdır.

### 7.3 Evaluator Agent --- `agents/evaluator.py`

**Sorumlulukları** - Sipariş toplamının bütçeyi aşıp aşmadığını kontrol
etmek. - Karşılanmamış ihtiyaçları incelemek. - Sipariş kalemi ve toplam
maliyet tutarlılığını kontrol etmek. - Kalan bütçe hesabını
doğrulamak. - Onay veya düzeltme geri bildirimi üretmek.

**Girdi alanları** - `budget_kurus` - `execution_results`

**Çıktı** - `evaluation_result: EvaluationResult` - `errors: list[str]`

Örnek arayüz:

``` python
from state import HealthOrchestratorState

def evaluator_node(state: HealthOrchestratorState) -> dict:
    # Sipariş planını kurallara göre değerlendir.
    return {
        "evaluation_result": evaluation,
        "errors": errors
    }
```

Evaluator, planı onaylamadığında `approved=False` döndürmeli; `feedback`
ve `issues` alanlarında düzeltme nedenlerini açıkça belirtmelidir.
Planner bu geri bildirimleri sonraki denemede kullanabilmelidir.

### 7.4 RAG / Veri Modülü

**Sorumlulukları** - CSV dosyalarının yüklenmesi ve veri erişiminin
hazırlanması. - PDF/TXT gibi metin dokümanlarının okunması. -
Dokümanların parçalara ayrılması, embedding oluşturulması ve ilgili
içeriklerin getirilmesi. - Bulunan bağlamın ortak `retrieved_context`
biçiminde sunulması.

**Kaynak ayrımı** - CSV: stok, tüketim, ürün, tedarikçi ve fiyat gibi
yapılandırılmış kayıtlar. - PDF/TXT: satın alma politikası, saklama
koşulları ve prosedürler gibi metinsel kaynaklar.

Örnek bağlam:

``` python
{
    "retrieved_context": [
        {
            "source": "procurement_policy.pdf",
            "content": "Satın alma prosedürüne ilişkin metin...",
            "metadata": {}
        }
    ]
}
```

Bu, önerilen ortak çıktı biçimidir. RAG sorumlusu uygulamayı
geliştirirken bu biçimi korumalıdır. CSV'deki sayısal veriler için
semantik arama yerine uygun filtreleme ve Python/pandas işlemleri
kullanılmalıdır.

## 8. Pydantic Şemaları

`schemas.py` ajan çıktılarının doğrulanması için ortak modelleri içerir:

-   `PlanTaskSchema`
-   `PlannerOutput`
-   `PurchaseOrderItemSchema`
-   `ExecutorOutput`
-   `EvaluatorOutput`

Ajan çıktıları bu modellere uymalıdır. Şema değişikliği gerektiğinde
önce mimari sorumlusuyla görüşülmeli, ardından ilgili testler
güncellenmelidir.

Mevcut şemalar temel tip ve alan doğrulaması yapar. Toplam maliyetin
sipariş kalemleri toplamına eşit olması veya kalan bütçenin doğru
hesaplanması gibi iş kuralları ayrıca uygulanmalı ve test edilmelidir.

## 9. CSV Veri Sözleşmesi

CSV dosyaları `data/` klasöründe tutulur. Dosyalar şu başlıklarla
hazırlanmalıdır:

### `data/inventory.csv`

``` csv
item_id,item_name,category,hospital_id,current_stock,minimum_stock,unit
ITEM_001,Steril eldiven,Koruyucu,HOSPITAL_001,500,200,kutu
```

### `data/consumption.csv`

``` csv
hospital_id,item_id,month,consumed_quantity
HOSPITAL_001,ITEM_001,2026-11,300
```

### `data/suppliers.csv`

``` csv
supplier_id,item_id,supplier_name,unit_price_kurus,delivery_days
SUPPLIER_001,ITEM_001,Ornek Tedarikci,2500,3
```

Yukarıdaki satırlar yalnızca sentetik örneklerdir. Gerçek fiyat veya
piyasa verisi olarak değerlendirilmemelidir.

**Veri kuralları** - CSV başlıkları ve alan adları değiştirilmeden
kullanılmalıdır. - `item_id`, dosyalar arasında aynı ürünü
tanımlamalıdır. - `hospital_id`, hastane kayıtlarını eşleştirmelidir. -
`month` değeri `YYYY-MM` biçiminde olmalıdır. - Miktar, fiyat ve
teslimat günü alanları sayısal olmalıdır. - Gerçek hasta bilgisi,
kişisel veri veya gizli hastane verisi depoya eklenmemelidir.

## 10. LangGraph İş Akışı

Mevcut `graph.py` dosyasında örnek node'larla aşağıdaki akış
kurulmuştur:

``` text
START
  |
  v
Planner
  |
  v
Executor
  |
  v
Evaluator
  |
  +---- approved = True ----------------> Finalize -> END
  |
  +---- approved = False ve retry < 3 --> Increment Retry
                                             |
                                             v
                                          Planner
```

İlk çalıştırma yeniden deneme sayılmaz. `retry_count` başlangıçta `0`,
`max_retries` `3` olur. Her ret durumunda sayaç artırılır ve Planner'a
dönülür. Üç yeniden denemeden sonra da onay alınamazsa süreç son raporla
tamamlanır. Böylece en fazla dört değerlendirme yapılır.

`build_graph()` fonksiyonu ajan fonksiyonlarını parametre olarak kabul
eder. Bu sayede gerçek ajanlar hazır olduğunda örnek node'lar, ilgili
ajan fonksiyonlarıyla değiştirilebilir. Ajan fonksiyonları Pydantic
doğrulama sarmalayıcılarından geçirilir.

## 11. LLM Ayarları

LLM bağlantısı tek bir ortak modülden yönetilir: `llm.py`.

Ajanlar kendi API anahtarlarını veya ayrı bağlantı kurulumlarını
tanımlamamalıdır. Gerektiğinde ortak `get_llm()` fonksiyonunu
kullanmalıdır.

### Ortam dosyası

Proje kökünde `.env.example` dosyasını `.env` adıyla kopyalayın ve kendi
API anahtarınızı yerel `.env` dosyasına girin:

``` dotenv
OPENAI_API_KEY=your_api_key_here
MODEL_PROVIDER=openai
MODEL_NAME=gpt-4.1-mini
MODEL_TEMPERATURE=0
```

`gpt-4.1-mini` mevcut yapılandırmadaki varsayılan model adıdır; API
hesabınızda erişilebilir bir model olduğundan emin olun. Model adı
gerektiğinde `.env` üzerinden değiştirilir.

**Güvenlik** - Gerçek API anahtarını README'ye, kaynak koda, ekran
görüntüsüne veya Git commit'ine yazmayın. - `.env` dosyasını Git'e
eklemeyin. - Yalnızca örnek değerler içeren `.env.example` dosyasını
paylaşın. - Anahtar yanlışlıkla paylaşıldıysa ilgili sağlayıcı
panelinden iptal edip yenisini oluşturun.

## 12. Kurulum

Komutlar Windows PowerShell için verilmiştir.

### 12.1 Depoyu klonlama

``` powershell
git clone <REPOSITORY_URL>
cd HealthOrchestrator
```

`<REPOSITORY_URL>` yerine ekip tarafından paylaşılan GitHub depo
adresini yazın.

### 12.2 Kendi branch'inize geçme

Önce uzak branch'leri güncelleyin:

``` powershell
git fetch origin
git switch <KENDI_BRANCH_ADINIZ>
```

Örnek:

``` powershell
git switch ozellik/planlayici
```

Branch adınızı ekip sorumlusunun verdiği branch ile eşleştirin. Başka
bir ekip üyesinin branch'inde çalışmayın.

### 12.3 Sanal ortam oluşturma ve etkinleştirme

``` powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

PowerShell sanal ortam etkinleştirmesine izin vermiyorsa
kurumunuzun/cihazınızın güvenlik politikasına uygun yöntemi kullanın.
Sanal ortam etkinleştiğinde terminal satırının başında `(.venv)`
görünür.

### 12.4 Paketleri yükleme

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 12.5 `.env` dosyası oluşturma

``` powershell
Copy-Item .env.example .env
```

Ardından `.env` dosyasını açıp geçerli API anahtarınızı yerel ortamınıza
girin. Anahtarınızı kimseyle paylaşmayın.

## 13. Projeyi Çalıştırma

Sanal ortam etkin ve `.env` ayarlanmışken proje kök dizininde:

``` powershell
python main.py
```

Mevcut `main.py`, örnek kullanıcı talebi ve Aralık 2026 planlama
dönemiyle LangGraph akışını çalıştırır. Ajanların geliştirme durumu
nedeniyle çıktı, gerçek bir satın alma önerisi değil prototip akış
çıktısı olabilir.

## 14. Testleri Çalıştırma

Tüm testleri proje kök dizininden çalıştırın:

``` powershell
python -m unittest discover -s tests -v
```

Mevcut mimari geliştirme aşamasında doğrulanan testler:

-   Onaylanan planın süreci bitirmesi
-   Sürekli reddedilen planın en fazla üç kez yeniden denenmesi
-   Planner çıktı şeması
-   Executor çıktı şeması
-   Negatif sipariş miktarının reddedilmesi
-   Evaluator çıktı şeması

Mimari hazırlık sırasında bu altı testin tamamı başarılı
çalıştırılmıştır. Yeni işlev ekleyen ekip üyesi kendi modülüne yönelik
testleri de eklemeli ve tüm testleri tekrar çalıştırmalıdır.

## 15. Git ve Ekip Çalışma Kuralları

### Branch dağılımı

  Sorumlu                 Branch
  ----------------------- --------------------------
  Mimari ve entegrasyon   `ozellik/mimari`
  Planner                 `ozellik/planlayici`
  Executor                `ozellik/yurutucu`
  Evaluator               `ozellik/degerlendirici`
  RAG / Veri              `ozellik/rag-veri`

### Kurallar

1.  Herkes yalnızca kendisine atanmış branch'te çalışır.
2.  `main` branch'ine doğrudan commit gönderilmez.
3.  Başka birinin branch'ine izinsiz geçilmez veya commit gönderilmez.
4.  `state.py` ve `schemas.py` gibi ortak sözleşme dosyaları mimari
    sorumlusunun onayı olmadan değiştirilmez.
5.  Bir modül tamamlandığında ilgili testler çalıştırılır.
6.  Değişiklikler açıklayıcı commit mesajlarıyla kaydedilir.
7.  Tamamlanan çalışma Pull Request ile `ozellik/mimari` branch'ine
    sunulur.
8.  Pull Request, mimari sorumlusu tarafından incelenip test edilmeden
    birleştirilmez.
9.  `main` ile birleştirme yalnızca ekip ve mimari sorumlusunun
    kararıyla yapılır.
10. `.env`, sanal ortam (`.venv`) ve kişisel IDE dosyaları Git'e
    eklenmez.

Örnek commit:

``` powershell
git add .
git commit -m "Add planner agent implementation"
git push origin ozellik/planlayici
```

Pull Request açarken yapılan değişiklikleri, eklenen testleri ve test
sonuçlarını açıklayın.

## 16. Ekip Üyelerinin Teslim Kontrol Listesi

### Planner sorumlusu

-   [ ] `agents/planner.py` tamamlandı.
-   [ ] Planner `HealthOrchestratorState` alıyor.
-   [ ] Çıktı `{"plan": [...]}` biçiminde.
-   [ ] Çıktı `PlannerOutput` ile doğrulanabiliyor.
-   [ ] Önceki `errors` ve `evaluation_result.feedback` dikkate
    alınıyor.
-   [ ] `tests/test_planner.py` yazıldı ve başarılı.

### Executor sorumlusu

-   [ ] `agents/executor.py` tamamlandı.
-   [ ] Stok, tüketim ve tedarikçi CSV'leri kullanılıyor.
-   [ ] Hesaplama fonksiyonları uygun biçimde `tools/` altında
    ayrıştırıldı.
-   [ ] Parasal işlemler kuruş cinsinden tam sayı.
-   [ ] Çıktı `{"execution_results": ...}` biçiminde.
-   [ ] Çıktı `ExecutorOutput` ile doğrulanabiliyor.
-   [ ] Bütçe, toplam maliyet ve karşılanamayan ihtiyaç kontrolleri
    yapılıyor.
-   [ ] `tests/test_executor.py` yazıldı ve başarılı.

### Evaluator sorumlusu

-   [ ] `agents/evaluator.py` tamamlandı.
-   [ ] Bütçe aşımı kontrol ediliyor.
-   [ ] Karşılanamayan ihtiyaçlar kontrol ediliyor.
-   [ ] Sipariş kalemleri ve toplam maliyet tutarlılığı kontrol
    ediliyor.
-   [ ] Kalan bütçe doğrulanıyor.
-   [ ] Çıktı `{"evaluation_result": ..., "errors": [...]}` biçiminde.
-   [ ] Çıktı `EvaluatorOutput` ile doğrulanabiliyor.
-   [ ] `tests/test_evaluator.py` yazıldı ve başarılı.

### RAG / Veri sorumlusu

-   [ ] Üç CSV dosyasının başlıkları bu README ile uyumlu.
-   [ ] Sentetik örnek veriler eklendi.
-   [ ] PDF/TXT doküman yükleme çalışıyor.
-   [ ] Embedding ve retriever akışı hazır.
-   [ ] Bulunan metinsel bağlam `retrieved_context` biçiminde sunuluyor.
-   [ ] Kaynak ve metadata bilgileri korunuyor.
-   [ ] Gerçek kişisel veya gizli veri kullanılmıyor.
-   [ ] Veri/RAG işlemleri için testler eklendi.

### Mimari ve entegrasyon sorumlusu

-   [ ] Ajan fonksiyonları ortak arayüzlere uyuyor.
-   [ ] Ajanlar graph içine bağlandı.
-   [ ] Pydantic doğrulamaları çalışıyor.
-   [ ] Retry ve hata akışı test edildi.
-   [ ] Tüm testler başarılı.
-   [ ] Pull Request'ler incelendi.
-   [ ] Entegrasyon sonrası uçtan uca senaryo çalıştırıldı.

## 17. Geliştirme Sırası ve Mevcut Durum

### Tamamlanan mimari hazırlıklar

-   [x] Proje klasör yapısının oluşturulması
-   [x] Python sanal ortamının kurulması
-   [x] Temel bağımlılıkların yüklenmesi
-   [x] Ortak State tasarımı
-   [x] Pydantic şemalarının oluşturulması
-   [x] LangGraph akışının kurulması
-   [x] Ajan çıktıları için doğrulama sarmalayıcıları
-   [x] En fazla üç yeniden deneme mekanizması
-   [x] Temel şema ve graph testlerinin başarılı çalıştırılması
-   [x] Mimari çalışmaların `ozellik/mimari` branch'ine pushlanması

### Sonraki geliştirme adımları

1.  Ajanların kendi modüllerini ortak sözleşmeye uygun tamamlaması.
2.  CSV dosyalarının sentetik verilerle doldurulması ve RAG
    kaynaklarının hazırlanması.
3.  Ajan modüllerinin mimari branch'ine Pull Request ile sunulması.
4.  Modüllerin LangGraph içine bağlanması.
5.  Uçtan uca testlerin ve hata senaryolarının çalıştırılması.
6.  Entegre ve test edilmiş sürümün ekip kararıyla `main` branch'ine
    alınması.

------------------------------------------------------------------------

## İletişim ve Değişiklik Süreci

Ortak State, Pydantic şemaları, CSV sözleşmesi, ajan arayüzleri veya
LangGraph akışını etkileyen bir değişiklik yapmadan önce mimari
sorumlusuyla görüşün. Bu README proje geliştikçe güncellenecek ortak
teknik referanstır.
