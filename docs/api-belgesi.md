# promptlab_TR – REST API Belgesi (`/api/v1`)

Sürüm: `1.0` · Tarih: 24 Aralık 2026 · Biçim: JSON (`application/json`)

> **Üretim Güvenlik Notu:** `APP_ENV=production` ortamında `/docs`, `/redoc` ve `/openapi.json` uçları güvenlik gereği kapalıdır (`404`). Yerel geliştirmede etkileşimli şema `http://localhost:8000/docs` adresinden incelenebilir.

---

## 1. Kimlik Doğrulama, Çerezler ve Güvenlik Başlıkları

- **Erişim Belirteci:** `Authorization: Bearer <access_token>` (JWT `HS256`, ömür **30 dk**, `type="access"`).
- **Yenileme Belirteci:** `yenileme_jetonu` adlı `HttpOnly`, `SameSite=Strict` (üretimde `Secure`) çerezde taşınır (ömür **7 gün**, yol `/api/v1/auth`). Her `/auth/refresh` çağrısında jeton döndürülür; eski jeton iptal edilir.
- **Hız / Kilitleme Sınırları:**
  - Giriş: 5 ardışık hatalı denemede **15 dk** kilit; genel mesaj (`E-posta veya şifre hatalı`).
  - YZ Değerlendirme: kullanıcı başına **10 istek/dakika** + günlük alıştırma kotası.
- **Güvenlik Başlıkları (tüm yanıtlarda):** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'`, üretimde `Strict-Transport-Security`.
- **Standart Hata Kodları:** `401` (oturum yok/geçersiz), `403` (yetkisiz rol veya kaynak sahipliği hatası — `GS-04`), `404` (kayıt yok), `409` (çakışma), `422` (Pydantic doğrulama veya kişisel veri reddi), `429` (hız/kota sınırı).

---

## 2. Uç Nokta Kataloğu

### 2.1 Sistem
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/health` | Herkes | `200` | Servis sağlık durumu (`{"status": "ok"}`); iç bilgi sızdırmaz |

### 2.2 Kimlik Doğrulama (`/api/v1/auth` & `/api/v1/me`)
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Herkes | `201` | Yeni Öğrenci kaydı (`kvkk_onayi=true` zorunlu; 18 yaş altı `veli_onayi_beyani=true`) |
| `POST` | `/api/v1/auth/login` | Herkes | `200` | Erişim JWT’si döner, `yenileme_jetonu` HttpOnly çerezini ayarlar |
| `POST` | `/api/v1/auth/refresh` | Yenileme çerezi | `200` | Yenileme jetonunu döndürür ve yeni erişim JWT’si verir |
| `POST` | `/api/v1/auth/logout` | Yenileme çerezi | `204` | Yenileme jetonunu iptal eder ve çerezi siler |
| `POST` | `/api/v1/auth/sifre-sifirlama/istek` | Herkes | `202` | Her durumda genel `202` yanıtı döner (hesap varlığı sızdırmaz) |
| `POST` | `/api/v1/auth/sifre-sifirlama/onay` | Herkes | `200` | Tek kullanımlık 30 dk jetonla şifreyi günceller, aktif oturumları kapatır |
| `GET` | `/api/v1/me` | Oturumlu | `200` | Oturumdaki kullanıcının açık profil bilgileri (`sifre_hash` içermez) |

### 2.3 Öğrenme İçeriği
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/moduller` | Öğrenci, Eğitmen, Yönetici | `200` | Yayımlanmış modülleri listeler (isteğe bağlı `?seviye=baslangic\|orta\|ileri`) |
| `GET` | `/api/v1/moduller/{id}` | Öğrenci, Eğitmen, Yönetici | `200` | Yayımlanmış modül ve sıralı ders listesi |
| `GET` | `/api/v1/dersler/{id}` | Öğrenci, Eğitmen, Yönetici | `200` | Ders içeriği, görsel/alt metni ve alıştırmaları |
| `GET` | `/api/v1/alistirmalar/{id}` | Öğrenci, Eğitmen, Yönetici | `200` | Alıştırma görevi ve ağırlıklı değerlendirme ölçütleri |

### 2.4 İçerik Yönetimi (`/api/v1/icerik-yonetimi`)
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/icerik-yonetimi/moduller` | Eğitmen, Yönetici | `200` | Taslaklar dahil tüm modüller |
| `GET` | `/api/v1/icerik-yonetimi/moduller/{id}` | Eğitmen, Yönetici | `200` | Modül detayı (taslak dahil) |
| `POST` | `/api/v1/icerik-yonetimi/moduller` | Eğitmen, Yönetici | `201` | Yeni modül oluşturur |
| `PUT` | `/api/v1/icerik-yonetimi/moduller/{id}` | Eğitmen, Yönetici | `200` | Modülü günceller (`yayinda_mi` dahil) |
| `DELETE` | `/api/v1/icerik-yonetimi/moduller/{id}` | Eğitmen, Yönetici | `204` | Modülü siler |
| `GET` | `/api/v1/icerik-yonetimi/dersler/{id}` | Eğitmen, Yönetici | `200` | Ders detayı |
| `POST` | `/api/v1/icerik-yonetimi/dersler` | Eğitmen, Yönetici | `201` | Yeni ders oluşturur |
| `PUT` | `/api/v1/icerik-yonetimi/dersler/{id}` | Eğitmen, Yönetici | `200` | Dersi günceller |
| `DELETE` | `/api/v1/icerik-yonetimi/dersler/{id}` | Eğitmen, Yönetici | `204` | Dersi siler |
| `GET` | `/api/v1/icerik-yonetimi/alistirmalar/{id}` | Eğitmen, Yönetici | `200` | Alıştırma detayı |
| `POST` | `/api/v1/icerik-yonetimi/alistirmalar` | Eğitmen, Yönetici | `201` | Yeni alıştırma oluşturur (ölçüt ağırlık toplamı 100) |
| `PUT` | `/api/v1/icerik-yonetimi/alistirmalar/{id}` | Eğitmen, Yönetici | `200` | Alıştırmayı günceller |
| `DELETE` | `/api/v1/icerik-yonetimi/alistirmalar/{id}` | Eğitmen, Yönetici | `204` | Alıştırmayı siler |

### 2.5 Yapay Zekâ Değerlendirme
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/alistirmalar/{id}/deneme-hakki` | Öğrenci, Eğitmen | `200` | Kalan günlük hak ve yenilenme zamanı |
| `POST` | `/api/v1/alistirmalar/{id}/denemeler` | Öğrenci, Eğitmen | `201` | Prompt değerlendirme (≤ 2000 karakter, KV maskeleme + 10/dk hız sınırı) |
| `PUT` | `/api/v1/denemeler/{id}/itiraz` | Deneme sahibi (Öğrenci, Eğitmen) | `204` | Değerlendirme sonucuna itiraz kaydeder |

### 2.6 Prompt Kütüphanesi ve Moderasyon (`/api/v1/kutuphane`)
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/kutuphane/kategoriler` | Herkes | `200` | Kategori listesi |
| `GET` | `/api/v1/kutuphane/promptlar` | Herkes | `200` | Yayındaki promptlar (`?q=`, `?kategori_id=`, `?sayfa=`) |
| `GET` | `/api/v1/kutuphane/promptlar/{id}` | Herkes | `200` | Yayındaki prompt detayı, ortalama puan ve yorumlar |
| `GET` | `/api/v1/kutuphane/paylasimlarim` | Oturumlu | `200` | Kullanıcının kendi paylaşımları ve moderasyon durumu |
| `POST` | `/api/v1/kutuphane/promptlar` | Oturumlu | `201` | Yeni prompt paylaşır (kişisel veri içeriyorsa `422` ile reddedilir) |
| `PUT` | `/api/v1/kutuphane/promptlar/{id}/puan` | Oturumlu | `200` | 1–5 puan ve isteğe bağlı yorum (kullanıcı başına 1 oy, güncellenebilir) |
| `PUT` | `/api/v1/kutuphane/promptlar/{id}/sikayet` | Oturumlu | `204` | İçerik şikâyeti (`kisisel_veri`, `uygunsuz_icerik`, `spam`, `diger`) |
| `GET` | `/api/v1/kutuphane/moderasyon` | Yönetici | `200` | İnceleme bekleyen ve şikâyetli prompt kuyruğu |
| `PUT` | `/api/v1/kutuphane/moderasyon/{id}` | Yönetici | `204` | Onayla (`yayinda`) veya gerekçeli reddet (`reddedildi`) |

### 2.7 Panolar ve KVKK Hesap Hakları
| Yöntem | Yol | Yetki | Durum | Açıklama |
|---|---|---|---|---|
| `GET` | `/api/v1/panolar/ogrenci` | Öğrenci | `200` | Toplam puan, modül/ders ilerlemesi, rozetler, son 50 deneme |
| `PUT` | `/api/v1/dersler/{id}/ilerleme` | Öğrenci | `200` | Ders ilerlemesini (`devam`/`tamamlandi`) kaydeder |
| `GET` | `/api/v1/panolar/egitmen` | Eğitmen, Yönetici | `200` | Yalnızca ≥ 5 öğrencili alıştırmalar için anonim toplu istatistik |
| `GET` | `/api/v1/panolar/yonetici` | Yönetici | `200` | Günlük kullanım, YZ belirteç özeti ve sayfalı hesap listesi |
| `PATCH` | `/api/v1/panolar/yonetici/hesaplar/{id}` | Yönetici | `200` | Kullanıcı rolünü veya aktiflik durumunu günceller |
| `GET` | `/api/v1/me/veriler` | Oturumlu | `200` | İlgili kişinin tüm verilerini JSON ek dosyası olarak indirir (`Cache-Control: no-store`) |
| `PATCH` | `/api/v1/me` | Oturumlu | `200` | Mevcut şifre doğrulamasıyla hesap bilgilerini düzeltir |
| `POST` | `/api/v1/me/silme-talebi` | Oturumlu | `202` | Oturumu kapatır, 30 gün içinde silme ve anonimleştirme zamanlar |
