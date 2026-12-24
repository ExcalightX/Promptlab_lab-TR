# promptlab_TR

**Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu**

Bartın Meslek Yüksekokulu · Elektronik ve Otomasyon Bölümü / Yapay Zekâ Operatörlüğü Programı
Ders: Proje Çalışmaları (PRJ300) · Öğretim Elemanı: Esin Oruç · Aralık 2026

## Projenin Amacı

Üretken yapay zekâ araçlarından verimli, güvenli ve sorumlu biçimde yararlanmak; sorunu doğru ifade etme (prompt yazma), çıktıyı eleştirel değerlendirme ve kişisel verileri koruma gibi becerileri gerektirir. Türkçe, uygulamalı ve geri bildirim veren bir eğitim ortamının bulunmaması bu beceriler bakımından toplumsal bir eşitsizlik doğurmaktadır.

**promptlab_TR**, bu boşluğu doldurmak üzere tasarlanan, web tabanlı ve ücretsiz erişilebilir bir Türkçe yapay zekâ okuryazarlığı platformudur. Platform; kısa derslerden oluşan modüller, kullanıcının yazdığı prompt'u ölçütlere göre otomatik değerlendirip gerekçeli geri bildirim veren alıştırmalar, topluluk destekli bir prompt kütüphanesi ve ilerleme/rozet mekanizmaları sunar.

## Ekip Üyeleri

| Ad Soyad | Öğrenci No | Rol | Başlıca sorumluluklar |
|---|---|---|---|
| Göktuğ Vefa Uysal | 25019921058 | Proje yöneticisi ve arka yüz geliştirici | Gereksinim analizi, iş planı, veritabanı şeması, arka yüz (FastAPI), kimlik doğrulama, YZ değerlendirme servisi, dağıtım |
| Emre Umar | 25019921057 | Arayüz tasarımcısı ve ön yüz geliştirici | Arayüz (mockup) ve Figma prototipi, ön yüz (React), ders/alıştırma ekranları, panolar, erişilebilirlik, pilot test uygulaması |
| Nabi Doğan | 25019921044 | Test, içerik ve belgelendirme sorumlusu | Birim/entegrasyon/sistem testleri, SUS anketi, ders içerikleri, moderasyon kuralları, KVKK ve etik belgeleri, kullanım kılavuzu |

## Temel Özellikler

- **Kullanıcı yönetimi:** kayıt, giriş, şifre sıfırlama, rol bazlı yetkilendirme
- **Öğrenme modülleri:** modül ve ders içerikleri
- **Prompt alıştırmaları:** ölçüt bazlı otomatik değerlendirme ve gerekçeli geri bildirim
- **İlerleme ve ödül sistemi:** puan, rozet, deneme geçmişi
- **Prompt kütüphanesi:** arama, kategori, paylaşma, puanlama, kopyalama
- **Eğitmen ve yönetim panelleri**
- **KVKK desteği:** aydınlatma metni, açık rıza, hesap ve veri silme
- **Duyarlı ve erişilebilir web arayüzü**

## Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Ön yüz | TypeScript, React, Vite, Tailwind CSS |
| Arka yüz | Python 3.12, FastAPI, SQLAlchemy, Alembic, Pydantic |
| Veritabanı | PostgreSQL |
| Kimlik doğrulama | JWT, bcrypt, OAuth2 password flow |
| Yapay zekâ servisi | Harici LLM API (REST) |
| Test | pytest, Vitest, React Testing Library, vitest-axe, Playwright |
| Dağıtım | Docker, Docker Compose, Nginx |
| Sürüm kontrolü ve CI/CD | Git, GitHub, GitHub Actions |
| Tasarım | Figma |
| Görev takibi | GitHub Projects (Kanban) |

## Depo Yapısı

```
promptlab_TR/
├── backend/        # FastAPI uygulaması
├── frontend/       # React + TypeScript uygulaması
├── docs/           # Proje raporu, Gantt şeması, faz planı (PLAN.md)
├── .cursor/rules/  # Cursor kuralları (güvenlik, KVKK, iş akışı)
├── .github/        # CI ve PR şablonu
├── docker-compose.yml
├── .env.example
├── AGENTS.md
├── SECURITY.md
└── README.md
```

## Geliştirme Ortamı

Gereksinimler: Python 3.12+, Node.js 22+, Docker (isteğe bağlı, veritabanı için).

```bash
# 1) Ortam değişkenleri (.env dosyası commit edilmez)
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"   # çıktıyı SECRET_KEY olarak .env'e yazın

# 2) Backend
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
# Veritabanı testleri TEST_DATABASE_URL ister (adı _test ile biter).
pytest -q && ruff check . && ruff format --check .
uvicorn app.main:get_app --factory --reload             # http://localhost:8000/docs

# 3) Frontend (ayrı terminal)
cd frontend
npm install
npm run dev                                             # http://localhost:5173
npm run typecheck && npm test && npm run build

# 4) Veritabanı — .env içindeki POSTGRES_* ve DATABASE_URL değerlerini doldurun
docker compose up -d db
# Test veritabanı bir kez oluşturulur (adı _test ile bitmeli)
docker compose exec db psql -U promptlab -d promptlab -tc "SELECT 1 FROM pg_database WHERE datname = 'promptlab_test'" | grep -q 1 || docker compose exec db psql -U promptlab -d promptlab -c "CREATE DATABASE promptlab_test"
cd backend
alembic upgrade head
python -m app.db.seed
```

### Kimlik doğrulama uçları (`/api/v1`)

Ayrıntılı kararlar: [`docs/kimlik-dogrulama-tasarimi.md`](docs/kimlik-dogrulama-tasarimi.md).

| Yöntem | Yol | Açıklama |
|---|---|---|
| POST | `/auth/register` | Kayıt. `kvkk_onayi=true` zorunlu. 18 yaş altı için `veli_onayi_beyani=true`. Rol: Öğrenci. |
| POST | `/auth/login` | Giriş. Gövde: erişim JWT (30 dk). Yenileme belirteci HttpOnly çerezde (7 gün). |
| POST | `/auth/refresh` | Çerezdeki yenileme belirtecini döndürür; eski belirteç geçersiz olur. |
| POST | `/auth/logout` | Yenileme belirtecini iptal eder, çerezi siler. |
| POST | `/auth/sifre-sifirlama/istek` | Her durumda 202. Geliştirmede bağlantı konsola yazılır. |
| POST | `/auth/sifre-sifirlama/onay` | Tek kullanımlık jeton (30 dk) ile yeni şifre; eski oturumlar düşer. |
| GET | `/me` | Bearer erişim belirteci ile oturumdaki kullanıcı. |

Giriş hatasında mesaj her zaman `E-posta veya şifre hatalı`dır. Beş ardışık hatalı denemede hesap 15 dakika kilitlenir. Yanıtlarda `sifre_hash` yer almaz.

Commit öncesi kontroller için: `pip install pre-commit && pre-commit install`.

### Öğrenme içeriği (`/api/v1`)

| Yöntem | Yol | Açıklama |
| --- | --- | --- |
| GET | `/moduller?seviye=baslangic` | Yayımlanmış modüller. Seviye filtresi isteğe bağlı. |
| GET | `/moduller/{id}` | Yayımlanmış modül ve sıralı dersleri. |
| GET | `/dersler/{id}` | Ders metni, varsa görsel ve alıştırma listesi. |
| GET | `/alistirmalar/{id}` | Görev ve ağırlıklı değerlendirme ölçütleri. |
| GET, POST | `/icerik-yonetimi/moduller` | Eğitmen ve yönetici için taslaklar dahil listeleme ve oluşturma. |
| POST | `/icerik-yonetimi/dersler`, `/icerik-yonetimi/alistirmalar` | Derse veya modüle bağlı içerik oluşturma. |
| GET, PUT, DELETE | `/icerik-yonetimi/{kaynak}/{id}` | `moduller`, `dersler` veya `alistirmalar` kaynağını okuma, tamamen güncelleme veya silme. |

Öğrenme uçları erişim belirteci ister. Bir modülü yayımlamak veya yayından
kaldırmak için yönetim isteğinde `yayinda_mi` alanını değiştirin.
Başlangıç derslerini yüklemek için `alembic upgrade head` ardından
`python -m app.db.seed` çalıştırın. Girişten sonra **Modüller** menüsünü açın.
Ayrıntılar [Faz 5 kararları](docs/faz5-ogrenme-icerigi.md) belgesindedir.

## Kurallar ve Plan

- Faz planı ve görev dağılımı: [`docs/PLAN.md`](docs/PLAN.md)
- Tasarım sistemi: [`docs/tasarim-sistemi.md`](docs/tasarim-sistemi.md)
- Erişilebilirlik kontrol listesi: [`docs/erisilebilirlik-kontrol-listesi.md`](docs/erisilebilirlik-kontrol-listesi.md)
- Cursor kuralları: [`.cursor/rules/`](.cursor/rules) — güvenlik, KVKK, profesyonel iş akışı, backend/frontend/test standartları
- Güvenlik politikası: [`SECURITY.md`](SECURITY.md)

## Geliştirme Süreci

Proje 14 haftalık takvimde, iteratif (çevik) yaklaşımla yürütülmektedir. Görevler ve haftalık plan için `docs/promptlab_TR_Proje_Raporu.docx` dosyasındaki 14. bölüme ve `docs/gantt.png` şemasına bakınız.

Çalışma kuralları:
- Her üye kendi GitHub hesabıyla, kendi dalında (branch) çalışır.
- Değişiklikler Pull Request ile `main` dalına alınır ve karşılıklı incelenir.
- Commit mesajları kısa ve anlaşılır yazılır (ör. `feat: kayıt ekranı eklendi`).
- Görevler GitHub Projects panosundan takip edilir.

## Durum

Proje geliştirme süreci başlatılmıştır (2. Aşama); **Faz 1 (temel altyapı)**, **Faz 2 (veritabanı şeması, migration ve seed)**, **Faz 3 (kimlik doğrulama, yetkilendirme, KVKK kayıt ve ekranları)** ve **Faz 4 (tasarım sistemi ve erişilebilirlik altyapısı)** tamamlanmıştır. KVKK metin taslakları (`docs/kvkk/`) henüz açık iştir. Lighthouse, NVDA, %200 büyütme ve 360 px elle kontrolleri [`docs/erisilebilirlik-kontrol-listesi.md`](docs/erisilebilirlik-kontrol-listesi.md) içinde doldurulacaktır. Proje tamamlanmış değildir; çalışmalar düzenli olarak bu depoya aktarılmaktadır.

### Alıştırma değerlendirmesi

`GET /api/v1/alistirmalar/{id}/deneme-hakki` kalan hakkı gösterir.
`POST /api/v1/alistirmalar/{id}/denemeler` 2000 karaktere kadar prompt
alır. `PUT /api/v1/denemeler/{id}/itiraz` deneme sahibinin itirazını kaydeder.
Geliştirmede `AI_PROVIDER=demo` örnek sonuç gösterir. Gerçek değerlendirme
için sunucuda `AI_PROVIDER=openai`, `AI_API_KEY` ve gerekirse
`AI_MODEL` / `AI_FALLBACK_MODEL` ayarlayın. [Ayrıntılar](docs/faz6-yz-geribildirim.md)

### Prompt kütüphanesi

`/kutuphane` arama, kategori filtresi, tek tıkla kopyalama ve paylaşım
akışlarını sunar. API uçları `/api/v1/kutuphane` altındadır. Yayımlanmış
içerik misafir erişimine açıktır. Moderasyon yönetici rolü gerektirir.
[Ayrıntılar](docs/faz7-prompt-kutuphanesi.md)

### Panolar ve hesap hakları

Girişten sonra **Panom**, öğrenci ilerlemesini ve rozetleri, eğitmen
toplu raporunu veya yönetici kullanım ve hesap yönetimini açar. Profildeki
**Verilerim ve hesabım** sayfasından veriler JSON olarak indirilebilir,
hesap bilgileri düzeltilebilir ve silme isteği verilebilir.

API uçları `/api/v1/panolar`, `/api/v1/dersler/{id}/ilerleme`,
`/api/v1/me/veriler`, `PATCH /api/v1/me` ve
`POST /api/v1/me/silme-talebi` altındadır. Silme görevi uygulama ile
birlikte çalışır. [Ayrıntılar](docs/faz8-panolar-kvkk.md)

### Entegrasyon, güvenlik, erişilebilirlik ve performans testleri (Faz 9)

Playwright uçtan uca ve gerçek tarayıcı WCAG 2.1 AA (`@axe-core/playwright`)
testleri `frontend/e2e/` altındadır:

```bash
cd frontend
npx playwright install chromium   # ilk kurulumda (veya PLAYWRIGHT_CHANNEL=chrome)
npm run typecheck:e2e && npm run test:e2e
```

Arka yüz OWASP Top 10 ve performans hedefleri (`PF-01`…`PF-06`) testleri
`backend/tests/test_owasp_security.py` ve `backend/tests/test_performance.py`
dosyalarındadır. Raporlar:
- [Faz 9 test raporu](docs/faz9-test-raporu.md)
- [OWASP güvenlik denetimi, bağımlılık ve sır taraması](docs/faz9-owasp-guvenlik-denetimi.md)
- [Performans ölçüm raporu (PF-01…PF-06)](docs/faz9-performans-raporu.md)
- [Erişilebilirlik kontrol listesi (ER-01…ER-07)](docs/erisilebilirlik-kontrol-listesi.md)

### Kullanılabilirlik testi ve pilot hazırlığı (Faz 10)

Anonim pilot çalışma belgeleri `docs/pilot/` altında, kullanılabilirlik
(`KB-01`…`KB-06`) doğrulama testleri `frontend/e2e/usability-kb.spec.ts`
dosyasındadır:

- [Faz 10 kullanılabilirlik raporu](docs/faz10-kullanilabilirlik-raporu.md)
- [SUS anketi](docs/pilot/sus-anketi.md)
- [Pilot görev senaryoları (`G-01`…`G-06`)](docs/pilot/gorev-senaryolari.md)
- [Anonim katılımcı bilgilendirme ve onay formu](docs/pilot/katilimci-bilgilendirme-riza-formu.md)
- [Pilot uygulama protokolü ve gözlem notları](docs/pilot/pilot-uygulama-ve-gozlem-notlari.md)

### Üretim dağıtımı, yedekleme ve son hâl belgeler (Faz 11)

Üretim kurulumu (`docker-compose.prod.yml`, `deploy/nginx/promptlab.conf`,
`frontend/Dockerfile`, `.env.production.example`) ve günlük 7 gün saklamalı
yedekleme/geri dönüş betikleri (`deploy/backup/`) hazırdır:

- [Üretim dağıtım ve yedekleme kılavuzu](docs/dagitim-ve-yedekleme-kilavuzu.md)
- [Kullanım kılavuzu](docs/kullanim-kilavuzu.md)
- [REST API belgesi (`/api/v1`)](docs/api-belgesi.md)
- [KVKK ve yapay zekâ etik belgeleri (son hâli)](docs/kvkk-ve-etik.md)
- [Faz 11 üretim arayüz ve dağıtım kontrol raporu](docs/faz11-dagitim-ve-uretim-kontrol-raporu.md)

### Final sunumu ve `v1.0.0` teslimi (Faz 12)

- [Final sunumu ve canlı demo akışı](docs/final-sunum.md)
- [Nihai teslim, depo temizliği ve `v1.0.0` sürüm raporu](docs/nihai-teslim-raporu.md)
- [Değişiklik günlüğü (`CHANGELOG.md`)](CHANGELOG.md)
