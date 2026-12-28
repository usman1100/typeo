#!/usr/bin/env bash
# Compares the speed of typeo and the plain driver, on a disposable MongoDB server in Docker.
#
#   scripts/speed.sh                 needs `docker`; takes about a minute
#   MONGO_VERSION=7 scripts/speed.sh
set -euo pipefail
cd "$(dirname "$0")/.."

port=${TYPEO_TEST_PORT:-37029}
name=typeo-speed-$$
docker run -d --rm --name "$name" -p "127.0.0.1:$port:27017" "mongo:${MONGO_VERSION:-8}" >/dev/null
trap 'docker rm -f "$name" >/dev/null' EXIT
for _ in $(seq 60); do
    docker exec "$name" mongosh --quiet --eval 'db.runCommand({ping: 1}).ok' 2>/dev/null | grep -q 1 && break
    sleep 0.5
done
MONGO_URL="mongodb://127.0.0.1:$port" blood run --release speed.main
