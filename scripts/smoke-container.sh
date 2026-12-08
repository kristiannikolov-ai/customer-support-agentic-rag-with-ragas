#!/usr/bin/env bash
set -euo pipefail

image=${1:-customer-support-rag:local}
container=$(docker run --detach --network none \
  --env FAISS_INDEX_PATH=/missing-index \
  --env HF_HUB_OFFLINE=1 \
  "$image")
trap 'docker rm --force "$container" >/dev/null' EXIT

for ((attempt = 0; attempt < 60; attempt++)); do
  health=$(docker inspect --format '{{.State.Status}} {{.State.Health.Status}}' "$container")
  case "$health" in
    'running healthy') break ;;
    'running starting') sleep 2 ;;
    *) docker logs "$container"; exit 1 ;;
  esac
done
if [[ "$health" != 'running healthy' ]]; then
  docker logs "$container"
  exit 1
fi

docker exec -i "$container" python - <<'PY'
import json
import os
from urllib.error import HTTPError
from urllib.request import urlopen

assert os.geteuid() != 0, "API image must run as non-root"
with urlopen("http://127.0.0.1:8000/live", timeout=5) as response:
    assert response.status == 200 and json.load(response) == {"status": "ok"}

try:
    urlopen("http://127.0.0.1:8000/ready", timeout=5)
except HTTPError as response:
    with response:
        assert response.code == 503
        assert json.load(response)["status"] == "unavailable"
else:
    raise AssertionError("Container must report unready without an index")
PY
