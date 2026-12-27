# KVKK (6698) ve Yapay Zekâ Etik Belgeleri – Son Hâli (`v1`)

Tarih: 24 Aralık 2026 · Referans: 6698 sayılı Kişisel Verilerin Korunması Kanunu, `.cursor/rules/02-kvkk-gizlilik.mdc`, Proje Raporu Bölüm 17.

> **Yayın Öncesi Hukuki Uyarı:** Bu belgeler akademik proje ve pilot uygulama için hazırlanmış son teknik taslaktır. Platform gerçek genel kullanıcılara açılmadan önce veri sorumlusu unvanı, iletişim adresi, VERBİS kayıt yükümlülüğü ve 18 yaş altı veli doğrulama yöntemi bir hukuk danışmanı tarafından onaylanmalıdır.

---

## 1. Kişisel Verilerin İşlenmesine İlişkin Aydınlatma Metni (`v1`)

### 1.1 Veri Sorumlusu
Bu platformun veri sorumlusu bilgisi gerçek yayın öncesinde ilgili kurum tarafından doldurulur (`[VERİ SORUMLUSU KURUM ADI / İLETİŞİM ADRESİ]`).

### 1.2 İşlenen Kişisel Veriler (Veri Minimizasyonu)
Platformda yalnızca eğitim hizmetinin sunulması için zorunlu asgari veriler işlenir:
- **Kimlik ve İletişim:** Ad-soyad, e-posta adresi, doğum yılı (yalnızca yıl; tam doğum tarihi istenmez).
- **Hesap Güvenliği:** `bcrypt` ile tek yönlü özetlenmiş parola (`sifre_hash`), oturum yenileme belirteci özeti, başarısız giriş sayacı ve hesap kilit bitiş zamanı, KVKK onay tarihi ve metin sürümü (`v1`), 18 yaş altı ise veli/vasi onayı beyanı (`boolean`).
- **Eğitim ve Kullanım Verileri:** Ders ilerleme kayıtları, alıştırma prompt denemeleri, değerlendirme puanları/gerekçeleri, itiraz kayıtları, kazanılan rozetler ve prompt kütüphanesi paylaşımları/puanları.
- **Toplanmayan Veriler:** T.C. kimlik numarası, telefon numarası, açık adres, tam doğum tarihi, ödeme/kart bilgisi veya özel nitelikli kişisel veriler **istenmez ve saklanmaz**.

### 1.3 İşleme Amaçları ve Hukuki Sebepler
- Kullanıcı hesabı oluşturma, kimlik doğrulama ve rol bazlı yetkilendirme *(KVKK m. 5/2-c: sözleşmenin ifası)*.
- Bilgi güvenliği, hız sınırlama, kötüye kullanım önleme ve moderasyon *(KVKK m. 5/2-f: meşru menfaat)*.
- Prompt alıştırmalarının harici yapay zekâ modeliyle değerlendirilmesi ve yurt dışına aktarım *(KVKK m. 5/1 ve m. 9: açık rıza)*.

### 1.4 Harici Yapay Zekâ Servisi ve Yurt Dışına Aktarım (`KVKK m. 9`)
- Alıştırma değerlendirmesinde harici LLM API kullanıldığında (`AI_PROVIDER=openai`), kullanıcının prompt metni dış servise gönderilmeden önce sunucu tarafında **otomatik kişisel veri maskelemesinden** geçer (T.C. kimlik, telefon, e-posta, IBAN kalıpları `[T.C. KİMLİK]`, `[TELEFON]`, `[E-POSTA]`, `[IBAN]` ile değiştirilir) ve `store: false` parametresiyle iletilir.
- Eğitmen raporları hiçbir zaman bireysel öğrenci verisi içermez; yalnızca en az **5 öğrencinin** katıldığı alıştırmalar için anonim toplu istatistik üretilir.

### 1.5 Saklama Süreleri ve İmha
- Hesap aktif olduğu sürece veriler korunur.
- Kullanıcı `/me/veriler` sayfasından hesap silme talebi verdiğinde oturum anında kapanır; kişisel kayıtlar **30 gün** içinde kalıcı olarak silinir, topluluk kütüphanesinde yayında olan promptların hesap bağlantısı anonimleştirilir (`kullanici_id = NULL`).
- Veritabanı yedekleri erişimi kısıtlı alanda en fazla **7 gün** saklanır, ardından otomatik olarak silinir.

### 1.6 İlgili Kişi Hakları (`KVKK m. 11` / `FR-20`)
Kullanıcılar platform üzerinden doğrudan veya veri sorumlusuna başvurarak verilerini görüntüleme (`/me`), JSON olarak indirme (`/me/veriler`), düzeltme (`PATCH /api/v1/me`) ve silme/anonimleştirme (`POST /api/v1/me/silme-talebi`) haklarını kullanabilir.

---

## 2. Açık Rıza Metni (`v1`)

Kayıt ekranında başlangıçta **işaretlenmemiş** ayrı bir onay kutusuyla sunulur:

> *"promptlab_TR Aydınlatma Metni’ni (`v1`) okudum. Hesap ve eğitim ilerleme verilerimin platform hizmetlerinin sunulması amacıyla işlenmesine; alıştırma promptlarımın kişisel verilerden arındırılarak (maskelenerek) değerlendirme amacıyla harici yapay zekâ servisine aktarılmasına açık rızamla onay veriyorum."*

---

## 3. 18 Yaş Altı Kullanıcılar İçin Veli/Vasi Onayı Beyanı

Doğum yılına göre 18 yaşından küçük olduğu belirlenen kullanıcılardan **ek kişisel veri toplanmaz**; yalnızca ayrı bir onay kutusuyla aşağıdaki beyan alınır:

> *"18 yaşından küçük olduğumu ve bu platforma kayıt olmak için veli veya vasimin onayını aldığımı beyan ederim."*

---

## 4. Yapay Zekâ Etik İlkeleri

1. **Şeffaflık:** Yapay zekâ ile üretilen her değerlendirme sonucunda *"YZ tarafından üretildi ve hata içerebilir."* uyarısı açıkça gösterilir; puanlar ölçüt bazlı gerekçelerle birlikte sunulur.
2. **İnsan Gözetimi ve İtiraz Hakkı:** Öğrenci her değerlendirme sonucuna tek tıkla **İtiraz et** kaydı bırakabilir; hiçbir yapay zekâ puanı tek başına hukuki veya akademik yaptırım doğurmaz.
3. **Mahremiyet ve Veri Minimizasyonu:** Promptlar maskelenmeden dış servise gönderilmez; loglara prompt metni, parola, ham jeton veya tam e-posta yazılmaz.
4. **Eşit Erişim ve Kapsayıcılık:** Platform ücretsizdir, sade Türkçe kullanır ve WCAG 2.1 AA erişilebilirlik standartlarını hedefler.
5. **Güvenli Topluluk:** Kütüphaneye gönderilen promptlar kişisel veri ve anahtar kelime taramasından geçirilir, yönetici moderasyonu olmadan yayımlanmaz.
