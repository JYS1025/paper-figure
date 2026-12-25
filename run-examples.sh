#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
. "$repo/scripts/example-runtime.sh"
run_id=$(date +%Y%m%d-%H%M%S)-$$
exec "$RUNTIME_NODE" "$repo/skills/paper-figure/examples/build-examples.mjs" "${1:-output/examples-$run_id}" "${2:-.build/examples-$run_id}"
