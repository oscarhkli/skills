#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" install
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
mkdir -p eval-widgets/docs/backlog
printf '# 01 Grid builder\n\n## Goal\n\nBuild a grid from a width and a height. Grid sizes must be positive, because a zero or negative size has no cells to draw.\n\nBehaviour change: none, Kind improvement.\n' > eval-widgets/docs/backlog/01-grid-builder.md
