#!/usr/bin/env bash
set -euo pipefail

target="${1:-}"
digest="${2:-}"
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="${OKROOT_ENV_FILE:-$REPO_DIR/.env}"

case "$target" in
  back) name="BACK_IMAGE_DIGEST" ;;
  front) name="FRONT_IMAGE_DIGEST" ;;
  *) echo "Usage: $0 <back|front> <sha256-digest>" >&2; exit 1 ;;
esac

if [[ ! "$digest" =~ ^sha256:[0-9a-f]{64}$ ]]; then
  echo "ERROR: invalid image digest" >&2
  exit 1
fi

if [[ ! -f "$ENV_FILE" ]]; then
  echo "ERROR: production env file not found: $ENV_FILE" >&2
  exit 1
fi

temp_file="$(mktemp "${ENV_FILE}.tmp.XXXXXX")"
trap 'rm -f "$temp_file"' EXIT

awk -v key="$name" -v value="$digest" '
  BEGIN { updated = 0 }
  index($0, key "=") == 1 { print key "=" value; updated = 1; next }
  { print }
  END { if (!updated) print key "=" value }
' "$ENV_FILE" > "$temp_file"

chmod --reference="$ENV_FILE" "$temp_file"
mv "$temp_file" "$ENV_FILE"
trap - EXIT

echo "$name updated."
