#!/bin/sh
# Source in the current POSIX shell to use installed tools. No installation or credentials.
paper_figure_runtime="${TASK_RUNTIME:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies}"
if [ -x "$paper_figure_runtime/node/bin/node" ]; then
    export FIGURE_NODE="${FIGURE_NODE:-${RUNTIME_NODE:-$paper_figure_runtime/node/bin/node}}"
fi
if [ -x "$paper_figure_runtime/python/bin/python3" ]; then
    export FIGURE_PYTHON="${FIGURE_PYTHON:-${RUNTIME_PYTHON:-$paper_figure_runtime/python/bin/python3}}"
fi
if [ -d "$paper_figure_runtime/node/node_modules" ]; then
    export ARTIFACT_NODE_MODULES="${ARTIFACT_NODE_MODULES:-${RUNTIME_NODE_MODULES:-$paper_figure_runtime/node/node_modules}}"
fi
if [ -n "${ARTIFACT_NODE_MODULES:-${RUNTIME_NODE_MODULES:-}}" ]; then
    export ARTIFACT_NODE_MODULES="${ARTIFACT_NODE_MODULES:-$RUNTIME_NODE_MODULES}"
    export RUNTIME_NODE_MODULES="$ARTIFACT_NODE_MODULES"
    case ":${NODE_PATH:-}:" in
        *":$ARTIFACT_NODE_MODULES:"*) ;;
        *) export NODE_PATH="${NODE_PATH:+$NODE_PATH:}$ARTIFACT_NODE_MODULES" ;;
    esac
fi
for paper_figure_bin in "${FIGURE_NODE:-${RUNTIME_NODE:-}}" "${FIGURE_PYTHON:-${RUNTIME_PYTHON:-}}"; do
    case "$paper_figure_bin" in
        /*) if [ -x "$paper_figure_bin" ]; then
            paper_figure_dir=$(dirname "$paper_figure_bin")
            case ":$PATH:" in
                *":$paper_figure_dir:"*) ;;
                *) export PATH="$paper_figure_dir:$PATH" ;;
            esac
        fi ;;
    esac
done
if [ -n "${FIGURE_NODE:-}" ]; then export RUNTIME_NODE="$FIGURE_NODE"; fi
if [ -n "${FIGURE_PYTHON:-}" ]; then export RUNTIME_PYTHON="$FIGURE_PYTHON"; fi
if [ -x "$paper_figure_runtime/bin/override/soffice" ]; then
    export FIGURE_SOFFICE="${FIGURE_SOFFICE:-$paper_figure_runtime/bin/override/soffice}"
fi
if [ -x "$paper_figure_runtime/bin/override/pdftoppm" ]; then
    export FIGURE_PDFTOPPM="${FIGURE_PDFTOPPM:-$paper_figure_runtime/bin/override/pdftoppm}"
fi
unset paper_figure_runtime paper_figure_bin paper_figure_dir
