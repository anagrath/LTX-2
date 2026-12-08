#!/bin/bash
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"
while systemctl --user is-active --quiet fulu-landscape-remakes; do
    rest=$(jq '[.ripper,.halo,.mac]|map(select(.state=="rendering"))|length' "$d/hosts.json")
    if [[ "$rest" = 0 ]] && { test -s "$d/07/delivery.json" || test -s "$d/07/review-needed.json" || test -s "$d/07/finish-error.json"; }; then
        systemctl --user stop fulu-landscape-remakes
        break
    fi
    sleep 5
done
for n in 01 06 07; do
    test ! -f "$d/$n/audio-ripper3-wave.json" || mv "$d/$n/audio-ripper3-wave.json" "$d/$n/audio.json"
done
for src in "$d/routing-hold/"[0-9][0-9].json; do
    test -f "$src" || continue
    n="$(basename "$src" .json)"
    mv "$src" "$d/$n/audio.json"
done
