#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" install
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
mkdir eval-widgets/data
printf '1,0,1\n0,1,0\n1,0\n' > eval-widgets/data/cells.csv
