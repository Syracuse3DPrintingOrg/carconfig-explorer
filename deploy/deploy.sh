#!/usr/bin/env bash
# Build the page and publish it to a Docker host over SSH.
# Usage: deploy/deploy.sh user@host [remote_dir]
set -euo pipefail
HOST=${1:?usage: deploy/deploy.sh user@host [remote_dir]}
DIR=${2:-/opt/carconfig-explorer}
cd "$(dirname "$0")/.."
python3 build.py
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/site"
cp dist/index.html "$STAGE/site/index.html"
cp dist/index.html "$STAGE/site/carconfig-explorer.html"
printf 'header Content-Security-Policy "%s; frame-ancestors '"'"'none'"'"'"\n' "$(tr -d '\n' < dist/csp.txt)" > "$STAGE/csp.caddy"
cp deploy/Caddyfile deploy/compose.yaml "$STAGE/"
tar -C "$STAGE" -cf - . | ssh -o BatchMode=yes "$HOST" "mkdir -p '$DIR' && tar -C '$DIR' -xf - && cd '$DIR' && docker compose up -d --force-recreate >/dev/null && sleep 2 && curl -fsS -o /dev/null -w 'local %{http_code}\n' http://127.0.0.1:\${PORT:-9298}/"
LOCAL=$(sha256sum dist/index.html | cut -d' ' -f1)
REMOTE=$(ssh -o BatchMode=yes "$HOST" "sha256sum '$DIR/site/index.html' | cut -d' ' -f1")
[ "$LOCAL" = "$REMOTE" ] && echo "deployed $LOCAL" || { echo "hash mismatch" >&2; exit 1; }
