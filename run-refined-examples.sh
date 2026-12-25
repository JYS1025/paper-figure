#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
. "$repo/scripts/example-runtime.sh"
run_id=$(date +%Y%m%d-%H%M%S)-$$
exec "$RUNTIME_NODE" "$repo/skills/paper-figure/examples/build-rich-examples.mjs" "${1:-output/refined-$run_id}" "${2:-.build/refined-$run_id}"
