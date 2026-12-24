#!/usr/bin/env bash
# promptlab_TR günlük PostgreSQL yedekleme betiği (GS-09, KVKK 7 gün saklama).
# Kullanım: BACKUP_DIR=/var/backups/promptlab ./deploy/backup/backup_db.sh
# Parola komut satırında geçilmez; .env.production içindeki değerler kullanılır.

set -euo pipefail
umask 077

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.prod.yml}"
ENV_FILE="${ENV_FILE:-.env.production}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/promptlab}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "HATA: Ortam dosyasi bulunamadi: ${ENV_FILE}" >&2
  exit 1
fi

# Yalnızca POSTGRES_USER ve POSTGRES_DB değerlerini oku (loglama yok)
POSTGRES_USER="$(grep -E '^POSTGRES_USER=' "${ENV_FILE}" | tail -n1 | cut -d'=' -f2-)"
POSTGRES_DB="$(grep -E '^POSTGRES_DB=' "${ENV_FILE}" | tail -n1 | cut -d'=' -f2-)"

if [[ -z "${POSTGRES_USER}" || -z "${POSTGRES_DB}" ]]; then
  echo "HATA: POSTGRES_USER veya POSTGRES_DB tanimli degil." >&2
  exit 1
fi

mkdir -p "${BACKUP_DIR}"
chmod 700 "${BACKUP_DIR}"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
TARGET="${BACKUP_DIR}/promptlab_${STAMP}.dump"

docker compose -f "${COMPOSE_FILE}" --env-file "${ENV_FILE}" exec -T db \
  pg_dump -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" --format=custom --compress=9 \
  > "${TARGET}"

chmod 600 "${TARGET}"
sha256sum "${TARGET}" > "${TARGET}.sha256"
chmod 600 "${TARGET}.sha256"

# GS-09 / KVKK: 7 günden eski yedekleri ve özetlerini temizle
find "${BACKUP_DIR}" -maxdepth 1 -type f \( -name 'promptlab_*.dump' -o -name 'promptlab_*.dump.sha256' \) \
  -mtime +"${RETENTION_DAYS}" -delete

echo "Yedek tamamlandi: ${TARGET} (saklama suresi: ${RETENTION_DAYS} gun)"
