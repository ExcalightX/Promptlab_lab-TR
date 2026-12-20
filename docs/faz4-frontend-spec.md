# Faz 4 – Tasarım Sistemi ve Erişilebilirlik Spesifikasyonu (frontend)

Kapsam: yalnızca `frontend/` ve `docs/`. Kurallar: `.cursor/rules/05-frontend-react.mdc`, `01-guvenlik.mdc`, `02-kvkk-gizlilik.mdc`. Gereksinimler: ER-01…ER-07 (WCAG 2.1 AA), rapordaki arayüz tasarımı.
Faz 3'te hazır olanlar (yeniden yazma, geliştir): `Layout`, `ProtectedRoute`, `src/api/` (istemci, hatalar, token deposu), `AuthContext`, 5 sayfa, 18 test. Bu testler kırılmamalı (gerekirse seçici/sınıf adı güncellenir, davranış testi silinmez).

## Kararlar
- **Tailwind CSS v3.4.x** (PostCSS + autoprefixer, sürümler sabit). `src/styles.css` yerine Tailwind; eski dosya ve sınıflar kaldırılır.
- **Harici kaynak yok:** Google Fonts/CDN/dış görsel kullanılmaz (KVKK: IP sızıntısı). Yazı tipi sistem yığını.
- Belirteçler `tailwind.config` içinde: `primary` (mevcut `#3b2fb5` tabanlı), `neutral`, `success`, `warning`, `danger` ölçekleri; boşluk, yarıçap, gölge, yazı boyutları. Tüm metin/arka plan çiftleri **≥ 4,5:1** (büyük metin ≥ 3:1); odak halkası kontrastı ≥ 3:1.
- Bileşenler `src/components/ui/` altında, her biri tek dosya + test: `Button` (primary/secondary/danger, `loading`, `disabled`), `Input` (label, ipucu, hata; `aria-invalid`, `aria-describedby`), `Checkbox`, `FormField` (label+hata sarmalayıcı), `Alert` (hata `role="alert"`, bilgi/başarı `role="status"`), `Modal` (`role="dialog"`, `aria-modal`, `aria-labelledby`, odak tuzağı, `Esc` ile kapanır, kapanınca odak tetikleyiciye döner, arka plan kaydırması kilitli).
- **Düzen:** `header` (logo, `nav`, oturum durumu/çıkış), `main`, `footer`; sayfa başında "İçeriğe geç" bağlantısı; mobilde erişilebilir menü düğmesi (`aria-expanded`, `aria-controls`, klavyeyle açılır/kapanır). 360–1920 px düzen bozulmaz; yazı %200 büyütülünce taşma olmaz. `prefers-reduced-motion` saygı görür.
- **Sayfa başlığı:** her sayfa `document.title` ve tek bir `h1`; rota değişince odak/duyuru (ekran okuyucu) yönetilir.
- **Hata yönetimi:** tek yerde (ör. `ErrorBoundary` + `src/api/errors.ts`) Türkçe sade mesajlar; sunucu ayrıntısı gösterilmez; ağ hatası ve 5xx için ayrı mesaj.
- Bağımlılıklar (yalnızca bunlar, sürüm sabit): `tailwindcss@3`, `postcss`, `autoprefixer`, `axe-core`, `vitest-axe`. Başka paket ekleme.

## Mevcut ekranları taşı
Kayıt, Giriş, Şifre sıfırlama (istek/onay), Profil ve Ana sayfa yeni bileşenlerle yeniden kurulur; davranış ve metinler aynı kalır (KVKK/açık rıza/veli beyanı kutuları dahil, rıza kutusu önceden işaretli değil).

## Testler (zorunlu)
1. Her `ui/` bileşeni: davranış testleri + `vitest-axe` ile ihlal yok (`toHaveNoViolations`).
2. Modal: odak tuzağı, Esc, odağın geri dönmesi.
3. Her sayfa için render + `axe` taraması (ihlal sıfır).
4. Kontrast testi: belirteç çiftleri için WCAG oranını hesaplayıp eşik altında başarısız olan bir birim test (`src/design/contrast.test.ts`).
5. Mevcut 18 test hâlâ geçer.

## Belgeler
- `docs/tasarim-sistemi.md`: belirteçler, bileşenler, kullanım örnekleri (kısa).
- `docs/erisilebilirlik-kontrol-listesi.md`: ER-01…ER-07 için tablo (gereksinim, nasıl denetlenir, otomatik/elle, sonuç, tarih). Elle kontrol maddeleri: klavye ile tam gezinme, %200 büyütme, 360 px, odak görünürlüğü, ekran okuyucu (NVDA) taraması, Lighthouse Erişilebilirlik skoru (hedef ≥ 90; sonuç kullanıcıdan girilecek, boş bırakılabilir "elle doldurulacak").
- `README` ve `docs/PLAN.md` Faz 4 maddeleri güncel.

## Bitiş şartı
`npm run typecheck`, `npm test`, `npm run build` temiz. Sır/gerçek veri yok. Harici ağ isteği yok (`index.html`'de CDN/font bağlantısı olmadığını kontrol et).
