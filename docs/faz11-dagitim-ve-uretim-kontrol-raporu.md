# Faz 11 – Dağıtım, Yedekleme ve Üretim Arayüz Kontrol Raporu

Tarih: 24 Aralık 2026 · Faz: **Faz 11 (G11: H13–H14)** · Referans: `GS-01`, `GS-05`, `GS-08`, `GS-09`, `PF-01`, `PF-05`, `ER-01`…`ER-07`.

---

## 1. Üretim Yapılandırması ve Yedekleme Doğrulaması

| Bileşen | Dosya | Doğrulanan Kurallar | Durum |
|---|---|---|---|
| **Üretim Nginx & TLS** | `deploy/nginx/promptlab.conf` | `server_tokens off`, HTTP→HTTPS `301`, `TLSv1.2`/`TLSv1.3`, HSTS, `nosniff`, `DENY`, `Referrer-Policy`, `Permissions-Policy`, sıkı SPA `CSP`, `/api/` ters vekil, `gzip` | Geçti (`test_deploy_config.py`) |
| **Üretim Docker Yığını** | `docker-compose.prod.yml`, `frontend/Dockerfile`, `backend/Dockerfile` | Root olmayan konteynerler, `APP_ENV=production`, PostgreSQL yalnızca dahili ağda (`5432` dışa kapalı), `restart: unless-stopped`, sağlık kontrolleri | Geçti (`test_deploy_config.py`) |
| **Sunucu Sırları Şablonu** | `.env.production.example`, `.gitignore` | Gerçek sır yok; `.env.production` git’te engelli, yalnızca sunucuda `chmod 600` ile üretilir | Geçti (`test_deploy_config.py`) |
| **Günlük Yedek & Geri Dönüş** | `deploy/backup/backup_db.sh`, `restore_db.sh`, `promptlab-backup.cron` | `umask 077`, `pg_dump --format=custom`, SHA-256 bütünlük doğrulaması, **7 gün saklama** (`-mtime +7 -delete`), üretim geri dönüşte `--confirm-restore` koruması | Geçti (`test_deploy_config.py`) |

---

## 2. Üretim Arayüz Kontrolü (`EU`)

Üretim derlemesi `VITE_API_URL=/api/v1 npm run build` ile alınmış ve çıktı paketi (`frontend/dist/`) denetlenmiştir:

| Kontrol Maddesi | Ölçüm / Kanıt | Durum |
|---|---|---|
| **Üretim paket derlemesi** | `dist/index.html` (`535 B`, gzip `0,35 kB`), `index-*.css` (`12,23 kB`, gzip `3,31 kB`), `index-*.js` (`245,47 kB`, gzip `77,38 kB`) | Geçti |
| **Göreli API adresi ve sızıntı kontrolü** | Derleme çıktısında gömülü `localhost:8000` adresi **0**, göreli `"/api/v1"` kullanımı **doğrulandı** | Geçti |
| **Statik ders görselleri** | `dist/ders-gorselleri/promptun-dort-parcasi.png` (`45.102 B`) üretim paketinde mevcut | Geçti |
| **Dil ve meta etiketleri** | `lang="tr"`, `viewport`, Türkçe `description` ve `<title>promptlab_TR</title>` | Geçti |
| **Birim + erişilebilirlik + E2E** | Vitest `88/88`, Playwright + `@axe-core/playwright` `30/30` (404, 360 px / 1920 px, `%200` büyütme dahil), `npm audit --omit=dev` `0` açık | Geçti |

---

## 3. Teslim Edilen Son Hâl Belgeler

- **Kullanım kılavuzu:** [`docs/kullanim-kilavuzu.md`](kullanim-kilavuzu.md)
- **REST API belgesi (`/api/v1`):** [`docs/api-belgesi.md`](api-belgesi.md)
- **KVKK ve yapay zekâ etik belgeleri (son hâli):** [`docs/kvkk-ve-etik.md`](kvkk-ve-etik.md)
- **Üretim dağıtım ve yedekleme kılavuzu:** [`docs/dagitim-ve-yedekleme-kilavuzu.md`](dagitim-ve-yedekleme-kilavuzu.md)
