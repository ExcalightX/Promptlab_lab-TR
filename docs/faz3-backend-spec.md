# Faz 3 – Backend Spesifikasyonu (kimlik doğrulama, yetkilendirme, KVKK kayıt)

Kapsam: yalnızca `backend/`. Kaynak gereksinimler: FR-01, FR-02, GS-02, GS-03, GS-04, GS-05, GS-08, FR-20 (hazırlık). Kurallar: `.cursor/rules/01-guvenlik.mdc`, `02-kvkk-gizlilik.mdc`.

## Kararlar
- Erişim belirteci: JWT, 30 dk, yanıt gövdesinde; istemci bellekte tutar. Claim: `sub`, `type=access`, `iat`, `exp`.
- Yenileme belirteci: 7 gün, rastgele; **HttpOnly + SameSite=Strict** çerez (`Secure` yalnızca üretimde, çerez yolu `/api/v1/auth`). DB'de yalnızca SHA-256 özeti. Her `/refresh` çağrısında döndürülür (rotation); iptal edilmiş belirteç tekrar kullanılırsa 401.
- Şifre: bcrypt, maliyet 12 (altı kabul edilmez), en az 10 karakter, e-posta ile aynı olamaz. Düz şifre loga/yanıta/teste yazılmaz.
- Kilit: 5 ardışık hatalı girişte `kilit_bitis = şimdi+15 dk`; kilitliyken doğru şifre de reddedilir; başarılı girişte sayaç sıfırlanır; süre dolunca açılır.
- Hata mesajları genel: giriş hatasında her zaman "E-posta veya şifre hatalı" (kullanıcı yokken de sahte bcrypt çalıştır → zamanlama farkı yok). Şifre sıfırlama isteği e-posta kayıtlı olsun olmasın aynı 202.
- Şifre sıfırlama jetonu: 30 dk, tek kullanımlık, DB'de yalnızca özeti. Onaylanınca kullanıcının tüm yenileme belirteçleri iptal edilir.
- Kayıt: `ad_soyad, eposta, sifre, dogum_yili, kvkk_onayi (true zorunlu, ayrı alan), veli_onayi_beyani`. `dogum_yili` makul aralıkta olmalı; 18 yaş altıysa `veli_onayi_beyani=true` zorunlu (`veli_onayi` alanına yazılır). `kvkk_onay_tarihi` (UTC) ve `kvkk_metin_surumu` **sunucuda** atanır. Rol: Öğrenci. Yinelenen e-postada ayrıntı sızdırmayan hata.
- E-posta doğrulama Faz 11'e ertelendi (PLAN.md'ye not düş). Veli onayı yalnızca beyan; gerçek doğrulama hukuki karar (PLAN.md'ye not düş).
- E-posta gönderimi: `MailSender` arayüzü + `ConsoleMailSender` (yalnızca `APP_ENV=development`; bağlantıyı konsola yazar; e-posta adresi ve jeton loglanmaz; üretimde bu sender çalışmaz).

## Şema eklemeleri (ayrı Alembic migration, upgrade+downgrade)
- `kullanicilar`: `basarisiz_giris_sayisi INTEGER NOT NULL DEFAULT 0`, `kilit_bitis TIMESTAMP NULL`, `kvkk_metin_surumu VARCHAR(20) NOT NULL DEFAULT 'v1'`
- `yenileme_jetonlari`: `jeton_id` PK, `kullanici_id` FK CASCADE, `jeton_ozeti` UNIQUE, `olusturma_zamani`, `bitis_zamani`, `iptal_edildi_mi`
- `sifre_sifirlama_jetonlari`: `jeton_id` PK, `kullanici_id` FK CASCADE, `jeton_ozeti` UNIQUE, `bitis_zamani`, `kullanildi_mi`
- Gerekçe: kilit, çıkışta iptal, sıfırlama ve rıza sürümü için rapor şemasında yer yok; kişisel veri eklenmiyor. `docs/veritabani_semasi.md`'ye "Faz 3 eklemeleri" bölümü ekle.

## Uçlar (`/api/v1`)
`POST /auth/register` · `POST /auth/login` · `POST /auth/refresh` · `POST /auth/logout` · `POST /auth/sifre-sifirlama/istek` · `POST /auth/sifre-sifirlama/onay` · `GET /me`
- `app/api/deps.py`: `get_current_user` (Bearer, yalnızca `type=access`, aktif kullanıcı), `require_role(*roller)` (yetkisiz → 403, oturumsuz → 401).
- Yanıtlarda `sifre_hash`, `jeton_ozeti` ve iç alanlar asla olmaz. İş mantığı `services/` altında, yönlendiriciler ince kalır. Zaman `UTC`, testte enjekte edilebilir.
- Bağımlılıklar (yalnızca bunlar, sürüm sabit): `bcrypt`, `PyJWT`, `email-validator`.

## Zorunlu testler (gerçek PostgreSQL, sahte veri)
1. Birim: hash/doğrula, yanlış şifre, süresi geçmiş/kurcalanmış JWT, tür karışıklığı (refresh ≠ access).
2. Uçlar: her uç için başarılı + 422 + yetkisiz durum.
3. GS-04: test amaçlı yönetici-yalnız uçta Öğrenci/Eğitmen %100 403, oturumsuz 401.
4. Yanıtlarda `sifre_hash`/`jeton_ozeti` yok; giriş hatası mesajları aynı (var olan/olmayan e-posta).
5. Kilit: 5 hata → kilit, 15 dk sonra açılır; doğru şifre kilitliyken reddedilir.
6. Rotation: eski yenileme belirteci ikinci kullanımda 401; çıkıştan sonra 401.
7. Sıfırlama: tek kullanımlık, 30 dk sonra geçersiz, onaydan sonra eski oturumlar düşer.
8. KVKK: `kvkk_onayi=false` reddedilir; 18 yaş altı beyansız reddedilir; `kvkk_onay_tarihi` ve sürüm sunucuda dolar; loglarda e-posta/jeton/şifre yok (`caplog`).

## Bitiş şartı
`pytest`, `ruff check .`, `ruff format --check .` temiz. `docs/kimlik-dogrulama-tasarimi.md` (akış + kararlar, kısa), README (uçlar), `.env.example` (yeni ayarlar), `docs/PLAN.md` Faz 3 backend maddeleri güncel. Parola/sır/gerçek veri hiçbir dosyada yok.
