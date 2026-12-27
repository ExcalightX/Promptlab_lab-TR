#!/usr/bin/env bash
# promptlab_TR yedek geri dönüş ve doğrulama betiği (GS-09).
# Varsayılan olarak ayrı bir doğrulama veritabanına (promptlab_restore_check) yükler.
# Üretim veritabanına yazmak için --confirm-restore bayrağı zorunludur.

set -euo pipefail

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.prod.yml}"
ENV_FILE="${ENV_FILE:-.env.production}"

DUMP_FILE="${1:-}"
TARGET_DB="${2:-promptlab_restore_check}"
CONFIRM="${3:-}"

if [[ -z "${DUMP_FILE}" || ! -f "${DUMP_FILE}" ]]; then
  echo "Kullanim: $0 <yedek.dump> [hedef_veritabani] [--confirm-restore]" >&2
  exit 1
fi

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "HATA: Ortam dosyasi bulunamadi: ${ENV_FILE}" >&2
  exit 1
fi

# Bütünlük doğrulaması (SHA-256)
if [[ -f "${DUMP_FILE}.sha256" ]]; then
  sha256sum -c "${DUMP_FILE}.sha256"
else
  echo "UYARI: ${DUMP_FILE}.sha256 bulunamadi; butunluk dogrulamasi atlandi." >&2
fi

POSTGRES_USER="$(grep -E '^POSTGRES_USER=' "${ENV_FILE}" | tail -n1 | cut -d'=' -f2-)"
POSTGRES_DB="$(grep -E '^POSTGRES_DB=' "${ENV_FILE}" | tail -n1 | cut -d'=' -f2-)"

if [[ "${TARGET_DB}" == "${POSTGRES_DB}" && "${CONFIRM}" != "--confirm-restore" ]]; then
  echo "HATA: Uretim veritabanina (${POSTGRES_DB}) geri donus icin --confirm-restore zorunludur." >&2
  exit 1
fi

if [[ ! "${TARGET_DB}" =~ ^[a-z0-9_]+$ ]]; then
  echo "HATA: Gecersiz hedef veritabani adi: ${TARGET_DB}" >&2
  exit 1
fi

# Doğrulama veritabanını sıfırdan hazırla
if [[ "${TARGET_DB}" != "${POSTGRES_DB}" ]]; then
  docker compose -f "${COMPOSE_FILE}" --env-file "${ENV_FILE}" exec -T db \
    psql -U "${POSTGRES_USER}" -d postgres -v ON_ERROR_STOP=1 \
    -c "DROP DATABASE IF EXISTS ${TARGET_DB};" \
    -c "CREATE DATABASE ${TARGET_DB};"
fi

docker compose -f "${COMPOSE_FILE}" --env-file "${ENV_FILE}" exec -T db \
  pg_restore -U "${POSTGRES_USER}" -d "${TARGET_DB}" --clean --if-exists --no-owner \
  < "${DUMP_FILE}"

# Temel tabloların satır sayılarını doğrula
docker compose -f "${COMPOSE_FILE}" --env-file "${ENV_FILE}" exec -T db \
  psql -U "${POSTGRES_USER}" -d "${TARGET_DB}" -v ON_ERROR_STOP=1 -c "
    SELECT 'roller' AS tablo, COUNT(*) AS kayit FROM roller
    UNION ALL SELECT 'moduller', COUNT(*) FROM moduller
    UNION ALL SELECT 'dersler', COUNT(*) FROM dersler
    UNION ALL SELECT 'alistirmalar', COUNT(*) FROM alistirmalar
    UNION ALL SELECT 'kategoriler', COUNT(*) FROM kategoriler;
  "

echo "Geri donus ve dogrulama basarili: ${TARGET_DB}"
