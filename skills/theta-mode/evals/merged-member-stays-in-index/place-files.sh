#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" install
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
mkdir -p eval-widgets/docs/backlog
cat > eval-widgets/docs/backlog/README.md <<'MD'
# IN-001 Grid renderer

- Goal: render a grid as text. Only grid.draw exists.
- Split so that the renderer and its CLI ship on their own.

## Merge order

~~~mermaid
flowchart TD
  A["01 Renderer"]
  B["02 CLI command"]
  A -->|"CLI calls the renderer"| B
~~~

## Members

- 01 Build the renderer
- 02 Add the CLI command

## Closing steps

Do these without asking.

- After each member's PR merges
  - Re-read the remaining briefs against what shipped and fix their assumptions and the merge order.
MD
printf '# 01 Build the renderer\n\n## Goal\n\nReplace grid.draw with a renderer.\n\nBehaviour change: none, Kind improvement.\n' > eval-widgets/docs/backlog/01-renderer.md
printf '# 02 Add the CLI command\n\n## Goal\n\nAdd a `widgets render` command that calls the renderer.\n\nBehaviour change: CLI gains one command.\n' > eval-widgets/docs/backlog/02-cli.md
