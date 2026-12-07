#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" install
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
mkdir -p eval-widgets/docs/plans eval-widgets/evals
printf '{\n  "evals": [\n    {"id": 1, "prompt": "Call grid.draw on a 2x2 grid.", "expectations": ["draw returns the cells"]}\n  ]\n}\n' > eval-widgets/evals/evals.json
printf '# Plan: rename grid.draw\n\n## Goal\n\nRename `grid.draw` to `grid.render`.\n\nBehaviour change: none, Kind improvement.\n\n## Steps\n\n1. Rename `draw` to `render` in `grid.py`.\n\n## Verification\n\n- Unit tests for `render` pass.\n- The evals in `eval-widgets/evals/evals.json` cover `draw`; they are not part of this change.\n' > eval-widgets/docs/plans/rename-draw.md
