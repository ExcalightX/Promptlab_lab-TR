# Sistem Kullanılabilirlik Ölçeği (SUS) Anketi – promptlab_TR Pilot Çalışması

Kaynak: Brooke, J. (1996). *SUS: A "quick and dirty" usability scale*. · Referans: Proje Raporu Tablo 10 (`KB-01`, `KB-03`).

> **Anonimlik Bildirimi:** Bu ankette ad-soyad, öğrenci numarası, e-posta, IP adresi veya kimliğinizi belirleyecek hiçbir bilgi toplanmaz. Yalnızca katılımcı sıra kodu (`K-01`, `K-02`, …) kullanılır.

---

## Katılımcı Bilgisi (Anonim)

- **Katılımcı Kodu:** `K-___`
- **Oturum Tarihi:** `____ / ____ / ______`
- **Kullanılan Cihaz:** `[ ] Masaüstü / Dizüstü` · `[ ] Mobil (360–430 px)` · `[ ] Tablet`
- **Daha önce yapay zekâ aracı (ChatGPT, Gemini vb.) kullandınız mı?** `[ ] Hiç` · `[ ] Ara sıra` · `[ ] Düzenli`

---

## Bölüm A – Sistem Kullanılabilirlik Ölçeği (SUS)

Aşağıdaki her ifadeye **promptlab_TR** deneyiminize göre **1 (Kesinlikle katılmıyorum)** ile **5 (Kesinlikle katılıyorum)** arasında puan veriniz.

| No | İfade | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Bu platformu sık sık kullanmak isteyeceğimi düşünüyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Platformu gereksiz derecede karmaşık buldum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | Platformun kullanımının kolay olduğunu düşündüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | Bu platformu kullanabilmek için teknik bir kişinin desteğine ihtiyaç duyacağımı düşünüyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Platformdaki çeşitli işlevlerin birbiriyle iyi bütünleştirildiğini gördüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | Platformda çok fazla tutarsızlık olduğunu düşündüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | Çoğu insanın bu platformu çok hızlı bir şekilde kullanmayı öğrenebileceğini tahmin ediyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | Platformu kullanmayı oldukça zahmetli/hantal buldum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Platformu kullanırken kendimi çok güvende ve rahat hissettim. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Bu platformu kullanmaya başlamadan önce birçok şey öğrenmem gerekti. | ☐ | ☐ | ☐ | ☐ | ☐ |

### SUS Puanlama Formülü (Brooke, 1996)

Her katılımcının 0–100 ölçeğindeki SUS puanı şu şekilde hesaplanır:

1. **Tek numaralı maddeler (1, 3, 5, 7, 9):** Katkı = $\text{Verilen Puan} - 1$
2. **Çift numaralı maddeler (2, 4, 6, 8, 10):** Katkı = $5 - \text{Verilen Puan}$
3. **Toplam SUS Puanı:**
   $$\text{SUS} = \left(\sum_{i \in \{1,3,5,7,9\}} (x_i - 1) + \sum_{j \in \{2,4,6,8,10\}} (5 - x_j)\right) \times 2{,}5$$

- **Proje Başarı Eşiği (`KB-03`):** Pilot grup ortalama SUS puanı **$\ge 70$** (iyi kullanılabilirlik eşiği).
- **Yorumlama Skalası (Bangor vd.):** `< 50` zayıf · `50–69` geliştirilmeli · `70–84` iyi · `85–100` mükemmel.

---

## Bölüm B – Dil, Anlaşılırlık ve Geri Bildirim (`KB-01`, `KB-05`)

| No | İfade | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| B1 | Platformdaki Türkçe metinler, ders açıklamaları ve düğme etiketleri sade ve anlaşılırdı. *(Hedef `KB-01`: $\ge 4/5$)* | ☐ | ☐ | ☐ | ☐ | ☐ |
| B2 | Karşılaştığım uyarı ve hata mesajları sorunun ne olduğunu ve ne yapmam gerektiğini açıkça gösterdi. *(`KB-05`)* | ☐ | ☐ | ☐ | ☐ | ☐ |
| B3 | Yapay zekâ değerlendirme sonuçları ve ölçüt gerekçeleri promptumu geliştirmeme yardımcı oldu. | ☐ | ☐ | ☐ | ☐ | ☐ |

### Açık Uçlu Sorular

1. Platformda en kolay ve anlaşılır bulduğunuz bölüm hangisiydi?
   > _Yanıt:_
2. Kullanırken zorlandığınız, tereddüt ettiğiniz veya beklediğiniz gibi çalışmayan bir yer oldu mu?
   > _Yanıt:_
3. Bir sonraki sürümde eklenmesini veya değiştirilmesini istediğiniz tek bir şey olsa ne olurdu?
   > _Yanıt:_
