# Faz 9 – OWASP Güvenlik Denetimi, Bağımlılık ve Sır Taraması

Tarih: 23 Aralık 2026 · Kapsam: `promptlab_TR` (Faz 1–8 çıktıları üzerinde Faz 9 doğrulaması) · Referans: Proje Raporu Tablo 7 (`GS-01`…`GS-09`), OWASP Top 10 (2021), `.cursor/rules/01-guvenlik.mdc`, `.cursor/rules/02-kvkk-gizlilik.mdc`.

---

## 1. OWASP Top 10 (2021) ve GS-01…GS-09 Kontrol Listesi

| OWASP / Gereksinim | Kontrol Noktası | Uygulama Kanıtı | Doğrulama Testi | Durum |
|---|---|---|---|---|
| **A01 – Broken Access Control (`GS-04`)** | Rol tabanlı yetkilendirme sunucu tarafında (`require_role`); yetkisiz erişimde HTTP 403, oturumsuz erişimde HTTP 401; kaynak sahipliği (IDOR) doğrulaması | `backend/app/api/deps.py`, `backend/app/api/v1/learning.py`, `library.py`, `dashboard.py`, `evaluation.py` | `test_auth.py`, `test_learning.py`, `test_library.py`, `test_dashboard.py`, `test_owasp_security.py::test_a01_rbac_and_a03_sql_injection_on_database` | Geçti |
| **A02 – Cryptographic Failures (`GS-02`, `GS-03`, `GS-08`)** | Parolalar `bcrypt` (`BCRYPT_ROUNDS = 12`); `sifre_hash` hiçbir API yanıt şemasında yok; JWT HS256 (`access` 30 dk, `refresh` 7 gün, SHA-256 hashli saklama); `SECRET_KEY` en az 32 karakter ve yer tutucu yasak | `backend/app/core/security.py`, `backend/app/core/config.py`, `backend/app/schemas/auth.py` | `test_security.py`, `test_security_crypto.py`, `test_owasp_security.py::test_a02_*` | Geçti |
| **A03 – Injection (`GS-05`, `GS-07`)** | Tüm DB sorguları SQLAlchemy ORM / parametreli; `backend/app/` altında f-string ham SQL yok; tüm girdiler Pydantic ile doğrulanır; YZ çağrısından önce KV maskeleme (`T.C. kimlik`, `telefon`, `e-posta`, `IBAN`, Unicode NFKC/`Cf` temizliği) ve veri/komut ayrımı | `backend/app/services/privacy.py`, `backend/app/services/ai_provider.py`, `backend/app/services/library.py` | `test_evaluation.py`, `test_library.py`, `test_owasp_security.py::test_a03_*` | Geçti |
| **A04 – Insecure Design (`GS-06`, KVKK)** | YZ çağrıları için 10/dk hız sınırı ve günlük deneme kotası; eğitmen raporlarında en az 5 öğrenci anonim eşiği; 18 yaş altı veli onayı beyanı; 30 günlük hesap silme / anonimleştirme | `backend/app/services/evaluation.py`, `dashboard.py`, `account_rights.py` | `test_evaluation.py`, `test_dashboard.py`, Playwright `e2e/learning-and-evaluation.spec.ts` | Geçti |
| **A05 – Security Misconfiguration (`GS-01`, `GS-05`)** | Üretimde `/docs`, `/redoc`, `/openapi.json` kapalı; `DemoProvider` üretimde engelli; wildcard CORS (`*`) reddedilir; güvenlik başlıkları (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, `CSP`, üretimde `HSTS`) | `backend/app/main.py`, `backend/app/core/security_headers.py`, `backend/app/core/config.py` | `test_security.py`, `test_owasp_security.py::test_a05_production_hardening_and_demo_provider_blocked` | Geçti |
| **A06 – Vulnerable and Outdated Components** | Üretim bağımlılıkları `pip-audit` ve `npm audit --omit=dev` ile taranır; CI hattında her PR’da zorunlu çalışır | `.github/workflows/ci.yml`, `backend/requirements.txt`, `frontend/package-lock.json` | Bölüm 2 (`pip-audit`, `npm audit`) | Geçti (üretimde 0 açık) |
| **A07 – Identification & Authentication Failures (`GS-03`)** | 5 hatalı girişte 15 dk hesap kilidi; kullanıcı varlığını sızdırmayan sabit mesaj (`E-posta veya şifre hatalı`) ve zamanlama saldırısına karşı `dummy_verify_password`; tek kullanımlık 30 dk sıfırlama jetonu; refresh token rotasyonu ve HttpOnly çerez | `backend/app/services/auth.py`, `backend/app/core/security.py` | `test_auth.py`, `test_owasp_security.py::test_a02_jwt_rejects_alg_none_and_wrong_token_type`, Playwright `e2e/auth-and-kvkk.spec.ts` | Geçti |
| **A08 – Software & Data Integrity Failures** | Kilitli bağımlılık dosyaları (`package-lock.json`, sabitlenmiş `requirements.txt`); `main` dalı korumalı, PR + CI zorunlu; React tarafında `dangerouslySetInnerHTML` kullanılmıyor | `.github/workflows/ci.yml`, `frontend/src/` | Kod taraması (`dangerouslySetInnerHTML`: 0 eşleşme) ve CI kapıları | Geçti |
| **A09 – Security Logging & Monitoring Failures** | Hata yanıtlarında yığın izi (traceback), SQL veya iç dosya yolu dönmez; loglara parola, ham jeton veya prompt metni yazılmaz; içerik değişiklikleri `icerik_degisiklikleri` ve moderasyon kararları `prompt_moderasyonlari` tablolarında kaydedilir | `backend/app/main.py`, `backend/app/services/auth.py`, `learning.py`, `library.py` | `test_owasp_security.py::test_a09_errors_never_leak_stack_traces_or_internal_paths` | Geçti |
| **A10 – Server-Side Request Forgery (SSRF)** | Sunucunun tek dış isteği sabit `api.openai.com` adresine `HTTPSConnection` ile yapılır; kullanıcıdan URL alınıp sunucu tarafında çağrılmaz | `backend/app/services/ai_provider.py` | Kod incelemesi | Geçti |

> **Not (`GS-01` ve `GS-09`):** TLS 1.2+ sertifika sonlandırma, HTTP→HTTPS yönlendirme (Nginx) ve günlük otomatik yedekleme + geri dönüş denemesi (7 gün saklama) **Faz 11** üretim dağıtım aşamasında altyapı düzeyinde doğrulanacaktır; uygulama katmanı HSTS ve güvenlik başlıkları Faz 9’da doğrulanmıştır.

---

## 2. Bağımlılık Güvenlik Taraması (`pip-audit` & `npm audit`)

### 2.1 Python (`backend/`)
- **Komut (üretim):** `pip-audit -r backend/requirements.txt`
  - **Sonuç:** `No known vulnerabilities found` (**0 açık**)
- **Komut (geliştirme):** `pip-audit -r backend/requirements-dev.txt`
  - **Sonuç:** `No known vulnerabilities found` (**0 açık**)

### 2.2 Node.js (`frontend/`)
- **Komut (üretim / CI kapısı):** `npm audit --omit=dev --audit-level=high`
  - **Sonuç:** `found 0 vulnerabilities` (**0 açık**)
- **Komut (tüm geliştirme bağımlılıkları dahil):** `npm audit`
  - **Sonuç:** Yalnızca `devDependencies` (derleme/test araçları; son kullanıcı paketine `dist/` içine girmez) kapsamında 8 bildirim tespit edilmiştir:
    - `tinypool <= 2.1.1` (critical, `vitest` alt bağımlılığı)
    - `parse5 7.0.0–8.1.0` (high, `jsdom` alt bağımlılığı)
    - `esbuild <= 0.24.2` (moderate, `vite` geliştirme sunucusu)
    - `@vitest/mocker <= 4.1.11` (moderate, `vitest`)
  - **Risk Değerlendirmesi ve Aksiyon:** Bu paketler üretim derlemesinde (`dist/`) yer almadığından üretim yüzeyi etkilenmez (`npm audit --omit=dev` temizdir). Çözüm ana sürüm yükseltmesi (`vite@8`, `vitest@5`, `jsdom@31`) gerektirdiğinden Faz 1–8 koduna kırıcı değişiklik yapılmamış; geliştirme sunucusu yalnızca `localhost`’a bağlı tutulmuş ve sürüm yükseltmesi bakım maddesi olarak kaydedilmiştir.

---

## 3. Sır ve Kişisel Veri Taraması (`GS-08`)

- **CI Otomatik Tarama:** `.github/workflows/ci.yml` içindeki `gitleaks/gitleaks-action@v2` işi ve `.gitleaks.toml` kuralı her PR ve `main` birleştirmesinde tam git geçmişini tarar (`fetch-depth: 0`).
- **Yerel Faz 9 Desen Taraması:** Depodaki tüm metin/kaynak dosyaları (`182` dosya) API anahtarı (`AIza...`, `sk-...`, `ghp_`/`gho_`/`github_pat_`, `AKIA...`) ve özel anahtar (`BEGIN ... PRIVATE KEY`) kalıplarına karşı taranmıştır.
  - **Sonuç:** **0** gerçek sır/anahtar bulgusu.
  - `.env` dosyası `.gitignore` ile engellidir; yalnızca sahte yer tutucular içeren `.env.example` depoda bulunur.
  - `frontend/src/` altında `dangerouslySetInnerHTML` kullanımı: **0** eşleşme.

---

## 4. Tekrarlama Komutları

```bash
# Backend OWASP ve güvenlik testleri
cd backend
pytest -v tests/test_security.py tests/test_security_crypto.py tests/test_owasp_security.py
pip-audit -r requirements.txt
pip-audit -r requirements-dev.txt

# Frontend bağımlılık güvenlik denetimi
cd frontend
npm audit --omit=dev --audit-level=high
```
