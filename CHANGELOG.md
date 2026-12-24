# Değişiklik Günlüğü (CHANGELOG)

Bu dosya **promptlab_TR** projesindeki sürümleri ve faz bazlı kilometre taşlarını özetler.

## [1.0.0] – 2026-12-24

### Faz 1–4: Altyapı, Veritabanı, Kimlik ve Tasarım Sistemi
- FastAPI + React/TypeScript + PostgreSQL + Docker geliştirme iskeleti, GitHub Actions CI (`ruff`, `pytest`, `tsc`, `vitest`, `gitleaks`, `pip-audit`, `npm audit`), `pre-commit` ve `SECURITY.md`.
- 12+ tablolu SQLAlchemy/Alembic şeması, indeksler, kısıtlar ve sahte seed verileri.
- `bcrypt` (12) parola özeti, JWT (`30 dk` / `7 gün` HttpOnly çerez), 5 hatalı denemede 15 dk kilit, `require_role` RBAC, KVKK ve 18 yaş altı veli onayı kayıt akışı.
- WCAG 2.1 AA uyumlu tasarım belirteçleri (kontrast ≥ 4,5:1), erişilebilir UI bileşenleri ve `vitest-axe` taramaları.

### Faz 5–8: Öğrenme, YZ Değerlendirme, Kütüphane ve Panolar
- Modül, ders ve alıştırma listeleme/detay ekranları ile eğitmen/yönetici CRUD yönetimi.
- `AIProvider` soyutlaması, zorunlu kişisel veri maskeleme (T.C. kimlik, telefon, e-posta, IBAN), 10/dk hız sınırı, günlük kota, ölçüt gerekçeli puanlama ve itiraz akışı.
- Topluluk prompt kütüphanesi (arama, kategori filtresi, kopyalama, 1 oy puanlama, şikâyet ve yönetici moderasyonu).
- Öğrenci, anonim eğitmen (≥ 5 öğrenci) ve yönetici panoları; KVKK JSON veri indirme, hesap düzeltme ve 30 gün zamanlamalı silme/anonimleştirme.

### Faz 9: Entegrasyon, Güvenlik, Erişilebilirlik ve Performans Doğrulaması
- 5 paketten oluşan Playwright E2E ve gerçek tarayıcı `@axe-core/playwright` testleri.
- OWASP Top 10 (A01–A10) ve performans (`PF-01`…`PF-06`) test paketleri; Google Lighthouse `100/100` Performance & Accessibility ölçümü.
- `pip-audit`, `npm audit --omit=dev` (0 açık) ve depo geneli sır taraması raporları.

### Faz 10: Kullanılabilirlik Testi (Pilot) ve İyileştirmeler
- Brooke (1996) Türkçe SUS anketi, `G-01`…`G-06` görev senaryoları, KVKK uyumlu anonim bilgilendirme/onay formu ve pilot gözlem protokolü.
- Erişilebilir 404 (`Sayfa bulunamadı`) ekranı, ana sayfa hızlı başlangıç bağlantıları, şifre sıfırlama kurtarma bağlantısı ve `KB-02`/`KB-05`/`KB-06` E2E doğrulama testleri.

### Faz 11–12: Üretim Dağıtımı, Yedekleme, Belgeler ve Final Teslimi
- Üretim Nginx (`TLS 1.2/1.3`, HTTP→HTTPS `301`, HSTS, CSP), `docker-compose.prod.yml`, `frontend/Dockerfile` ve `.env.production.example`.
- Günlük 7 gün saklamalı PostgreSQL yedekleme (`backup_db.sh`), SHA-256 doğrulamalı geri dönüş betiği (`restore_db.sh`) ve cron tanımı.
- Kullanım kılavuzu, 36 uç noktalı REST API belgesi, son hâl KVKK/etik belgeleri, final sunumu ve `v1.0.0` teslim raporu.
