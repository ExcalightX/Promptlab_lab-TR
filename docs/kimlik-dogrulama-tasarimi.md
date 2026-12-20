# Kimlik doğrulama tasarımı (Faz 3)

Kaynak: `docs/faz3-backend-spec.md`, GS-02…GS-05, GS-08, FR-01, FR-02, KVKK kuralları. Bu belge kısa akış ve karar özetidir.

## Kararlar

- Erişim belirteci: JWT (HS256), 30 dakika, yanıt gövdesinde. Claim: `sub`, `type=access`, `iat`, `exp`. İstemci bellekte tutar.
- Yenileme belirteci: 7 gün, kriptografik rastgele. `HttpOnly` + `SameSite=Strict` çerez; `Secure` yalnızca üretimde; yol `/api/v1/auth`. Veritabanında yalnızca SHA-256 özeti. Her `/auth/refresh` çağrısında döndürülür. İptal edilmiş belirtecin yeniden kullanımı 401.
- Şifre: bcrypt, maliyet 12. En az 10 karakter; e-posta ile aynı olamaz. Düz şifre loga, yanıta veya teste yazılmaz.
- Kilit: 5 ardışık hatalı girişte `kilit_bitis = şimdi + 15 dk`. Kilitliyken doğru şifre de reddedilir. Başarılı girişte sayaç sıfırlanır. Süre dolunca kilit açılır.
- Giriş hatası her zaman `E-posta veya şifre hatalı`. Kullanıcı yokken sahte bcrypt çalışır (zamanlama farkı yok).
- Şifre sıfırlama isteği e-posta kayıtlı olsun olmasın aynı 202. Jeton 30 dk, tek kullanımlık, DB'de yalnızca özet. Onayda kullanıcının tüm yenileme belirteçleri iptal edilir.
- Kayıt alanları: `ad_soyad`, `eposta`, `sifre`, `dogum_yili`, `kvkk_onayi`, `veli_onayi_beyani`. `kvkk_onayi=true` zorunlu ve ayrı alandır. 18 yaş altı için `veli_onayi_beyani=true` zorunludur (`veli_onayi` sütununa yazılır). `kvkk_onay_tarihi` (UTC) ve `kvkk_metin_surumu` sunucuda atanır. Varsayılan rol: Öğrenci. Yinelenen e-postada ayrıntı sızdırılmaz.
- E-posta doğrulama Faz 11'e ertelendi. Veli onayı yalnızca beyandır; gerçek doğrulama hukuki karardır.
- E-posta gönderimi: `MailSender` arayüzü. `ConsoleMailSender` yalnızca `APP_ENV=development` iken bağlantıyı konsola yazar; e-posta adresi ve jeton loglanmaz. Üretimde bu gönderici çalışmaz.

## Akışlar

1. **Kayıt** → girdi doğrulanır → KVKK ve yaş/veli kontrolü → şifre özetlenir → Öğrenci rolüyle kullanıcı yazılır → 201, iç alan yok.
2. **Giriş** → kilit kontrolü → şifre doğrulama (yoksa sahte bcrypt) → hata ise sayaç/kilit → başarıda erişim JWT + yenileme çerezi.
3. **Yenileme** → çerezdeki belirteç özeti aranır → geçerliyse eski kayıt iptal, yeni çift üretilir → iptal/tekrar kullanım 401.
4. **Çıkış** → mevcut yenileme belirteci iptal edilir, çerez silinir.
5. **Şifre sıfırlama isteği** → her durumda 202. Kayıtlıysa özet saklanır ve geliştirmede bağlantı konsola yazılır.
6. **Şifre sıfırlama onayı** → jeton özeti, süre ve tek kullanım kontrolü → yeni şifre → tüm yenileme belirteçleri iptal.
7. **`GET /me`** → Bearer erişim JWT (`type=access`), aktif kullanıcı. `require_role` yetkisizde 403, oturumsuzda 401.

## Şema

Rapor şemasında kilit, çıkışta iptal, sıfırlama ve rıza sürümü için yer yoktur. Faz 3 ekleri kişisel veri eklemez: `kullanicilar` üzerine kilit/sayaç/rıza sürümü sütunları; `yenileme_jetonlari` ve `sifre_sifirlama_jetonlari` tabloları. Ayrıntı: `docs/veritabani_semasi.md` → Faz 3 eklemeleri.
