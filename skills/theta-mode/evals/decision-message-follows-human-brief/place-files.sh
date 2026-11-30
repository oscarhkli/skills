#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" install
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
git init -q --bare eval-widgets-origin.git
git -C eval-widgets remote add origin ../eval-widgets-origin.git
git -C eval-widgets push -q origin feat/add-grid
