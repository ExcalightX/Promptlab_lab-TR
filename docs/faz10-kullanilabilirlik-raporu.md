# Faz 10 – Kullanılabilirlik Testi (Pilot) ve İyileştirme Raporu

Tarih: 24 Aralık 2026 · Faz: **Faz 10 (G10: H12–H13)** · Referans: Proje Raporu Bölüm 7.4 (Tablo 10: `KB-01`…`KB-06`), Bölüm 14 (`G10`).

---

## 1. Teslim Edilen Pilot Materyalleri

| Belge | Amaç | İlgili Gereksinim |
|---|---|---|
| [`docs/pilot/sus-anketi.md`](pilot/sus-anketi.md) | Brooke (1996) 10 maddelik Türkçe SUS anketi, puanlama formülü, anlaşılırlık ve açık uçlu sorular | `KB-01`, `KB-03`, `KB-05` |
| [`docs/pilot/gorev-senaryolari.md`](pilot/gorev-senaryolari.md) | 6 yapılandırılmış görev senaryosu (`G-01`…`G-06`), süre/başarı kriterleri ve gözlemci çizelgesi | `KB-02`, `KB-04`, `KB-05`, `KB-06` |
| [`docs/pilot/katilimci-bilgilendirme-riza-formu.md`](pilot/katilimci-bilgilendirme-riza-formu.md) | KVKK uyumlu anonim bilgilendirme ve gönüllü katılım onay formu (kişisel veri toplanmaz) | KVKK, Etik (Bölüm 17) |
| [`docs/pilot/pilot-uygulama-ve-gozlem-notlari.md`](pilot/pilot-uygulama-ve-gozlem-notlari.md) | Kolaylaştırıcı protokolü, ön pilot bulguları (`B-01`…`B-04`), tıklama derinliği matrisi ve saha pilotu kayıt şablonu | `KB-01`…`KB-06`, `ER-04` |

---

## 2. Uygulanan Kullanılabilirlik Düzeltmeleri

Ön pilot iç yürüyüşünde tespit edilen bulgular kod düzeyinde giderilmiş ve birim + uçtan uca testlerle güvence altına alınmıştır:

1. **`B-01` – Erişilebilir 404 (`Sayfa bulunamadı`) ekranı (`KB-05`, `KB-06`):**
   - `frontend/src/pages/NotFoundPage.tsx` oluşturuldu ve `frontend/src/App.tsx` içine `<Route path="*" element={<NotFoundPage />} />` eklendi.
   - Kullanıcıya sorunun nedeni ve kurtarma bağlantıları (`Ana sayfaya dön`, `Prompt kütüphanesi`, oturuma göre `Modüllere git` / `Giriş yap`) sunuluyor.
   - Birim + `vitest-axe` testi (`NotFoundPage.test.tsx`) ve Playwright + `@axe-core/playwright` testi (`e2e/usability-kb.spec.ts`) ile doğrulandı (**0 WCAG 2.1 AA ihlali**).
2. **`B-02` – Ana sayfa hızlı başlangıç yönlendirmesi (`KB-02`, `KB-06`):**
   - `frontend/src/pages/HomePage.tsx` içindeki geliştirme metni, yeni kullanıcıyı 3 adımlı öğrenme akışına yönlendiren sade Türkçe açıklamayla güncellendi.
   - Misafir için `Prompt kütüphanesini incele`, oturumlu kullanıcı için `Panoma git` hızlı bağlantıları eklendi.
3. **`B-03` – Şifre sıfırlama kurtarma bağlantısı (`KB-05`):**
   - `frontend/src/pages/PasswordResetConfirmPage.tsx` içine `Yeni sıfırlama bağlantısı iste` (`/sifre-sifirlama-istek`) bağlantısı eklenerek geçersiz/süresi dolmuş jeton durumunda tek tıkla toparlanma sağlandı.

---

## 3. Kullanılabilirlik Gereksinimleri (`KB-01`…`KB-06`) Doğrulama Matrisi

| ID | Gereksinim | Ölçüt | Faz 10 Durumu |
|---|---|---|---|
| **KB-01** | Sade ve anlaşılır Türkçe arayüz | Pilot anlaşılırlık puanı ≥ 4/5 | Anket (`B1`) ve ön pilot dil denetimi hazır; saha pilotu puanı toplanacak |
| **KB-02** | Hızlı başlangıç | Kayıttan ilk alıştırmaya ≤ 5 dk | Playwright E2E (`usability-kb.spec.ts`) ile kesintisiz akış doğrulandı; ana sayfa yönlendirmesi iyileştirildi |
| **KB-03** | Genel kullanılabilirlik puanı | SUS ≥ 70 (Brooke, 1996) | Türkçe SUS anketi ve puanlama formülü hazır; anonim saha pilotu verisi toplanacak |
| **KB-04** | Görev tamamlama başarısı | Temel görevlerin ≥ %90’ı yardımsız | 6 görev senaryosu (`G-01`…`G-06`) ve gözlemci kayıt çizelgesi hazır; tamamı E2E ile uçtan uca yeşil |
| **KB-05** | Anlaşılır hata mesajları | Sorunu ve çözüm yolunu belirtir | 404 ekranı ve şifre sıfırlama kurtarma bağlantısı eklendi; tüm form/API hataları Türkçe canlı bölgede duyurulur |
| **KB-06** | Tutarlı gezinme | Ana menüden ≤ 3 tıklama | Tüm temel ekranlar tıklama derinliği matrisi ve Playwright testiyle ≤ 3 tıklama olarak doğrulandı |

---

## 4. Tekrarlama Komutları

```bash
cd frontend
npm run typecheck && npm run typecheck:e2e
npm test
npm run build
npm run test:e2e
```
