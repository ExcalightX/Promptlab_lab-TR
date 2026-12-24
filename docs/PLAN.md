# promptlab_TR – Faz Planı (TODO)

Kaynak: `docs/promptlab_TR_Proje_Raporu.docx` (Bölüm 14, Tablo 29: G1–G12). Her faz küçük, test edilebilir ve tek başına birleştirilebilir bir iş paketidir.
Sorumlu: **GVU** Göktuğ Vefa Uysal · **EU** Emre Umar · **ND** Nabi Doğan. İşaret: `[x]` bitti, `[ ]` yapılacak.

**Her fazın bitiş şartı (Definition of Done):** testler yeşil · lint/tip temiz · güvenlik + KVKK kuralları kontrol edildi · sır/kişisel veri commit'te yok · README/.env.example/PLAN güncel · PR en az bir kişi tarafından incelendi.

---

## Faz 1 – Temel altyapı, güvenlik iskeleti ve geliştirme ortamı  *(Rapor G1/G3 hazırlığı)*
- [x] GVU: Depo yapısı, `.gitignore`, `.editorconfig`, `.env.example`
- [x] GVU: Cursor kuralları (`.cursor/rules/`), `AGENTS.md`
- [x] GVU: Backend iskeleti – FastAPI, ayar yönetimi (`pydantic-settings`), `/api/v1/health`, güvenlik başlıkları, kısıtlı CORS, üretimde API belgesi kapalı
- [x] GVU: Backend testleri (sağlık ucu, güvenlik başlıkları, eksik `SECRET_KEY` ile açılmama)
- [x] EU: Frontend iskeleti – Vite + React + TypeScript (`strict`), `lang="tr"`, ilk sayfa ve test
- [x] GVU: `docker-compose.yml` (PostgreSQL yalnızca yerel erişim) ve backend `Dockerfile` (root olmayan kullanıcı)
- [x] ND: GitHub Actions CI (backend test+lint, frontend tip+test+build, sır taraması), PR şablonu, `SECURITY.md`
- [x] ND: `pre-commit` yapılandırması (ruff, gitleaks, uç satır/boşluk kontrolleri)
- [x] Tüm üyeler: depoyu klonla, ortamı kur, README'deki komutlarla testleri çalıştır (herkes en az 1 commit/PR)
- [x] GVU: GitHub'da `main` dal koruması (PR + CI zorunlu) aç

## Faz 2 – Veritabanı  *(G3: H3–H4)*
- [x] GVU: SQLAlchemy modelleri – rapor Bölüm 11 (12 tablo), adlar ve ilişki kuralları birebir
- [x] GVU: Alembic ilk migration (+ `downgrade`), indeksler
- [x] GVU: Seed: roller (Öğrenci, Eğitmen, Yönetici), örnek **sahte** kategori/rozet verisi
- [x] ND: Veritabanı testleri (kısıtlar, CASCADE/SET NULL davranışları)
- [x] ND: ER diyagramı ile şemanın uyum kontrolü (`docs/`)

## Faz 3 – Kimlik doğrulama, yetkilendirme ve KVKK kayıt akışı  *(G4: H4–H6)*
- [x] GVU: Kayıt (aydınlatma metni + ayrı açık rıza + yaş/veli onayı akışı), giriş, çıkış, şifre sıfırlama
- [x] GVU: bcrypt (≥12), JWT (30 dk / 7 gün), 5 hatalı denemede 15 dk kilit
- [x] GVU: `require_role` bağımlılığı; yetkisiz → 403 testleri (%100)
- [x] EU: Kayıt/giriş/şifre sıfırlama ekranları (erişilebilir formlar, Türkçe hata mesajları)
- [ ] ND: Aydınlatma metni ve rıza metni taslağı (`docs/kvkk/`), güvenlik test listesi

## Faz 4 – Arayüz altyapısı ve tasarım sistemi  *(G2 çıktılarının koda dökülmesi: H2–H4)*
- [x] EU: Tailwind CSS, renk/tipografi belirteçleri (kontrast ≥ 4,5:1), temel bileşenler (Button, Input, Alert, Modal)
- [x] EU: Düzen (header/nav/footer), yönlendirme, korumalı rotalar
- [x] EU: API istemci katmanı (`src/api/`), merkezi hata yönetimi
- [x] ND: Erişilebilirlik kontrol listesi + `axe` taraması (ER-01…ER-07)

## Faz 5 – Modül, ders ve alıştırma yönetimi  *(G5: H6–H8)*
- [x] GVU: Modül/ders/alıştırma API'leri (listeleme, detay, eğitmen CRUD, rol kontrollü)
- [x] EU: Öğrenme ekranları (modül listesi, ders görüntüleme, alıştırma sayfası)
- [x] ND: İlk ders içerikleri ve alıştırma ölçütleri (Türkçe, sade dil)
- [x] ND: API ve ekran testleri

Fazın ekip incelemesi ve CI durumu GitHub PR’ından takip edilir.

## Faz 6 – Yapay zekâ geri bildirim servisi  *(G6: H7–H10)*
- [x] GVU: `AIProvider` soyutlaması + sahte sağlayıcı (test) + gerçek sağlayıcı (ortam değişkeniyle)
- [x] GVU: **Kişisel veri maskeleme** (T.C. kimlik, telefon, e-posta, IBAN) – göndermeden önce zorunlu
- [x] GVU: Hız sınırı (10/dk) + günlük deneme sınırı; zaman aşımı/yeniden deneme
- [x] GVU: Çıktı doğrulama (0–100 puan + ölçüt gerekçeleri), "itiraz et" ucu
- [x] EU: Prompt giriş ve geri bildirim ekranı ("YZ tarafından üretildi" uyarısı)
- [x] ND: Maskeleme ve prompt-injection testleri; yedek servis geçiş denemesi

## Faz 7 – Prompt kütüphanesi ve topluluk  *(G7: H9–H11)*
- [x] ND: Paylaşma, arama, kategori filtresi, puanlama (kullanıcı başına 1 oy), kopyalama – API
- [x] ND: Moderasyon akışı (onay, şikâyet, otomatik anahtar kelime ve kişisel veri taraması)
- [x] EU: Kütüphane ekranları
- [x] GVU: İnceleme ve yetki kontrolleri

## Faz 8 – İlerleme, rozet, paneller ve KVKK hakları  *(G8: H10–H12)*
- [x] GVU: İlerleme/puan/rozet mantığı, deneme geçmişi
- [x] EU: Öğrenci, eğitmen ve yönetici panoları
- [x] GVU: Eğitmen raporları – yalnızca anonim ve toplu (en az 5 kişilik grup)
- [x] ND: Veri indirme, hesap silme/anonimleştirme (FR-20), silme zamanlaması (30 gün) ve testleri

## Faz 9 – Entegrasyon, güvenlik ve erişilebilirlik testleri  *(G9: H11–H13)*
- [x] ND: Entegrasyon ve uçtan uca testler (Playwright), test raporu
- [x] ND: `pip-audit`, `npm audit`, OWASP kontrol listesi, sır taraması
- [x] EU: Lighthouse/axe, klavye ve ekran okuyucu (NVDA) taraması
- [x] GVU: Performans hedefleri (PF-01…PF-06) ölçümü ve düzeltmeler

## Faz 10 – Kullanılabilirlik testi (pilot)  *(G10: H12–H13)*
- [ ] ND: SUS anketi ve görev senaryoları, katılımcı bilgilendirme/rıza formu (anonim veri)
- [ ] EU: Pilot uygulaması ve gözlem notları
- [ ] GVU: Bulguların düzeltilmesi

## Faz 11 – Dağıtım, yedekleme ve belgeler  *(G11: H13–H14)*
- [ ] GVU: Üretim yapılandırması (HTTPS, Nginx, güvenlik başlıkları, gizli anahtarlar sunucuda)
- [ ] GVU: Günlük yedek (7 gün saklama) ve geri dönüş denemesi
- [ ] ND: Kullanım kılavuzu, API belgesi, KVKK/etik belgeleri son hâli
- [ ] EU: Üretim arayüz kontrolü

## Faz 12 – Final sunumu ve teslim  *(G12: H14)*
- [ ] Hepsi: Sunum, nihai rapor güncellemesi, depo temizliği (sır/kişisel veri taraması), etiket (`v1.0.0`)

---
### Notlar
- Faz sırası bağımlılık sırasıdır; Faz 4 (arayüz) Faz 2–3 ile paralel yürütülebilir.
- Yeni gereksinim veya kapsam değişikliği bu dosyaya eklenmeden koda girmez.
- Gerçek kullanıcılara açılmadan önce hukuk danışmanlığı ve VERBİS durumu netleştirilir.
- Faz 3: e-posta doğrulama Faz 11'e ertelendi.
- Faz 3: veli onayı yalnızca beyandır (`veli_onayi_beyani`); gerçek doğrulama hukuki karardır.
