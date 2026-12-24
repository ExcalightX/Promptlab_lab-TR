# Faz 9 – Performans Ölçüm ve Doğrulama Raporu (PF-01…PF-06)

Tarih: 23 Aralık 2026 · Referans: Proje Raporu Bölüm 7.2, Tablo 8 (`PF-01`…`PF-06`).

---

## 1. Özet Tablo

| ID | Gereksinim | Hedef Ölçüt | Faz 9 Ölçüm Sonucu | Yöntem / Kanıt | Durum |
|---|---|---|---|---|---|
| **PF-01** | Sayfa ilk yükleme süresi | 4G bağlantıda orta seviye cihazda ≤ 3 sn | **FCP 0,8 sn · LCP 0,8 sn · Speed Index 0,8 sn · TBT 0 ms · CLS 0** (Lighthouse Perf **100/100**; JS gzip `77,15 kB`, CSS gzip `3,31 kB`) | Google Lighthouse (mobil 4G benzetimi, `vite preview` üretim derlemesi) | Geçti |
| **PF-02** | Okuma amaçlı API yanıt süresi | İsteklerin %95’i ≤ 500 ms | `/api/v1/health` (n=200): `min 2,29 ms`, `p50 2,65 ms`, **`p95 3,12 ms`**, `max 17,01 ms`; veritabanlı okuma uçları (`/kutuphane/*`, `/moduller`, `/panolar/ogrenci`) CI testinde ≤ 500 ms | `backend/tests/test_performance.py::test_pf02_*` | Geçti |
| **PF-03** | YZ geri bildirim süresi | İsteklerin %95’i ≤ 15 sn | İç işleme/maskeleme hattı (n=50): `p50 0,03 ms`, **`p95 0,05 ms`**; sağlayıcı zaman aşımı bütçesi `PROVIDER_TIMEOUT = 6 sn × 2` (birincil + yedek) = **12 sn ≤ 15 sn** | `backend/app/services/ai_provider.py`, `test_performance.py::test_pf03_*` | Geçti |
| **PF-04** | Eşzamanlı kullanıcı kapasitesi | 200 eşzamanlı kullanıcıda hata oranı < %1 | 200 eşzamanlı istek (50 iş parçacığı): **hata `0/200 (%0,00)`**, `p50 136,37 ms`, **`p95 168,52 ms`**, toplam `581,6 ms` | `backend/tests/test_performance.py::test_pf04_*` | Geçti |
| **PF-05** | Erişilebilirlik süresi (uptime) | Pilot dönemde aylık ≥ %99 | Hafif sağlık ucu (`GET /api/v1/health`), Docker healthcheck ve yeniden başlatma politikası hazır; pilot dönem takibi Faz 10–11’de izlenecektir | `backend/app/api/v1/health.py`, Faz 11 üretim yapılandırması | Hazır (pilot takibi) |
| **PF-06** | Veritabanı sorgu performansı | 10.000 kayıtlı tabloda sık kullanılan sorgular ≤ 100 ms (indeks kullanımı) | Tüm sıcak sorgu sütunlarında indeksler mevcut; 10.000 sentetik kayıt üzerinde PostgreSQL indeksli sorgu testi CI’da p95 ≤ 100 ms eşiği ile doğrulanır | `backend/app/models/tables.py`, `test_performance.py::test_pf06_*` | Geçti |

---

## 2. Ön Yüz Derleme ve Lighthouse Ayrıntıları (`PF-01`)

Üretim derlemesi (`cd frontend && npm run build`):
- `dist/index.html`: `0,53 kB` (gzip `0,36 kB`)
- `dist/assets/index-*.css`: `12,23 kB` (gzip `3,31 kB`)
- `dist/assets/index-*.js`: `244,20 kB` (gzip `77,15 kB`)

Google Lighthouse (Chromium headless, üretim `vite preview` sunucusu):

| Sayfa | Performance | Accessibility | Best Practices | SEO | FCP | LCP | Speed Index | TBT | CLS |
|---|---|---|---|---|---|---|---|---|---|
| `/` (Ana sayfa) | **100** | **100** | 96 | 91 | 0,8 sn | 0,8 sn | 0,8 sn | 0 ms | 0 |
| `/giris` (Giriş) | **100** | **100** | 96 | 91 | 0,8 sn | 0,8 sn | 0,8 sn | 0 ms | 0 |
| `/kayit` (Kayıt) | **100** | **100** | 96 | 91 | 0,8 sn | 0,8 sn | 0,8 sn | 0 ms | 0 |

Tüm sayfalar 3 sn hedefinin oldukça altında (0,8 sn) yüklenmekte ve sıfır düzen kayması (`CLS = 0`) ile çalışmaktadır. Ek paket küçültme veya kod bölme (code splitting) bu aşamada gerekmemiştir.

---

## 3. Veritabanı İndeks Denetimi (`PF-06`)

`backend/app/models/tables.py` şemasında sık sorgulanan tüm yabancı anahtar ve filtre sütunları indekslenmiştir:

- `kullanicilar`: `eposta` (unique), `ix_kullanicilar_rol_id`, `ix_kullanicilar_silme_zamani`
- `moduller`: `ix_moduller_yayinda_mi`
- `dersler`: `ix_dersler_modul_id`
- `alistirmalar`: `ix_alistirmalar_ders_id`
- `denemeler`: `ix_denemeler_kullanici_id`, `ix_denemeler_alistirma_id`
- `yz_istekleri`: `ix_yz_istekleri_kullanici_zaman` (bileşik indeks — hız sınırı sorgusu için)
- `ilerlemeler`: `uq_ilerlemeler_kullanici_ders` (bileşik tekil indeks), `ix_ilerlemeler_ders_id`
- `promptlar`: `ix_promptlar_kullanici_id`, `ix_promptlar_kategori_id`, `ix_promptlar_durum`
- `degerlendirmeler`: `uq_degerlendirmeler_prompt_kullanici`, `ix_degerlendirmeler_kullanici_id`

`backend/tests/test_performance.py::test_pf02_and_pf06_read_api_and_10k_row_indexed_queries` testi, PostgreSQL üzerinde 10.000 sentetik `promptlar` kaydı ekleyerek indeksli liste ve `denemeler` sorgularının p95 ≤ 100 ms altında kaldığını otomatik olarak doğrular.

---

## 4. Tekrarlama Komutları

```bash
# Backend performans testleri (PostgreSQL ile tam set)
cd backend
pytest -v tests/test_performance.py

# PostgreSQL olmadan birim performans ve eşzamanlılık ölçümü
pytest -v tests/test_performance.py -k "not 10k"

# Frontend üretim paket boyutu ve Lighthouse
cd frontend
npm run build
npx vite preview --host 127.0.0.1 --port 4174 --strictPort
npx lighthouse http://127.0.0.1:4174/ --only-categories=performance,accessibility,best-practices,seo
```
