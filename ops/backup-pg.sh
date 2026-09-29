#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="${OKROOT_ENV_FILE:-$REPO_DIR/.env}"
env_value() { sed -n "s/^$1=//p" "$ENV_FILE" | tail -n 1; }
PROJECT_NAME="${COMPOSE_PROJECT_NAME:-$(env_value COMPOSE_PROJECT_NAME)}"
BACKUP_DIR="${OKROOT_BACKUP_DIR:-/opt/backups/okroot/$PROJECT_NAME/postgres}"
RETAIN_DAILY=7
RETAIN_WEEKLY=28
compose=(docker compose --project-name "$PROJECT_NAME" --env-file "$ENV_FILE" -f "$REPO_DIR/docker-compose.prod.yml")

timestamp="$(date +%Y%m%d-%H%M%S)"
day_of_week="$(date +%u)"
mkdir -p "$BACKUP_DIR/daily" "$BACKUP_DIR/weekly"

daily_file="$BACKUP_DIR/daily/okroot-${timestamp}.sql.gz"
temp_file="${daily_file}.tmp"

"${compose[@]}" exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' \
  | gzip > "$temp_file"

if [[ ! -s "$temp_file" ]]; then
  echo "ERROR: database dump is empty" >&2
  rm -f "$temp_file"
  exit 1
fi

gzip -t "$temp_file"

mv "$temp_file" "$daily_file"

if [[ "$day_of_week" == "7" ]]; then
  cp "$daily_file" "$BACKUP_DIR/weekly/okroot-${timestamp}.sql.gz"
fi

find "$BACKUP_DIR/daily" -name 'okroot-*.sql.gz' -mtime +"$RETAIN_DAILY" -delete
find "$BACKUP_DIR/weekly" -name 'okroot-*.sql.gz' -mtime +"$RETAIN_WEEKLY" -delete

echo "Backup created: $daily_file"
