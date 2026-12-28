#!/usr/bin/env bash
# Starts a disposable MongoDB server in Docker, runs the live tests, the examples and the
# code of the documentation against it, and removes it. The server is a replica set, because transactions need one.
set -euo pipefail
cd "$(dirname "$0")/.."

port=${TYPEO_TEST_PORT:-37117}
name="typeo-live-$$"
# If a test fails, the check of the documentation is possibly still at work.
trap 'wait; docker rm -f "$name" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$name" -p "127.0.0.1:$port:$port" "mongo:${MONGO_VERSION:-7}" \
    --replSet rs0 --bind_ip_all --port "$port" >/dev/null

ready() { docker exec "$name" mongosh --quiet --port "$port" --eval "$1" 2>/dev/null; }
for _ in $(seq 60); do ready 'db.runCommand({ping: 1}).ok' | grep -q 1 && break; sleep 0.5; done
ready "rs.initiate({_id: 'rs0', members: [{_id: 0, host: '127.0.0.1:$port'}]}).ok" | grep -q 1
for _ in $(seq 60); do ready 'db.hello().isWritablePrimary' | grep -q true && break; sleep 0.5; done
ready 'db.hello().isWritablePrimary' | grep -q true || { echo "MongoDB did not start" >&2; exit 1; }

url="mongodb://127.0.0.1:$port/?replicaSet=rs0"
# The documents are checked in temporary folders, so this can run at the same time.
MONGO_URL=$url python3 scripts/docs.py & docs=$!
TYPEO_TEST_URL=$url blood test typeo_mongo --tag live

MONGO_URL=$url blood run stock.main | diff examples/stock/expected.txt -
MONGO_URL=$url blood run orders.main -- demo | diff examples/orders/expected.txt -
wait "$docs"
echo "ok: live tests, the examples and the documentation"
