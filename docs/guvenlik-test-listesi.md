> **TASLAK – yayına çıkmadan hukuk danışmanlığı gerekir**

# Güvenlik test listesi (GS-01 … GS-09)

Kaynak: proje raporu Tablo 7 (Güvenlik gereksinimleri) ve `.cursor/rules/01-guvenlik.mdc`.  
Mevcut otomatik testler `backend/tests/` altındadır. Bu liste, her madde için **nasıl sınanacağını** gösterir. Kod içermez.

Testleri çalıştırmak için (README, geliştirme ortamı):

```text
cd backend
pytest -q
```

Veritabanı testleri `TEST_DATABASE_URL` ister; veritabanı adı `_test` ile bitmelidir. Test verisi uydurmadır.

## `backend/tests/` altındaki dosyalar

| Dosya | Ne işe yarar? |
|---|---|
| `conftest.py` | Ortak test ayarları ve sahte yardımcılar. Tek başına gereksinim testi değildir. |
| `test_health.py` | Sağlık ucu; yanıtta iç bilgi sızmaması; bilinmeyen yolun 404 dönmesi |
| `test_security.py` | Güvenlik başlıkları, üretimde HSTS, CORS, `SECRET_KEY` zorunluluğu, joker CORS yasağı |
| `test_security_crypto.py` | bcrypt maliyet ≥ 12, şifre doğrulama, JWT süre/imza/tür kontrolü, belirteç özeti |
| `test_auth.py` | Kayıt, giriş, kilit, genel hata mesajı, JWT yenileme, GS-04 rol denetimi, yanıtlarda hash olmaması, loglarda e-posta/jeton/şifre olmaması |
| `test_db_engine.py` | `DATABASE_URL` yokken motorun açılmaması |
| `test_veritabani.py` | Şema, kısıtlar, silme kuralları (CASCADE / SET NULL), migration |

Depo genelinde ayrıca CI çalışır: `.github/workflows/ci.yml` (sır taraması: gitleaks; bağımlılık: `pip-audit`, `npm audit`).

---

## Test tablosu

| ID | Gereksinim (rapor) | Nasıl test edilir? | Mevcut test dosyaları | Durum |
|---|---|---|---|---|
| GS-01 | Tüm iletişim HTTPS üzerinden yapılmalıdır. TLS 1.2 veya üzeri; HTTP istekleri otomatik yönlendirilir. | **Otomatik:** üretim ayarında `Strict-Transport-Security` başlığının geldiğini, geliştirmede gelmediğini kontrol et. **Elle (üretim / Faz 11):** tarayıcı veya `openssl s_client` ile TLS ≥ 1.2 doğrula; `http://` isteğinin HTTPS’e yönlendiğini gör. Yerel geliştirmede HTTPS zorunlu değildir. | `test_security.py` (`test_hsts_enabled_in_production`, `test_security_headers_present`) | Kısmen: HSTS üretim başlığı var. TLS ve HTTP yönlendirmesi dağıtım aşamasında sınanır. |
| GS-02 | Şifreler düz metin saklanmamalıdır. bcrypt, maliyet ≥ 12; veritabanı incelemesiyle doğrulanır. | **Otomatik:** özet `$2` ile başlar, maliyet ≥ 12, düz şifre özetin içinde yoktur; API yanıtında `sifre_hash` yoktur. **Elle:** test veritabanında `kullanicilar.sifre_hash` sütununa bak; düz şifre görünmemeli. | `test_security_crypto.py` (`test_bcrypt_cost_is_at_least_twelve`, `test_hash_and_verify_password`, `test_wrong_password_rejected`); `test_auth.py` (`_assert_no_secrets`, kayıt/giriş/`/me` başarı testleri) | Karşılanıyor (otomatik test + şema). |
| GS-03 | Oturum yönetimi JWT ile yapılmalıdır. Erişim belirteci 30 dk, yenileme belirteci 7 gün. | **Otomatik:** erişim JWT’si üretilir ve çözülür; 31 dk sonra reddedilir; kurcalanmış imza reddedilir; `type=refresh` erişim yerine geçmez; yenileme çerezi `HttpOnly` ve `SameSite=Strict`; yenilemede belirteç döner, eskisi 401 olur; çıkıştan sonra yenileme 401. **Elle / ek test:** yenileme kaydının `bitis_zamani` alanının yaklaşık 7 gün olduğunu kontrol et. | `test_security_crypto.py` (`test_access_token_roundtrip`, `test_expired_access_token_rejected`, `test_tampered_access_token_rejected`, `test_refresh_type_claim_rejected_as_access`); `test_auth.py` (`test_login_success_sets_refresh_cookie`, `test_refresh_success_and_rotation`, `test_logout_success_then_refresh_rejected`, `test_me_rejects_refresh_token_as_bearer`) | Büyük ölçüde karşılanıyor. 7 günlük sürenin saat ilerletilerek otomatik sınanması henüz ayrı bir test adı olarak yoktur. |
| GS-04 | Rol tabanlı erişim denetimi. Yetkisiz uç noktalara erişimde %100 HTTP 403 (otomatik test). | **Otomatik:** oturumsuz istek 401; Öğrenci ve Eğitmen yönetici ucuna gidince 403; Yönetici 200. Yeni korumalı uç eklenince aynı üç durum yazılır. Ön yüzde düğmeyi gizlemek yeterli sayılmaz. | `test_auth.py` (`test_gs04_admin_endpoint_roles`, `test_me_unauthorized`) | Karşılanıyor (test amaçlı yönetici ucu). İlerideki eğitmen/yönetici uçları için testler eklenecek. |
| GS-05 | OWASP Top 10 önlemleri: ORM / parametreli sorgu, çıktı kodlama ve CSP (XSS), CSRF koruması. | **Otomatik:** CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` başlıkları; bilinmeyen `Origin` için CORS izni yok; izinli kaynak ayardan gelir; `*` reddedilir; bozuk girdi 422; hata yanıtında yığın izi yok; yinelenen e-postada ayrıntı sızmaz; giriş hatası her zaman aynı genel mesaj; 5 hatalı denemede 15 dk kilit. **Elle / sonraki faz:** React’te `dangerouslySetInnerHTML` kullanılmadığını kod incelemesiyle bak; üretimde API belgelerinin kapalı olduğunu doğrula. SQL için yalnızca ORM kullanıldığı kod incelemesiyle kontrol edilir. | `test_security.py` (başlıklar, CORS, üretimde `/docs` kapalı); `test_health.py` (`test_health_does_not_leak_internal_info`, `test_unknown_route_returns_404`); `test_auth.py` (422 doğrulama, `test_login_error_message_same_for_missing_and_wrong_password`, `test_lockout_after_five_failures_and_unlocks_after_fifteen_minutes`, `test_register_duplicate_email_hides_detail`); `test_veritabani.py` (ORM şeması ve kısıtlar) | Kısmen: başlık, CORS, girdi doğrulama ve genel hata mesajı var. XSS için ayrı ön yüz güvenlik testi henüz yok. |
| GS-06 | YZ servisi çağrılarında oran sınırlama. Kullanıcı başına dakikada en fazla 10 istek. | **Otomatik (Faz 6, henüz yok):** aynı kullanıcı 1 dakika içinde 10 başarılı/izinli istekten sonra 11. istekte sınır aşımı yanıtı almalı. Günlük deneme sınırı ayrıca sınanır. Testler gerçek YZ servisine bağlanmaz; sahte sağlayıcı kullanılır. | Henüz yok. İlgili iş Faz 6’dadır. | Bekliyor. |
| GS-07 | Prompt metinlerinde kişisel veri maskelenmelidir. T.C. kimlik no, telefon, e-posta ve IBAN, YZ servisine gitmeden maskelenir. | **Otomatik (Faz 6, henüz yok):** her kalıp için uydurma örnek ver; maskelemeden sonra ham değerin YZ isteğinde kalmadığını doğrula. Maskeleme atlanırsa test kırılmalı. Gerçek kişi verisi kullanılmaz. | Henüz yok. İlgili iş Faz 6’dadır. | Bekliyor. |
| GS-08 | Gizli anahtarlar kodda tutulmamalıdır. Ortam değişkeni; depoda anahtar taraması. | **Otomatik:** `SECRET_KEY` yoksa, kısaysa veya yer tutucuysa uygulama açılmaz; `DATABASE_URL` yoksa motor kurulmaz; loglarda e-posta, jeton ve şifre yoktur. **CI:** gitleaks sır taraması. **Elle:** `.env` dosyasının commit edilmediğini, `.env.example` içinde yalnızca sahte örnek olduğunu kontrol et. | `test_security.py` (`test_app_refuses_to_start_without_secret_key`, `test_short_secret_key_rejected`, `test_placeholder_secret_key_rejected`); `test_db_engine.py` (`test_engine_requires_database_url`); `test_auth.py` (`test_logs_do_not_contain_email_token_or_password`); CI: `.github/workflows/ci.yml` | Karşılanıyor (uygulama açılışı + CI taraması). |
| GS-09 | Düzenli yedekleme. Günlük otomatik yedek, 7 gün saklama; yedekten geri dönüş denemesi. | **Elle / Faz 11:** günlük yedek işinin çalıştığını, 7 günden eski yedeğin silindiğini, yedekten geri yüklemenin denendiğini kayda geçir. Yedek dosyalarına erişim sınırlı tutulur. Otomatik birim testi şu an yoktur. | Henüz yok. İlgili iş Faz 11’dedir. | Bekliyor. |

---

## Elle kontrol notları

1. Testlerde gerçek e-posta, gerçek şifre veya gerçek kişi adı kullanılmaz. Mevcut testler `example.com` ve “Sahte …” adları kullanır.
2. GS-04 için kabul ölçütü yüzde yüz 403’tür. Bir uç 200 veya 404 ile yetkisiz erişime izin verirse madde başarısız sayılır. Kaynak yoksa 404, yetki yoksa 403 beklenir.
3. GS-06 ve GS-07 Faz 6’da, GS-01’in TLS kısmı ile GS-09 Faz 11’de tamamlanır. Bu taslak liste, o fazlarda güncellenir.
4. Bağımlılık açığı taraması (`pip-audit`, `npm audit`) GS maddesi olarak ayrı numaralanmamıştır; CI’da çalışır ve bilinen açık varsa birleştirme yapılmaz.

Bu belge taslaktır. Yayına çıkmadan hukuk danışmanlığı ve güvenlik gözden geçirmesi gerekir.
