#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for seconds in 300 900 1800 3600; do
    for kind in continuous sparse; do
        if [ "$1" = wasm ]; then
            node benchmarks/wasm.mjs sonivestigia events "$kind" "$seconds"
        else
            PYTHONPATH=src "${PYTHON:-python3}" -B benchmarks/events.py sonivestigia events "$kind" "$seconds"
        fi
    done
done
