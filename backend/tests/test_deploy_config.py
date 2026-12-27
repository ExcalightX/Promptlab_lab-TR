"""Faz 11 üretim dağıtımı, Nginx TLS/güvenlik başlıkları ve yedekleme yapılandırma testleri."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_nginx_production_config_enforces_tls_and_security_headers() -> None:
    """GS-01 & GS-05: Nginx HTTP->HTTPS yönlendirmesi, TLS 1.2+ ve güvenlik başlıkları."""
    conf = (REPO_ROOT / "deploy/nginx/promptlab.conf").read_text(encoding="utf-8")
    assert "server_tokens off;" in conf
    assert "return 301 https://$host$request_uri;" in conf
    assert "ssl_protocols TLSv1.2 TLSv1.3;" in conf
    assert "Strict-Transport-Security" in conf
    assert 'X-Content-Type-Options "nosniff"' in conf
    assert 'X-Frame-Options "DENY"' in conf
    assert 'Referrer-Policy "no-referrer"' in conf
    assert "Content-Security-Policy" in conf
    assert "frame-ancestors 'none'" in conf
    assert "proxy_pass http://backend:8000;" in conf


def test_prod_compose_keeps_db_internal_and_sets_production_env() -> None:
    """GS-01/GS-08/PF-05: üretim compose veritabanını dışa açmaz ve production modundadır."""
    compose = (REPO_ROOT / "docker-compose.prod.yml").read_text(encoding="utf-8")
    assert "APP_ENV: production" in compose
    assert "restart: unless-stopped" in compose
    assert ".env.production" in compose
    assert "5432:5432" not in compose
    assert "443:8443" in compose
    assert "healthcheck:" in compose


def test_production_env_template_has_no_real_secrets() -> None:
    """GS-08: .env.production.example şablonunda gerçek sır bulunmaz ve production modundadır."""
    env_tpl = (REPO_ROOT / ".env.production.example").read_text(encoding="utf-8")
    assert "APP_ENV=production" in env_tpl
    assert "SECRET_KEY=\n" in env_tpl
    assert "AI_API_KEY=\n" in env_tpl
    assert "POSTGRES_PASSWORD=\n" in env_tpl
    assert 'CORS_ORIGINS=["*"]' not in env_tpl


def test_backup_and_restore_scripts_enforce_kvkk_retention_and_safety() -> None:
    """GS-09 & KVKK: umask 077, 7 gün saklama, SHA-256 doğrulaması ve geri dönüş onayı."""
    backup = (REPO_ROOT / "deploy/backup/backup_db.sh").read_text(encoding="utf-8")
    restore = (REPO_ROOT / "deploy/backup/restore_db.sh").read_text(encoding="utf-8")
    cron = (REPO_ROOT / "deploy/backup/promptlab-backup.cron").read_text(encoding="utf-8")

    assert "umask 077" in backup
    assert "RETENTION_DAYS" in backup and "7" in backup
    assert "pg_dump" in backup
    assert "sha256sum" in backup
    assert "-delete" in backup

    assert "sha256sum -c" in restore
    assert "--confirm-restore" in restore
    assert "pg_restore" in restore

    assert "0 3 * * *" in cron
    assert "backup_db.sh" in cron
