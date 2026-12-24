# Pilot Kullanılabilirlik Görev Senaryoları (`G-01`…`G-06`)

Referans: Proje Raporu Bölüm 7.4, Tablo 10 (`KB-01`…`KB-06`).

## Genel Kurallar
- Oturumlar bireysel ve gönüllü yürütülür; tahmini toplam süre **15–20 dakika**dır.
- Katılımcılar yalnızca pilot için ayrılmış **uydurma test e-postaları** (ör. `pilot.k01@example.test`) kullanır; gerçek kişisel veri girilmez.
- **Başarı ölçütleri:**
  - `KB-02`: `G-01` + `G-02` (kayıttan ilk alıştırmayı gönderene kadar) **$\le 5$ dakika**
  - `KB-04`: `G-01`…`G-06` görevlerinin **$\ge \%90$**’ı yardımsız tamamlanır
  - `KB-05`: Her hata/uyarı mesajı sorunu ve çözüm yolunu açıklar
  - `KB-06`: Temel sayfalara ana menüden **$\le 3$ tıklama** ile ulaşılır

---

## Görev Listesi

### `G-01` – Kayıt Olma ve Giriş Yapma *(`KB-02`, `KB-04`, KVKK)*
- **Senaryo:** "Platforma ilk kez geldiniz. Size verilen test e-posta adresiyle yeni bir öğrenci hesabı oluşturun, KVKK aydınlatma/rıza adımını inceleyip onaylayın ve hesabınıza giriş yapın."
- **Beklenen Akış:** `/` → `Kayıt ol` (`/kayit`) → form + açık rıza → `/giris` → giriş → `/me`
- **Hedef Süre:** ≤ 2 dk · **Tıklama Derinliği:** 1 tıklama (`/kayit`, `/giris`)
- **Tamamlama Kriteri:** Katılımcı profil sayfasına (`/me`) yardımsız ulaşır.

### `G-02` – İlk Ders ve Alıştırma Gönderimi *(`KB-01`, `KB-02`, `KB-04`)*
- **Senaryo:** "Başlangıç düzeyindeki ilk modülü bulun, ilk dersi inceleyin, dersin altındaki alıştırmayı açın ve kendi yazdığınız bir promptu değerlendirmeye gönderin."
- **Beklenen Akış:** `Modüller` (`/moduller`) → seviye filtresi/modül seçimi (`/moduller/:id`) → ders (`/dersler/:id`) → alıştırma (`/alistirmalar/:id`) → prompt yazma ve `Gönder ve değerlendir`
- **Hedef Süre:** ≤ 3 dk (`G-01 + G-02` toplam ≤ 5 dk)
- **Tamamlama Kriteri:** Katılımcı değerlendirme puanını, ölçüt gerekçelerini ve *"YZ tarafından üretildi"* uyarısını görüntüler.

### `G-03` – Değerlendirmeye İtiraz ve İlerleme Kontrolü *(`KB-04`, `KB-06`)*
- **Senaryo:** "Aldığınız değerlendirme sonucuna itiraz kaydı bırakın, ardından **Panom** sayfasından toplam puanınızı, modül ilerleme yüzdenizi ve son deneme geçmişinizi kontrol edin."
- **Beklenen Akış:** `İtiraz et` → ana menüden `Panom` (`/panom`)
- **Hedef Süre:** ≤ 1,5 dk · **Tıklama Derinliği:** 1 tıklama (`/panom`)
- **Tamamlama Kriteri:** İtiraz onay bildirimi görülür ve `/panom` üzerinde deneme özeti açılır.

### `G-04` – Prompt Kütüphanesinde Arama, Kopyalama ve Paylaşma *(`KB-04`, `KB-06`)*
- **Senaryo:** "Prompt kütüphanesinde bir anahtar kelimeyle arama yapın, bulduğunuz bir örneği açıp panoya kopyalayın; ardından kendi kısa promptunuzu moderasyon incelemesine gönderin."
- **Beklenen Akış:** `Kütüphane` (`/kutuphane`) → arama/kategori filtresi → detay (`/kutuphane/promptlar/:id`) → `Promptu kopyala` → `Prompt paylaş` (`/kutuphane/paylas`)
- **Hedef Süre:** ≤ 3 dk · **Tıklama Derinliği:** 1–2 tıklama
- **Tamamlama Kriteri:** Kopyalama bildirimi ve *"Promptunuz inceleme sırasına alındı."* mesajı görülür.

### `G-05` – KVKK Veri İndirme ve Hesap Yönetimi *(`KB-04`, `KB-06`, `FR-20`)*
- **Senaryo:** "Profiliniz üzerinden verilerinizi JSON dosyası olarak indirebileceğiniz ve hesap bilgilerinizi güncelleyebileceğiniz sayfayı bulun ve verilerinizi indirin."
- **Beklenen Akış:** `Profilim` (`/me`) → `Verilerim ve hesabım` (`/me/veriler`) → `JSON dosyasını indir`
- **Hedef Süre:** ≤ 1,5 dk · **Tıklama Derinliği:** 2 tıklama
- **Tamamlama Kriteri:** Katılımcı indirme işlemini yardımsız başlatır.

### `G-06` – Hata Durumundan Toparlanma *(`KB-05`, `KB-06`)*
- **Senaryo:** "Kayıt veya giriş formunu eksik/kısa şifreyle göndermeyi deneyip hata mesajını okuyun; ardından tarayıcı adres çubuğundan var olmayan bir sayfaya (`/olmayan-sayfa`) gidip ana sayfaya dönün."
- **Beklenen Akış:** Form doğrulama uyarısını okuma → `/olmayan-sayfa` (404 ekranı) → `Ana sayfaya dön` bağlantısıyla `/` dönüşü
- **Hedef Süre:** ≤ 1,5 dk
- **Tamamlama Kriteri:** Katılımcı hata nedenini doğru açıklar ve ana sayfaya yardımsız döner.

---

## Gözlemci Görev Kayıt Çizelgesi (Oturum Başına)

| Görev | Sonuç (`Y`=Yardımsız / `D`=Destekli / `B`=Başarısız) | Süre (sn) | Hata / Tereddüt Sayısı | Kısa Gözlem Notu |
|---|---|---|---|---|
| `G-01` | | | | |
| `G-02` | | | | |
| `G-03` | | | | |
| `G-04` | | | | |
| `G-05` | | | | |
| `G-06` | | | | |
