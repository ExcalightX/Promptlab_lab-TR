# Üretim Dağıtım, Yedekleme ve Geri Dönüş Kılavuzu (Faz 11)

Tarih: 24 Aralık 2026 · Referans: `GS-01`, `GS-05`, `GS-08`, `GS-09`, `PF-05`.

---

## 1. Üretim Mimarisi

```text
İstemci (HTTPS 443, TLS 1.2/1.3)
   │
   ▼
[web] Nginx (root olmayan nginxinc/nginx-unprivileged)
   ├── /           → React SPA statik derlemesi (/usr/share/nginx/html)
   └── /api/       → ters vekil → [backend] FastAPI + Uvicorn (8000, dahili ağ)
                                        │
                                        ▼
                                  [db] PostgreSQL 16 (5432, yalnızca dahili ağ)
```

- **İlgili dosyalar:**
  - `docker-compose.prod.yml`
  - `frontend/Dockerfile` ve `frontend/.dockerignore`
  - `backend/Dockerfile` ve `backend/.dockerignore`
  - `deploy/nginx/promptlab.conf`
  - `.env.production.example`
  - `deploy/backup/backup_db.sh`, `deploy/backup/restore_db.sh`, `deploy/backup/promptlab-backup.cron`

---

## 2. Sunucu Kurulumu ve Gizli Anahtarlar (`GS-08`)

1. Sunucuda gizli ortam dosyasını oluşturun (depoya asla commit edilmez):
   ```bash
   cp .env.production.example .env.production
   chmod 600 .env.production
   python3 -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
2. `.env.production` içinde `SECRET_KEY`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `CORS_ORIGINS`, `FRONTEND_BASE_URL` ve `AI_API_KEY` değerlerini doldurun. `APP_ENV=production` değerini değiştirmeyin.
3. **HTTPS Sertifikası (`GS-01`):** Let's Encrypt / Certbot ile sertifikayı alın ve `TLS_CERT_DIR` yoluyla `fullchain.pem` ve `privkey.pem` dosyalarını `web` kapsayıcısına salt-okunur bağlayın.
4. **Başlatma ve Migrasyon:**
   ```bash
   docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
   docker compose -f docker-compose.prod.yml --env-file .env.production exec backend alembic upgrade head
   docker compose -f docker-compose.prod.yml --env-file .env.production exec backend python -m app.db.seed
   ```
5. **Sağlık ve Güvenlik Doğrulaması (`PF-05`, `GS-01`):**
   ```bash
   curl -I https://<ALAN_ADINIZ>/api/v1/health
   # Beklenen: HTTP/2 200, Strict-Transport-Security, X-Content-Type-Options: nosniff,
   # X-Frame-Options: DENY, Referrer-Policy: no-referrer, Content-Security-Policy
   curl -I https://<ALAN_ADINIZ>/docs          # Beklenen: 404 (üretimde kapalı)
   curl -I http://<ALAN_ADINIZ>/               # Beklenen: 301 -> https://
   ```

---

## 3. Günlük Yedekleme (7 Gün Saklama) ve Geri Dönüş Denemesi (`GS-09`)

### 3.1 Otomatik Yedekleme Kurulumu
- `deploy/backup/backup_db.sh` dosyası `umask 077` ve `chmod 600` ile sıkıştırılmış `pg_dump --format=custom` yedeği alır, `.sha256` özet dosyasını üretir ve **7 günden eski** yedekleri otomatik siler.
- Cron kurulumu:
  ```bash
  chmod +x deploy/backup/backup_db.sh deploy/backup/restore_db.sh
  sudo cp deploy/backup/promptlab-backup.cron /etc/cron.d/promptlab-backup
  sudo chmod 644 /etc/cron.d/promptlab-backup
  ```

### 3.2 Yedekten Geri Dönüş Denemesi (Tatbikat)
Üretim veritabanını etkilemeden ayrı doğrulama veritabanına (`promptlab_restore_check`) geri yükleme ve satır sayısı doğrulaması:
```bash
./deploy/backup/backup_db.sh
LATEST="$(ls -1t /var/backups/promptlab/promptlab_*.dump | head -n1)"
./deploy/backup/restore_db.sh "${LATEST}" promptlab_restore_check
```
- `restore_db.sh` önce `sha256sum -c` ile bütünlüğü doğrular, ardından `pg_restore` çalıştırır ve `roller`, `moduller`, `dersler`, `alistirmalar`, `kategoriler` tablolarının satır sayılarını raporlar.
- Doğrudan üretim veritabanına geri dönmek gerektiğinde açık onay bayrağı (`--confirm-restore`) zorunludur.

---

## 4. Ertelenen E-posta Doğrulama Notu

`docs/PLAN.md` notlarında Faz 3’ten Faz 11’e ertelenen e-posta gönderimi için `backend/app/services/mail.py` soyutlaması mevcuttur (`ConsoleMailSender` geliştirmede kullanılır). Gerçek SMTP / e-posta sağlayıcı entegrasyonu, alan adı SPF/DKIM/DMARC kayıtları yapılandırıldıktan sonra sunucu ortam değişkenleriyle etkinleştirilir.
