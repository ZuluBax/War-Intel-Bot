#!/bin/sh
# Nightly database backup on the Pi. Keeps 14 days in ~/db-backups.
# The dump does not contain CONFIG_ENCRYPTION_KEY: saved Torn keys can only be
# read back with it, so keep a copy of .env somewhere safe and separate.
set -eu
umask 077
cd "$(dirname "$0")/.."
dir="$HOME/db-backups"
mkdir -p "$dir"
out="$dir/war-bot-$(date +%F).dump"
docker compose -f docker-compose.pi.yml exec -T postgres \
    pg_dump -U torn -d torn_war_intel -Fc </dev/null >"$out.part"
mv "$out.part" "$out"
find "$dir" -name 'war-bot-*.dump' -mtime +14 -delete
