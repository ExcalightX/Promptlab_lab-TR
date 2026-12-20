# promptlab_TR – Veritabanı Şeması (rapor Bölüm 11–12)

> Bu dosya `docs/promptlab_TR_Proje_Raporu.docx` içindeki Bölüm 11 ve 12'nin metin kopyasıdır. Şema için **tek kaynak** budur; sapma gerekirse önce buraya gerekçe yazılır.

Veritabanı, ilişkisel modele uygun olarak PostgreSQL için tasarlanmıştır ve üçüncü normal forma (3NF) uygundur. Tablo adları Türkçe karakter içermeyecek biçimde yazılmıştır. Aşağıda her tablo için sütunlar, veri tipleri, birincil anahtar (PK), yabancı anahtar (FK) ve kısıtlamalar verilmiştir.

## 11.1 roller

Kullanıcı rollerini (Öğrenci, Eğitmen, Yönetici) tutar.

**Tablo 15.** roller tablosu

| **Sütun** | **Veri tipi** | **Anahtar / kısıt** | **Açıklama**   |
|-----------|---------------|---------------------|----------------|
| rol_id    | SERIAL        | PK                  | Rol kimliği    |
| rol_adi   | VARCHAR(30)   | UNIQUE, NOT NULL    | Rol adı        |
| aciklama  | VARCHAR(200)  | –                   | Rol açıklaması |

## 11.2 kullanicilar

Platforma kayıtlı tüm kullanıcılar.

**Tablo 16.** kullanicilar tablosu

| **Sütun**        | **Veri tipi** | **Anahtar / kısıt** | **Açıklama**                    |
|------------------|---------------|---------------------|---------------------------------|
| kullanici_id     | SERIAL        | PK                  | Kullanıcı kimliği               |
| rol_id           | INTEGER       | FK → roller.rol_id  | Kullanıcının rolü               |
| ad_soyad         | VARCHAR(100)  | NOT NULL            | Ad ve soyad                     |
| eposta           | VARCHAR(150)  | UNIQUE, NOT NULL    | Giriş e-postası                 |
| sifre_hash       | VARCHAR(255)  | NOT NULL            | bcrypt ile özetlenmiş şifre     |
| dogum_yili       | SMALLINT      | –                   | Yaş grubu / veli onayı kontrolü |
| veli_onayi       | BOOLEAN       | DEFAULT FALSE       | 18 yaş altı için onay durumu    |
| kvkk_onay_tarihi | TIMESTAMP     | NOT NULL            | Aydınlatma metni onay zamanı    |
| toplam_puan      | INTEGER       | DEFAULT 0           | Kazanılan toplam puan           |
| aktif_mi         | BOOLEAN       | DEFAULT TRUE        | Hesap durumu                    |
| kayit_tarihi     | TIMESTAMP     | DEFAULT now()       | Kayıt zamanı                    |

## 11.3 moduller

Öğrenme modülleri (ör. Prompt Temelleri).

**Tablo 17.** moduller tablosu

| **Sütun**  | **Veri tipi** | **Anahtar / kısıt**            | **Açıklama**     |
|------------|---------------|--------------------------------|------------------|
| modul_id   | SERIAL        | PK                             | Modül kimliği    |
| baslik     | VARCHAR(150)  | NOT NULL                       | Modül başlığı    |
| aciklama   | TEXT          | –                              | Modül özeti      |
| seviye     | VARCHAR(20)   | CHECK (baslangic, orta, ileri) | Zorluk düzeyi    |
| sira_no    | SMALLINT      | NOT NULL                       | Listeleme sırası |
| yayinda_mi | BOOLEAN       | DEFAULT FALSE                  | Yayın durumu     |

## 11.4 dersler

Modüllere bağlı ders içerikleri.

**Tablo 18.** dersler tablosu

| **Sütun** | **Veri tipi** | **Anahtar / kısıt**    | **Açıklama**           |
|-----------|---------------|------------------------|------------------------|
| ders_id   | SERIAL        | PK                     | Ders kimliği           |
| modul_id  | INTEGER       | FK → moduller.modul_id | Bağlı olduğu modül     |
| baslik    | VARCHAR(150)  | NOT NULL               | Ders başlığı           |
| icerik    | TEXT          | NOT NULL               | Ders metni ve örnekler |
| sure_dk   | SMALLINT      | –                      | Tahmini süre (dakika)  |
| sira_no   | SMALLINT      | NOT NULL               | Modül içindeki sıra    |

## 11.5 alistirmalar

Derslere bağlı uygulamalı görevler.

**Tablo 19.** alistirmalar tablosu

| **Sütun**    | **Veri tipi** | **Anahtar / kısıt**  | **Açıklama**                           |
|--------------|---------------|----------------------|----------------------------------------|
| alistirma_id | SERIAL        | PK                   | Alıştırma kimliği                      |
| ders_id      | INTEGER       | FK → dersler.ders_id | Bağlı olduğu ders                      |
| gorev_metni  | TEXT          | NOT NULL             | Öğrenciye verilen görev                |
| kriterler    | JSONB         | NOT NULL             | Değerlendirme ölçütleri ve ağırlıkları |
| zorluk       | SMALLINT      | CHECK (1–5)          | Zorluk derecesi                        |
| azami_puan   | SMALLINT      | DEFAULT 100          | Alınabilecek en yüksek puan            |

## 11.6 denemeler

Öğrencilerin alıştırmalara gönderdiği denemeler.

**Tablo 20.** denemeler tablosu

| **Sütun**     | **Veri tipi** | **Anahtar / kısıt**            | **Açıklama**                 |
|---------------|---------------|--------------------------------|------------------------------|
| deneme_id     | BIGSERIAL     | PK                             | Deneme kimliği               |
| kullanici_id  | INTEGER       | FK → kullanicilar.kullanici_id | Denemeyi yapan kullanıcı     |
| alistirma_id  | INTEGER       | FK → alistirmalar.alistirma_id | Çözülen alıştırma            |
| prompt_metni  | TEXT          | NOT NULL                       | Kullanıcının yazdığı prompt  |
| yz_yaniti     | TEXT          | –                              | YZ servisinin ürettiği yanıt |
| skor          | SMALLINT      | CHECK (0–100)                  | Otomatik değerlendirme puanı |
| geri_bildirim | TEXT          | –                              | Gerekçeli geri bildirim      |
| deneme_tarihi | TIMESTAMP     | DEFAULT now()                  | Gönderim zamanı              |

## 11.7 ilerlemeler

Kullanıcıların ders bazlı ilerleme durumu.

**Tablo 21.** ilerlemeler tablosu

| **Sütun**               | **Veri tipi** | **Anahtar / kısıt**                  | **Açıklama**             |
|-------------------------|---------------|--------------------------------------|--------------------------|
| ilerleme_id             | SERIAL        | PK                                   | İlerleme kaydı kimliği   |
| kullanici_id            | INTEGER       | FK → kullanicilar.kullanici_id       | Kullanıcı                |
| ders_id                 | INTEGER       | FK → dersler.ders_id                 | Ders                     |
| durum                   | VARCHAR(15)   | CHECK (baslamadi, devam, tamamlandi) | İlerleme durumu          |
| tamamlanma_tarihi       | TIMESTAMP     | NULL olabilir                        | Bitirme zamanı           |
| (kullanici_id, ders_id) | –             | UNIQUE                               | Aynı ders için tek kayıt |

## 11.8 kategoriler

Prompt kütüphanesi kategorileri.

**Tablo 22.** kategoriler tablosu

| **Sütun**   | **Veri tipi** | **Anahtar / kısıt** | **Açıklama**     |
|-------------|---------------|---------------------|------------------|
| kategori_id | SERIAL        | PK                  | Kategori kimliği |
| ad          | VARCHAR(60)   | UNIQUE, NOT NULL    | Kategori adı     |

## 11.9 promptlar

Kütüphanede paylaşılan promptlar.

**Tablo 23.** promptlar tablosu

| **Sütun**        | **Veri tipi** | **Anahtar / kısıt**                    | **Açıklama**       |
|------------------|---------------|----------------------------------------|--------------------|
| prompt_id        | SERIAL        | PK                                     | Prompt kimliği     |
| kullanici_id     | INTEGER       | FK → kullanicilar.kullanici_id         | Paylaşan kullanıcı |
| kategori_id      | INTEGER       | FK → kategoriler.kategori_id           | Kategori           |
| baslik           | VARCHAR(150)  | NOT NULL                               | Prompt başlığı     |
| metin            | TEXT          | NOT NULL                               | Prompt metni       |
| durum            | VARCHAR(15)   | CHECK (beklemede, yayinda, reddedildi) | Moderasyon durumu  |
| olusturma_tarihi | TIMESTAMP     | DEFAULT now()                          | Paylaşım zamanı    |

## 11.10 degerlendirmeler

Prompt puanları ve yorumları.

**Tablo 24.** degerlendirmeler tablosu

| **Sütun**                 | **Veri tipi** | **Anahtar / kısıt**            | **Açıklama**            |
|---------------------------|---------------|--------------------------------|-------------------------|
| degerlendirme_id          | SERIAL        | PK                             | Değerlendirme kimliği   |
| prompt_id                 | INTEGER       | FK → promptlar.prompt_id       | Değerlendirilen prompt  |
| kullanici_id              | INTEGER       | FK → kullanicilar.kullanici_id | Değerlendiren kullanıcı |
| puan                      | SMALLINT      | CHECK (1–5)                    | Verilen puan            |
| yorum                     | VARCHAR(500)  | –                              | İsteğe bağlı yorum      |
| (prompt_id, kullanici_id) | –             | UNIQUE                         | Kişi başına tek puan    |

## 11.11 rozetler

Kazanılabilecek rozet tanımları.

**Tablo 25.** rozetler tablosu

| **Sütun**   | **Veri tipi** | **Anahtar / kısıt** | **Açıklama**              |
|-------------|---------------|---------------------|---------------------------|
| rozet_id    | SERIAL        | PK                  | Rozet kimliği             |
| ad          | VARCHAR(60)   | NOT NULL            | Rozet adı                 |
| aciklama    | VARCHAR(200)  | –                   | Kazanma koşulu açıklaması |
| kosul_puani | INTEGER       | NOT NULL            | Gerekli toplam puan       |

## 11.12 kullanici_rozetleri

Kullanıcı–rozet ilişkisini tutan ara tablo.

**Tablo 26.** kullanici_rozetleri tablosu

| **Sütun**      | **Veri tipi** | **Anahtar / kısıt**                | **Açıklama**   |
|----------------|---------------|------------------------------------|----------------|
| kullanici_id   | INTEGER       | PK, FK → kullanicilar.kullanici_id | Kullanıcı      |
| rozet_id       | INTEGER       | PK, FK → rozetler.rozet_id         | Rozet          |
| kazanma_tarihi | TIMESTAMP     | DEFAULT now()                      | Kazanma zamanı |

## 12. VERİTABANI TABLOLARI ARASINDAKİ İLİŞKİLERİN GÖSTERİMİ

Şekil 8'de tablolar arası ilişkiler ER (varlık–ilişki) diyagramı ile gösterilmiştir. Diyagramda yalnızca birincil/yabancı anahtarlar ve temel sütunlar yer alır; tüm sütunlar 11. bölümde verilmiştir. “1” ve “N” işaretleri ilişkinin kardinalitesini (bire-çok) belirtir.



**Şekil 8.** promptlab_TR varlık–ilişki (ER) diyagramı

**Tablo 27.** Tablolar arası ilişkiler

| **Ana (1) tablo** | **Bağlı (N) tablo** | **Yabancı anahtar**              | **Silme kuralı** | **Açıklama**                            |
|-------------------|---------------------|----------------------------------|------------------|-----------------------------------------|
| roller            | kullanicilar        | kullanicilar.rol_id              | RESTRICT         | Bir rolün birçok kullanıcısı olabilir   |
| moduller          | dersler             | dersler.modul_id                 | CASCADE          | Bir modül birçok ders içerir            |
| dersler           | alistirmalar        | alistirmalar.ders_id             | CASCADE          | Bir derste birçok alıştırma olabilir    |
| dersler           | ilerlemeler         | ilerlemeler.ders_id              | CASCADE          | Bir ders için birçok ilerleme kaydı     |
| kullanicilar      | ilerlemeler         | ilerlemeler.kullanici_id         | CASCADE          | Bir kullanıcının birçok ilerleme kaydı  |
| kullanicilar      | denemeler           | denemeler.kullanici_id           | CASCADE          | Bir kullanıcının birçok denemesi        |
| alistirmalar      | denemeler           | denemeler.alistirma_id           | RESTRICT         | Bir alıştırmaya birçok deneme yapılır   |
| kullanicilar      | promptlar           | promptlar.kullanici_id           | SET NULL         | Hesap silinince paylaşım anonimleşir    |
| kategoriler       | promptlar           | promptlar.kategori_id            | RESTRICT         | Bir kategoride birçok prompt            |
| promptlar         | degerlendirmeler    | degerlendirmeler.prompt_id       | CASCADE          | Bir promptun birçok değerlendirmesi     |
| kullanicilar      | degerlendirmeler    | degerlendirmeler.kullanici_id    | CASCADE          | Bir kullanıcının birçok değerlendirmesi |
| kullanicilar      | kullanici_rozetleri | kullanici_rozetleri.kullanici_id | CASCADE          | Kullanıcı–rozet çoka-çok ilişkisi       |
| rozetler          | kullanici_rozetleri | kullanici_rozetleri.rozet_id     | CASCADE          | Kullanıcı–rozet çoka-çok ilişkisi       |

Not: kullanıcı–rozet ve kullanıcı–prompt puanlama gibi çoka-çok (N:M) ilişkiler, ara tablolar (kullanici_rozetleri, degerlendirmeler) ile iki adet bire-çok ilişkiye ayrıştırılmıştır.

## Faz 3 eklemeleri

Gerekçe: rapor şemasında hesap kilidi, çıkışta yenileme iptali, şifre sıfırlama jetonu ve KVKK metin sürümü için yer yoktur. Bu ekler kişisel veri sütunu eklemez; jetonların kendisi saklanmaz, yalnızca SHA-256 özeti tutulur.

### kullanicilar (ek sütunlar)

| **Sütun** | **Veri tipi** | **Anahtar / kısıt** | **Açıklama** |
|-----------|---------------|---------------------|--------------|
| basarisiz_giris_sayisi | INTEGER | NOT NULL, DEFAULT 0 | Ardışık hatalı giriş sayısı |
| kilit_bitis | TIMESTAMP | NULL olabilir | Kilidin biteceği UTC zaman |
| kvkk_metin_surumu | VARCHAR(20) | NOT NULL, DEFAULT 'v1' | Onaylanan aydınlatma metni sürümü |

### yenileme_jetonlari

| **Sütun** | **Veri tipi** | **Anahtar / kısıt** | **Açıklama** |
|-----------|---------------|---------------------|--------------|
| jeton_id | SERIAL | PK | Kayıt kimliği |
| kullanici_id | INTEGER | FK → kullanicilar.kullanici_id, ON DELETE CASCADE, NOT NULL | Jeton sahibi |
| jeton_ozeti | VARCHAR(64) | UNIQUE, NOT NULL | Yenileme belirtecinin SHA-256 özeti |
| olusturma_zamani | TIMESTAMP | NOT NULL, DEFAULT UTC | Üretim zamanı |
| bitis_zamani | TIMESTAMP | NOT NULL | 7 günlük sürenin sonu |
| iptal_edildi_mi | BOOLEAN | NOT NULL, DEFAULT FALSE | Çıkış, döndürme veya sıfırlama ile iptal |

### sifre_sifirlama_jetonlari

| **Sütun** | **Veri tipi** | **Anahtar / kısıt** | **Açıklama** |
|-----------|---------------|---------------------|--------------|
| jeton_id | SERIAL | PK | Kayıt kimliği |
| kullanici_id | INTEGER | FK → kullanicilar.kullanici_id, ON DELETE CASCADE, NOT NULL | Jeton sahibi |
| jeton_ozeti | VARCHAR(64) | UNIQUE, NOT NULL | Sıfırlama jetonunun SHA-256 özeti |
| bitis_zamani | TIMESTAMP | NOT NULL | 30 dakikalık sürenin sonu |
| kullanildi_mi | BOOLEAN | NOT NULL, DEFAULT FALSE | Tek kullanımlık işaret |

Silme: kullanıcı silinince her iki jeton tablosundaki satırlar CASCADE ile silinir.
