# promptlab_TR – Final Sunumu (`v1.0.0`)

**Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu**
Bartın Meslek Yüksekokulu · Elektronik ve Otomasyon Bölümü / Yapay Zekâ Operatörlüğü · PRJ300 · Aralık 2026

---

## Slayt 1 – Kapak
- **Proje Adı:** `promptlab_TR`
- **Slogan:** Herkes için ücretsiz, uygulamalı, güvenli ve erişilebilir Türkçe prompt eğitim platformu.
- **Sürüm:** `v1.0.0` (12 Faz / G1–G12 tamamlandı)
- **Depo:** `ExcalightX/Promptlab_lab-TR`

---

## Slayt 2 – Problem ve Amaç
- **Sorun:** Üretken yapay zekâ araçları yaygınlaşırken Türkçe, uygulamalı, ölçüt bazlı geri bildirim sunan ve kişisel veri farkındalığı kazandıran ücretsiz eğitim ortamı eksiktir.
- **Amaç:** Öğrencilerin ve vatandaşların:
  1. Etkili prompt yazma (görev, bağlam, kısıt, biçim),
  2. Yapay zekâ çıktısını eleştirel değerlendirme,
  3. Kişisel verilerini koruyarak sorumlu yapay zekâ kullanma becerilerini kazanması.

---

## Slayt 3 – Kullanıcı Rolleri ve En Az Yetki Modeli
- **Misafir:** Ana sayfa, ders önizlemesi, prompt kütüphanesi arama/filtreleme/kopyalama.
- **Öğrenci:** Modüller, dersler, YZ geri bildirimli alıştırmalar, itiraz, öğrenci panosu (puan, rozet, son 50 deneme), kütüphane paylaşımı/puanlama ve KVKK hakları.
- **Eğitmen:** Modül/ders/alıştırma içerik yönetimi + en az **5 öğrencili** anonim toplu eğitmen raporları.
- **Yönetici:** Prompt kütüphanesi moderasyonu, rol/hesap yönetimi ve günlük kullanım özeti.

---

## Slayt 4 – Sistem Mimarisi ve Teknoloji Yığını
- **Üç Katmanlı Mimari:** `React + TypeScript + Tailwind SPA` → `FastAPI REST API` → `PostgreSQL 16`
- **Üretim Altyapısı:** Root olmayan Nginx (`TLS 1.2/1.3`, HTTP→HTTPS `301`, HSTS, CSP), Docker Compose, dahili veritabanı ağı.
- **YZ Katmanı:** Yalnızca sunucu tarafında çalışan `AIProvider` soyutlaması; istemciye asla API anahtarı gitmez.
- **Kalite ve CI/CD:** GitHub Actions (`ruff`, `pytest`, `tsc`, `vitest`, `gitleaks`, `pip-audit`, `npm audit`), Playwright E2E.

---

## Slayt 5 – Güvenlik ve KVKK (6698) Tasarımı
- **Kimlik ve Yetki (`GS-02`…`GS-04`):** `bcrypt` (maliyet 12), JWT (`30 dk` erişim / `7 gün` `HttpOnly` `SameSite=Strict` yenileme), 5 hatalı girişte 15 dk kilit, sunucu tarafı `require_role` (%100 HTTP 403).
- **Veri Minimizasyonu:** Yalnızca ad-soyad, e-posta, doğum yılı ve eğitim kayıtları; T.C. kimlik/telefon/adres/kart toplanmaz.
- **Otomatik Maskeleme (`GS-07`):** T.C. kimlik, telefon, e-posta ve IBAN (gizli Unicode karakterleri dahil) YZ’ye gitmeden maskelenir.
- **İlgili Kişi Hakları (`FR-20`):** JSON veri indirme, bilgi düzeltme, 30 günde kalıcı silme ve kütüphane paylaşımı anonimleştirme.

---

## Slayt 6 – Öğrenme Modülleri ve YZ Değerlendirme Akışı
- Seviye filtreli modüller (`Başlangıç`, `Orta`, `İleri`), sıralı dersler ve alternatif metinli görseller (`ER-05`).
- Ağırlıklı ölçütlere göre `0–100` puan ve her ölçüt için Türkçe gerekçe.
- Şeffaflık ve insan gözetimi: *"YZ tarafından üretildi ve hata içerebilir."* uyarısı ve tek tıkla **İtiraz et** akışı.
- Kötüye kullanım koruması: kullanıcı başına `10 istek/dk` hız sınırı + günlük deneme kotası + yedek model geçişi (`2 × 6 sn = 12 sn ≤ 15 sn`).

---

## Slayt 7 – Prompt Kütüphanesi, Moderasyon ve Panolar
- **Kütüphane (`/kutuphane`):** Arama, kategori filtresi, tek tıkla kopyalama, kullanıcı başına 1 oy (1–5) ve şikâyet akışı.
- **Moderasyon:** Kişisel veri içeren paylaşımlar `422` ile reddedilir; anahtar kelime taraması ve yönetici onayı olmadan yayımlanmaz.
- **Panolar (`/panom`):** Öğrenci ilerleme/rozet panosu, anonim eğitmen raporu (≥ 5 öğrenci), yönetici kullanım ve hesap yönetimi.

---

## Slayt 8 – Test, Güvenlik, Erişilebilirlik ve Performans Sonuçları (Faz 9)
- **Otomatik Testler:** Backend `pytest` (tüm birimler + PostgreSQL şema/OWASP/10k-satır performans testleri CI’da yeşil), Frontend Vitest `88/88`, Playwright E2E + gerçek tarayıcı axe `30/30`.
- **Erişilebilirlik (`ER-01`…`ER-07`):** Google Lighthouse **100/100 Accessibility**, 13 sayfada **0** WCAG 2.1 AA ihlali, `%200` yazı büyütme ve `360 px / 1920 px` taşma **0**.
- **Performans (`PF-01`…`PF-06`):** Lighthouse Performance **100/100** (`LCP 0,8 sn ≤ 3 sn`), okuma API `p95 3,12 ms ≤ 500 ms`, 200 eşzamanlı istekte **%0,00 hata** (`< %1`).
- **Bağımlılık & Sır Taraması:** `pip-audit` **0 açık**, `npm audit --omit=dev` **0 açık**, sır/PII taraması **0 bulgu**.

---

## Slayt 9 – Kullanılabilirlik ve Pilot Hazırlığı (Faz 10)
- **Pilot Materyalleri:** Brooke (1996) Türkçe SUS anketi (`KB-03 ≥ 70`), `G-01`…`G-06` görev senaryoları (`KB-02 ≤ 5 dk`, `KB-04 ≥ %90`), KVKK uyumlu anonim bilgilendirme/onay formu.
- **Ön Pilot Bulguları ve Düzeltmeler:**
  - Erişilebilir 404 (`Sayfa bulunamadı`) ekranı eklendi (`KB-05`, `KB-06`).
  - Ana sayfa 3 adımlı hızlı başlangıç ve doğrudan kütüphane/pano bağlantılarıyla güçlendirildi (`KB-02`, `KB-06`).
  - Şifre sıfırlama sayfasına tek tıkla yeni bağlantı isteme kurtarma yolu eklendi (`KB-05`).

---

## Slayt 10 – Üretim Dağıtımı, Yedekleme ve Belgeler (Faz 11)
- **Dağıtım:** `docker-compose.prod.yml`, `deploy/nginx/promptlab.conf`, `frontend/Dockerfile`, `.env.production.example` (üretim derlemesinde gömülü `localhost` **0**).
- **Yedekleme (`GS-09`):** Günlük otomatik sıkıştırılmış `pg_dump` (`umask 077`, SHA-256 doğrulama, **7 gün saklama**) ve doğrulama veritabanına güvenli geri dönüş betiği (`restore_db.sh`).
- **Son Hâl Belgeler:** Kullanım kılavuzu, 36 uç noktalı REST API belgesi, KVKK/etik belgeleri ve dağıtım kılavuzu.

---

## Slayt 11 – Canlı Demo Akışı (5 Dakika)
1. **Ana Sayfa ve Kütüphane (45 sn):** Misafir olarak ders önizlemesi ve `/kutuphane` arama + kopyalama.
2. **KVKK Kayıt ve Giriş (60 sn):** `/kayit` üzerinde 18 yaş altı veli onayı ve ayrı açık rıza kutusu → `/giris`.
3. **Ders ve YZ Değerlendirmesi (90 sn):** `/moduller` → ders → alıştırma promptu → ölçüt gerekçeli puan, *"YZ tarafından üretildi"* uyarısı ve **İtiraz et**.
4. **Pano ve KVKK Hakları (60 sn):** `/panom` ilerleme/rozet → `/me/veriler` JSON veri indirme ve 30 günlük silme akışı.
5. **Erişilebilirlik & 404 (45 sn):** Klavye ile `İçeriğe geç`, 360 px mobil menü ve `/olmayan-sayfa` kurtarma ekranı.

---

## Slayt 12 – Sonuç ve Sürdürülebilirlik
- 12 fazın tamamı planlandığı gibi küçük, testli ve incelenebilir Pull Request’lerle tamamlanmıştır.
- **Sonraki Adımlar:** 2 haftalık saha pilotundan gerçek SUS verilerinin toplanması, gerçek yayın öncesi hukuk danışmanlığı / VERBİS onayı ve SMTP e-posta doğrulamasının etkinleştirilmesi.
- **Teşekkürler & Sorular**
