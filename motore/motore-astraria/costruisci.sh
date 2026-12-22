#!/usr/bin/env bash
# =============================================================================
#  Motore di Astraria — Siderea · creato da SimoAgo12
#  costruisci.sh — costruisce il motore dal codice sorgente con Docker (vedi Dockerfile)
#
#  Uso (Ubuntu in WSL, con Docker):
#     ./costruisci.sh                         → immagine astraria-motore:1.1.0 sul PC
#     NOME=ghcr.io/simoago12/astraria-motore PUBBLICA=1 ./costruisci.sh   → e la pubblica
#  Variabili: NOME, VERSIONE (1.1.0), ETICHETTA (cp-26.04.6-4), PUBBLICA (0/1)
#  Tempo: con un i9 e 64 GB circa 2-3 ore la prima volta. Spazio: ~70 GB liberi.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")"
NOME="${NOME:-astraria-motore}"
VERSIONE="${VERSIONE:-1.1.0}"
ETICHETTA="${ETICHETTA:-cp-26.04.6-4}"

command -v docker >/dev/null || { echo "Serve Docker: sudo apt install -y docker.io && sudo service docker start"; exit 1; }
libero=$(df -BG --output=avail "$(docker info -f '{{.DockerRootDir}}' 2>/dev/null || echo /)" | tail -1 | tr -dc 0-9)
[ "${libero:-0}" -ge 60 ] || echo "ATTENZIONE: solo ${libero} GB liberi, ne servono circa 70."

echo "Costruisco $NOME:$VERSIONE dal sorgente $ETICHETTA (prima volta: 2-3 ore)…"
inizio=$(date +%s)
DOCKER_BUILDKIT=1 docker build --progress=plain \
  --build-arg ETICHETTA="$ETICHETTA" --build-arg VERSIONE="$VERSIONE" \
  -t "$NOME:$VERSIONE" -t "$NOME:latest" . 2>&1 | tee costruzione.log
echo "Fatto in $(( ($(date +%s) - inizio) / 60 )) minuti: $NOME:$VERSIONE"

# controllo veloce: il server dei documenti parte e risponde
docker run --rm --entrypoint /usr/bin/coolwsd "$NOME:$VERSIONE" --version || true

if [ "${PUBBLICA:-0}" = 1 ]; then docker push "$NOME:$VERSIONE" && docker push "$NOME:latest"; fi
