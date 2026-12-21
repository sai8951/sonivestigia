#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "$1" in vox_picta|sonivestigia) ;; *) exit 2;; esac
for duration in 300 900 1800 3600; do
    "${PYTHON:-python3}" -B benchmarks/stream.py "$1" "$duration"
    node benchmarks/wasm.mjs "$1" "$duration"
done
PYTHONPATH=../vox-picta/src:src "${PYTHON:-python3}" -B benchmarks/capture.py "$1"
node benchmarks/wasm.mjs "$1" capture
PYTHONPATH=../vox-picta/src:src "${PYTHON:-python3}" -B benchmarks/accuracy.py "$1"
node benchmarks/wasm.mjs "$1" accuracy
