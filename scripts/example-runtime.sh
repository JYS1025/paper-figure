#!/bin/sh
# Sourced by the example launchers. Respect an explicit runtime or discover the installed host.
set -eu
. "$repo/skills/paper-figure/scripts/codex-runtime.sh"
export FIGURE_PYTHON="${FIGURE_PYTHON:-${RUNTIME_PYTHON:-python3}}"
export RUNTIME_NODE="${RUNTIME_NODE:-${FIGURE_NODE:-node}}"
export RUNTIME_PYTHON="$FIGURE_PYTHON"
if [ -z "${PRESENTATIONS_SKILL_DIR:-}" ]; then
    PRESENTATIONS_SKILL_DIR=$("$FIGURE_PYTHON" - <<'PY'
from pathlib import Path
import os,re
cache=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'plugins/cache/openai-primary-runtime/presentations'
dirs=[p for p in cache.glob('*/skills/presentations') if (p/'container_tools/artifact_tool_utils.mjs').is_file()]
if dirs:print(max(dirs,key=lambda p:tuple(map(int,re.findall(r'\d+',p.parents[1].name)))))
PY
)
fi
if [ ! -f "$PRESENTATIONS_SKILL_DIR/container_tools/artifact_tool_utils.mjs" ]; then
    echo 'Set PRESENTATIONS_SKILL_DIR to an installed Presentations skill directory.' >&2
    exit 1
fi
export PRESENTATIONS_SKILL_DIR
