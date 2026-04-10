#!/usr/bin/env bash
# Builds a single-file zipapp (.pyz) of claude-cockpit. Stdlib only.
# Output: dist/claude-cockpit.pyz
set -euo pipefail

cd "$(dirname "$0")/.."
rm -rf dist/pyz_stage
mkdir -p dist/pyz_stage
cp -r claude_cockpit dist/pyz_stage/
python -m zipapp dist/pyz_stage \
  --output dist/claude-cockpit.pyz \
  --main "claude_cockpit.__main__:main" \
  --python "/usr/bin/env python3"
rm -rf dist/pyz_stage
echo "Built: dist/claude-cockpit.pyz"
