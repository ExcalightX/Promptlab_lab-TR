# Erişilebilirlik kontrol listesi (ER-01…ER-07)

Kaynak: proje raporu Tablo ER-01…ER-07, WCAG 2.1 AA. Tarih: 20 Aralık 2026.

Otomatik sonuçlar bu fazdaki `npm test` çıktısına göredir. Elle maddeler kullanıcı tarafından doldurulur.

| ID | Gereksinim | Nasıl denetlenir | Otomatik / elle | Sonuç | Tarih |
|---|---|---|---|---|---|
| ER-01 | WCAG 2.1 AA uyumu; otomatik taramada kritik hata 0 | Her `ui/` bileşeni ve her sayfa için `vitest-axe` (`toHaveNoViolations`) | Otomatik | Geçti: bileşen ve sayfa taramalarında ihlal 0 | 20 Aralık 2026 |
| ER-02 | Metin–arka plan kontrastı ≥ 4,5:1 | `src/design/contrast.test.ts` belirteç çiftleri; jsdom axe kontrastı hesaplayamaz | Otomatik | Geçti: tanımlı metin çiftleri ≥ 4,5:1, odak ≥ 3:1 | 20 Aralık 2026 |
| ER-03 | Tüm işlevlere klavye ile ulaşılır; odak görünür | Tab sırası, “İçeriğe geç”, mobil menü, Modal odak tuzağı / Esc; görünür `:focus-visible` | Otomatik + elle | Otomatik: Modal odak/Esc testleri geçti. Elle klavye turu: elle doldurulacak | 20 Aralık 2026 |
| ER-04 | Anlamlı etiketler ve ARIA; NVDA ile temel akışlar | Form `label`, `aria-invalid`, `aria-describedby`, `role="alert"` / `status`, sayfa başlığı duyurusu | Otomatik + elle | Otomatik etiket/ARIA testleri geçti. NVDA taraması: elle doldurulacak | 20 Aralık 2026 |
| ER-05 | Bilgi taşıyan görsellerde alternatif metin | Arayüzde bilgi görseli yok; süs görseli eklenmedi. axe `image-alt` | Otomatik | Geçti: görsel yok, ihlal yok | 20 Aralık 2026 |
| ER-06 | Yazı %200 büyütünce içerik kaybı veya taşma olmaz | Tarayıcıda yazı boyutunu %200 yapıp ana akışları gezmek | Elle | elle doldurulacak | 20 Aralık 2026 |
| ER-07 | 360–1920 px genişlikte düzen bozulmaz | 360 px ve masaüstü genişlikte düzen kontrolü | Elle | elle doldurulacak | 20 Aralık 2026 |

## Elle kontrol maddeleri

| Madde | Nasıl bakılır | Sonuç | Tarih |
|---|---|---|---|
| Klavye ile tam gezinme | Fare kullanmadan kayıt, giriş, şifre sıfırlama, profil | elle doldurulacak | |
| %200 büyütme | Tarayıcı yakınlaştırması veya yazı boyutu %200 | elle doldurulacak | |
| 360 px genişlik | Dar görünümde menü, form ve KVKK metinleri | elle doldurulacak | |
| Odak görünürlüğü | Tab ile gezerken odak halkasının her denetimde görünmesi | elle doldurulacak | |
| Ekran okuyucu (NVDA) | Ana sayfa, kayıt, giriş, şifre sıfırlama, profil | elle doldurulacak | |
| Lighthouse Erişilebilirlik | Hedef ≥ 90 | elle doldurulacak | |

## Otomatik komutlar

```bash
cd frontend
npm test
```

Kontrast birim testi ve axe taramaları bu komutun içindedir.
