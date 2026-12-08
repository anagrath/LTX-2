#!/bin/bash
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"
for i in $(seq 1 180); do
    if test -f "$d/06/shots/011/completed.json"; then
        ssh -o BatchMode=yes halo 'p=$(pgrep -f "^/home/anagrath/ai/outputs/video-pipeline-expansion-20261203/ltx-halo/venv/bin/python -u /home/anagrath/ai/outputs/fulu-landscape-remakes-20261207/portable.py halo qa-")
        if test -n "$p"; then kill -TERM "$p"; fi'
        echo "Validated math render saved. Next Halo process will use the native attention path with CPU prompt embeddings."
        exit
    fi
    sleep 5
done
exit 1
