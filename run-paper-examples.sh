#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
. "$repo/scripts/example-runtime.sh"
run_id=$(date +%Y%m%d-%H%M%S)-$$
output="${1:-output/paper-examples-$run_id}"
work="${2:-.build/paper-examples-$run_id}"
if [ "$#" -ge 2 ]; then shift 2; else set --; fi
exec "$RUNTIME_NODE" "$repo/scripts/build-paper-examples.mjs" "$output" "$work" "$@"
