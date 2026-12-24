# promptlab_TR – Kullanım Kılavuzu

Sürüm: `1.0` · Tarih: 24 Aralık 2026

**promptlab_TR**, üretken yapay zekâ araçlarını verimli, güvenli ve sorumlu biçimde kullanmayı öğreten ücretsiz Türkçe eğitim platformudur.

---

## 1. Kullanıcı Rolleri

| Rol | Erişebildiği Özellikler |
|---|---|
| **Misafir** | Ana sayfa ve ders önizlemesi, prompt kütüphanesinde arama/filtreleme/kopyalama, kayıt, giriş, şifre sıfırlama |
| **Öğrenci** | Tüm yayımlanmış modüller/dersler, prompt alıştırmaları ve YZ geri bildirimi, itiraz, öğrenci panosu (puan, ilerleme, rozet, son 50 deneme), kütüphanede paylaşım/puanlama/şikâyet, KVKK veri indirme/düzeltme/silme |
| **Eğitmen** | Öğrenci özellikleri + modül/ders/alıştırma içerik yönetimi, anonim ve toplu eğitmen raporları (en az 5 öğrencili alıştırmalar) |
| **Yönetici** | Tüm yönetim özellikleri + prompt kütüphanesi moderasyonu, kullanıcı rol/aktiflik yönetimi, günlük kullanım ve YZ tüketim istatistikleri |

---

## 2. Başlangıç: Kayıt, Giriş ve Şifre Sıfırlama

1. **Kayıt Ol (`/kayit`):**
   - **Ad soyad**, **e-posta**, **en az 10 karakterli şifre** ve **doğum yılı** bilgilerinizi girin.
   - 18 yaşından küçükseniz otomatik açılan **veli/vasi onayı beyanı** kutusunu işaretleyin.
   - KVKK aydınlatma ve açık rıza metnini okuyup onay kutusunu işaretleyerek kaydı tamamlayın.
2. **Giriş Yap (`/giris`):**
   - E-posta ve şifrenizle giriş yapın.
   - Güvenlik gereği 5 ardışık hatalı denemede hesap **15 dakika** kilitlenir.
3. **Şifremi Unuttum (`/sifre-sifirlama-istek`):**
   - Kayıtlı e-postanızı yazarak tek kullanımlık (30 dakika geçerli) sıfırlama bağlantısı isteyebilirsiniz.

---

## 3. Öğrenme Akışı ve Yapay Zekâ Değerlendirmesi

1. Ana menüden **Modüller (`/moduller`)** sayfasına gidin; isterseniz seviye filtresini (`Başlangıç`, `Orta`, `İleri`) kullanın.
2. Bir modüle, ardından ders başlığına tıklayarak ders metnini ve görsellerini inceleyin.
   - Alıştırmasız derslerde **Dersi tamamla** düğmesiyle ilerlemenizi kaydedebilirsiniz.
   - Alıştırmalı dersler, tüm alıştırmalar için en az bir gerçek değerlendirme alındığında otomatik tamamlanır.
3. **Alıştırma (`/alistirmalar/:id`):**
   - Görevi ve değerlendirme ölçütlerini okuyun; en fazla **2.000 karakter** uzunluğunda promptunuzu yazın.
   - **Gizlilik uyarısı:** Promptlarınıza T.C. kimlik no, telefon, e-posta veya IBAN yazmayın. Sunucu bu kalıpları harici yapay zekâya göndermeden önce otomatik maskeler.
   - **Gönder ve değerlendir** düğmesine basın. Sonuçta `0–100` arası puan, her ölçüt için Türkçe gerekçe ve *"YZ tarafından üretildi ve hata içerebilir"* uyarısı gösterilir.
   - Sonucun hatalı olduğunu düşünüyorsanız **İtiraz et** düğmesiyle inceleme kaydı oluşturabilirsiniz.
   - **Hız ve kota sınırı:** Adil kullanım için kullanıcı başına dakikada en fazla **10 istek** ve alıştırma başına günlük deneme hakkı uygulanır.

---

## 4. Prompt Kütüphanesi ve Topluluk

- **Keşfet (`/kutuphane`):** Anahtar kelime veya kategori seçerek onaylı promptları arayabilir, detay sayfasında **Promptu kopyala** ile tek tıkla kopyalayabilirsiniz.
- **Puanla ve Şikâyet Et:** Oturum açmış kullanıcılar her prompta 1–5 arası tek oy ve isteğe bağlı yorum bırakabilir; kişisel veri veya uygunsuz içerik gördüğünde şikâyet bildirebilir.
- **Paylaş (`/kutuphane/paylas`):** Gönderdiğiniz promptlar otomatik kişisel veri ve anahtar kelime taramasından geçer; yönetici onayından sonra yayımlanır. Durumunu **Paylaşımlarım (`/kutuphane/paylasimlarim`)** sayfasından izleyebilirsiniz.

---

## 5. Panolar ve KVKK Hesap Hakları

- **Öğrenci Panosu (`/panom`):** Toplam puanınızı (her alıştırmanın en yüksek gerçek puanı), modül tamamlama yüzdelerinizi, kazandığınız rozetleri ve son 50 denemenizi gösterir.
- **Eğitmen Panosu (`/panom/egitmen`):** Bireysel öğrenci verisi içermez; yalnızca en az **5 öğrencinin** katıldığı alıştırmalar için anonim ortalama puan ve tamamlanma yüzdesi sunar.
- **Yönetici Panosu (`/panom`):** Toplam hesap sayısı, günlük deneme ve YZ belirteç kullanımı ile rol/hesap yönetimi ve `/kutuphane/moderasyon` erişimini sağlar.
- **Verilerim ve Hesabım (`/me/veriler`):**
  - **Verilerimi indir:** Hesap, ilerleme, deneme ve paylaşım verilerinizi `promptlab-verilerim.json` olarak indirir (parola özeti veya gizli jeton içermez).
  - **Bilgileri düzelt:** Mevcut şifrenizle ad-soyad, e-posta veya doğum yılınızı güncelleyebilirsiniz.
  - **Hesabımı sil:** Mevcut şifre ve açık onay ile oturum anında kapanır; kişisel kayıtlar **30 gün** içinde kalıcı olarak silinir, yayımlanmış kütüphane promptlarınız anonimleştirilir.

---

## 6. Erişilebilirlik ve Sorun Giderme

- **Klavye ile gezinme:** Tüm menü, form ve pencereler `Tab`, `Shift+Tab`, `Enter` ve `Esc` ile fare kullanmadan yönetilebilir; sayfa başında **İçeriğe geç** bağlantısı bulunur.
- **Görünüm:** Arayüz `%200` metin büyütmeyi ve `360 px – 1920 px` arası tüm ekran genişliklerini yatay taşma olmadan destekler.
- **Sık karşılaşılan durumlar:**
  - *"Deneme sınırına ulaştınız"*: Dakikalık 10 istek sınırını bekleyin veya ekranda gösterilen günlük yenilenme zamanını kontrol edin.
  - *"Sayfa bulunamadı"*: Adresi kontrol edin ve ekrandaki **Ana sayfaya dön** bağlantısını kullanın.
