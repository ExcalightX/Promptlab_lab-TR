# Pilot Uygulama Protokolü ve Gözlem Notları

Tarih: 24 Aralık 2026 · Referans: Proje Raporu Bölüm 7.4 (Tablo 10: `KB-01`…`KB-06`), Bölüm 14 (`G10`).

---

## 1. Pilot Uygulama Protokolü (Kolaylaştırıcı Akışı)

1. **Hazırlık (2 dk):** Test tarayıcısı temiz gizli pencerede açılır; her katılımcıya tek kullanımlık anonim kod (`K-01`, `K-02`, …) ve sahte test e-posta adresi (`pilot.k01@example.test`) verilir.
2. **Bilgilendirme ve Rıza (2 dk):** Katılımcı [`katilimci-bilgilendirme-riza-formu.md`](katilimci-bilgilendirme-riza-formu.md) belgesini okur ve anonim gönüllü onayını işaretler.
3. **Görev Yürütme – Sesli Düşünme (10–12 dk):** Katılımcı [`gorev-senaryolari.md`](gorev-senaryolari.md) içindeki `G-01`…`G-06` görevlerini sırayla dener. Kolaylaştırıcı yönlendirme yapmaz; yalnızca katılımcı tamamen takıldığında (destekli tamamlama olarak işaretlenerek) kısa ipucu verir.
4. **SUS ve Kısa Değerlendirme (3 dk):** Katılımcı [`sus-anketi.md`](sus-anketi.md) formunu doldurur.
5. **Anonim Kayıt:** Oturum sonunda yalnızca anonim kod, görev süresi, tamamlama türü ve arayüz gözlemi kaydedilir.

---

## 2. Ön Pilot (İç Yürüyüş) Gözlem Notları ve Tıklama Derinliği Analizi

Saha pilotu öncesinde tüm ekranlar `G-01`…`G-06` görevleri boyunca gerçek tarayıcıda yürütülerek **KB-01…KB-06** açısından incelenmiştir:

### Tıklama Derinliği Matrisi (`KB-06` – Hedef: ≤ 3 tıklama)

| Hedef Ekran | Ana Menüden Yol | Tıklama Sayısı | Durum |
|---|---|---|---|
| Ana sayfa (`/`) | `Ana sayfa` | 1 | Uygun |
| Prompt kütüphanesi (`/kutuphane`) | `Kütüphane` | 1 | Uygun |
| Prompt detayı (`/kutuphane/promptlar/:id`) | `Kütüphane` → prompt | 2 | Uygun |
| Prompt paylaş (`/kutuphane/paylas`) | `Kütüphane` → `Prompt paylaş` | 2 | Uygun |
| Paylaşımlarım (`/kutuphane/paylasimlarim`) | `Kütüphane` → `Paylaşımlarım` | 2 | Uygun |
| Moderasyon (`/kutuphane/moderasyon`) | `Kütüphane` veya `Panom` → `Moderasyon` | 2 | Uygun |
| Modüller (`/moduller`) | `Modüller` | 1 | Uygun |
| Modül detayı (`/moduller/:id`) | `Modüller` → modül | 2 | Uygun |
| Ders detayı (`/dersler/:id`) | `Panom` → ders *(2)* veya `Modüller` → modül → ders *(3)* | 2–3 | Uygun |
| Alıştırma (`/alistirmalar/:id`) | `Panom` → ders → alıştırma *(3)* | 3 | Uygun |
| Panom (`/panom`) | `Panom` | 1 | Uygun |
| Profilim (`/me`) | `Profilim` | 1 | Uygun |
| KVKK verilerim ve hesabım (`/me/veriler`) | `Profilim` → `Verilerim ve hesabım` | 2 | Uygun |

### Tespit Edilen Ön Pilot Bulguları

| Kod | Öncelik | İlgili Ölçüt | Gözlem | Aksiyon / Durum |
|---|---|---|---|---|
| **B-01** | Yüksek | `KB-05`, `KB-06` | Bilinmeyen bir URL’ye (ör. `/olmayan-sayfa`) gidildiğinde `App.tsx` içinde yedek rota olmadığından boş `<main>` ekranı görünüyor; hata açıklaması ve dönüş bağlantısı yoktu. | **Düzeltildi:** Erişilebilir `NotFoundPage` ve `<Route path="*">` eklendi. |
| **B-02** | Orta | `KB-02`, `KB-06` | Ana sayfada `"Proje geliştirme aşamasındadır."` ifadesi yer alıyor; misafir için doğrudan kütüphane, oturumlu kullanıcı için doğrudan `Panoma git` hızlı bağlantısı bulunmuyordu. | **Düzeltildi:** `HomePage.tsx` kısa başlangıç rehberi ve hızlı bağlantılarla güncellendi. |
| **B-03** | Orta | `KB-05` | `/sifre-sifirlama` sayfası eksik veya süresi dolmuş jetonla açıldığında hata mesajı gösteriliyor ancak doğrudan yeni sıfırlama bağlantısı isteme bağlantısı bulunmuyordu. | **Düzeltildi:** `PasswordResetConfirmPage.tsx` içine `Yeni sıfırlama bağlantısı iste` bağlantısı eklendi. |
| **B-04** | Düşük | `ER-04` | Ekran okuyucu (NVDA) sesli okuma akışı otomatik ARIA ağacıyla geçti; canlı NVDA sesli kontrolü saha pilotu oturumlarına ek kontrol olarak dahil edildi. | Saha pilotu kontrol listesine eklendi. |

---

## 3. Saha Pilotu Toplu Kayıt Tablosu (Anonim Şablon)

> **Önemli:** Proje takvimi gereği gerçek öğrenci pilot oturumları (en az 2 hafta, gönüllü anonim katılımcılar) yürütüldükçe aşağıdaki tablo yalnızca anonim kodlarla (`K-01`…) doldurulur; uydurma insan verisi yazılmaz.

| Katılımcı | Cihaz | `G-01+G-02` Süre (dk) | Tamamlanan Görev (`/6`) | `KB-01` Anlaşılırlık (`/5`) | SUS Puanı (`/100`) | Öne Çıkan Gözlem |
|---|---|---|---|---|---|---|
| `K-01` | | | | | | |
| `K-02` | | | | | | |
| `K-03` | | | | | | |
| `K-04` | | | | | | |
| `K-05` | | | | | | |
| **Ortalama / Toplam** | — | *(Hedef ≤ 5 dk)* | *(Hedef ≥ %90)* | *(Hedef ≥ 4,0)* | *(Hedef ≥ 70)* | |

### Canlı NVDA Sesli Kontrol Maddeleri (Pilot Sırasında)
- `[ ]` Ana sayfa ve `RouteAnnouncer` başlık duyurusu
- `[ ]` Kayıt formunda `aria-invalid`, `aria-describedby` ve KVKK/veli onayı kutuları
- `[ ]` Alıştırma sayfasında değerlendirme sonucu canlı bölge (`role="status"`) duyurusu
- `[ ]` 404 (`Sayfa bulunamadı`) ve form hata (`role="alert"`) duyuruları
