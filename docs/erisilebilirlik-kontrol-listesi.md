# Erişilebilirlik kontrol listesi (ER-01…ER-07)

Kaynak: proje raporu Tablo ER-01…ER-07, WCAG 2.1 AA. Son güncelleme: 23 Aralık 2026 (Faz 9 doğrulaması).

Otomatik sonuçlar `npm test` (`vitest-axe`), `npm run test:e2e` (Playwright + `@axe-core/playwright`) ve Google Lighthouse çıktısına göredir.

| ID | Gereksinim | Nasıl denetlenir | Otomatik / elle | Sonuç | Tarih |
|---|---|---|---|---|---|
| ER-01 | WCAG 2.1 AA uyumu; otomatik taramada kritik hata 0 | `vitest-axe`, Playwright `@axe-core/playwright` (13 sayfa) ve Google Lighthouse | Otomatik | Geçti: `vitest-axe` 0 ihlal; Playwright axe 13/13 sayfada 0 ihlal; Lighthouse Accessibility **100/100** (`/`, `/giris`, `/kayit`) | 23 Aralık 2026 |
| ER-02 | Metin–arka plan kontrastı ≥ 4,5:1 | `src/design/contrast.test.ts` + gerçek tarayıcı Playwright axe kontrast kuralları | Otomatik | Geçti: tüm metin çiftleri ≥ 4,5:1, odak ≥ 3:1, tarayıcı kontrast ihlali 0 | 23 Aralık 2026 |
| ER-03 | Tüm işlevlere klavye ile ulaşılır; odak görünür | Tab sırası, “İçeriğe geç”, mobil menü (`Escape`), Modal odak tuzağı / `Esc`; görünür `:focus-visible` | Otomatik + elle | Geçti: Vitest + Playwright klavye turu, “İçeriğe geç” görünürlüğü ve mobil menü `Escape` doğrulandı | 23 Aralık 2026 |
| ER-04 | Anlamlı etiketler ve ARIA; NVDA ile temel akışlar | Form `label`, `aria-invalid`, `aria-describedby`, `role="alert"` / `status`, `RouteAnnouncer` başlık odağı ve ARIA yer işaretleri | Otomatik + elle | Otomatik ARIA/yer işareti/canlı bölge testleri geçti (Playwright + Vitest). İnsan dinlemeli NVDA turu pilot aşamasında (Faz 10) teyit edilecektir | 23 Aralık 2026 |
| ER-05 | Bilgi taşıyan görsellerde alternatif metin | Ders görseli (`promptun-dort-parcasi.png`) `alt` doğrulaması + axe `image-alt` | Otomatik | Geçti: ders görselinde anlamlı Türkçe `alt` metni mevcut, ihlal 0 | 23 Aralık 2026 |
| ER-06 | Yazı %200 büyütünce içerik kaybı veya taşma olmaz | Playwright ile `font-size: 200%` uygulanarak `/`, `/kayit`, `/giris`, `/kutuphane` yatay taşma kontrolü | Otomatik + elle | Geçti: test edilen tüm sayfalarda `scrollWidth <= clientWidth` (yatay taşma 0) | 23 Aralık 2026 |
| ER-07 | 360–1920 px genişlikte düzen bozulmaz | Playwright ile `360 px` mobil ve `1920 px` masaüstü genişlikte düzen ve yatay taşma kontrolü | Otomatik + elle | Geçti: `360 px` (mobil menü dahil) ve `1920 px` görünümlerde yatay taşma 0 | 23 Aralık 2026 |

## Tarama ve kontrol maddeleri

| Madde | Nasıl bakılır | Sonuç | Tarih |
|---|---|---|---|
| Klavye ile tam gezinme | Fare kullanmadan “İçeriğe geç”, ana menü, kayıt, giriş, şifre sıfırlama, profil | Geçti (`e2e/accessibility-and-responsive.spec.ts` + `Layout.test.tsx`) | 23 Aralık 2026 |
| %200 büyütme | Kök yazı boyutu `%200` ile ana akışlarda yatay taşma ve okunabilirlik | Geçti (yatay taşma 0, başlık ve form alanları görünür) | 23 Aralık 2026 |
| 360 px genişlik | Dar görünümde mobil menü (`Escape` kapatma), form ve KVKK metinleri | Geçti (yatay taşma 0, mobil menü erişilebilir) | 23 Aralık 2026 |
| Odak görünürlüğü | `RouteAnnouncer` h1 odağı, “İçeriğe geç” odak konumu ve `:focus-visible` kontrastı (≥ 3:1) | Geçti | 23 Aralık 2026 |
| Ekran okuyucu (NVDA) | ARIA yer işaretleri (`banner`, `navigation`, `main`, `contentinfo`), `aria-live`, etiket bağları | Otomatik ARIA ağacı geçti; canlı NVDA sesli okuma pilot (Faz 10) sırasında tekrar teyit edilecek | 23 Aralık 2026 |
| Lighthouse Erişilebilirlik | Hedef ≥ 90 (`/` · `/giris` · `/kayit`) | **Geçti: 100 / 100 / 100** | 23 Aralık 2026 |

## Otomatik komutlar

```bash
cd frontend
npm test
npm run test:e2e
```

Kontrast birim testi, `vitest-axe`, Playwright `@axe-core/playwright`, klavye gezinmesi, `%200` metin büyütme ve `360 px / 1920 px` kontrolleri bu komutların içindedir.
