#!/usr/bin/env bash
# Pre-push privacy scanner. Runs against the entire working tree.
# Fails with non-zero exit if any blocklist term appears outside allowlisted files.

set -euo pipefail

# Case-insensitive blocklist — personal strings that must never leak
BLOCKLIST=(
  "shreyas"
  "somnathe"
  "C--Users-"
  "qh_alpha"
  "qhCredentials"
  "fcpo_research"
  "quant_research"
  "energy_fly"
  "ATLAS-SWARM"
  "stormfront"
  "kvasi"
  "tax-dashboard"
  "crude-macro"
  "SOP.xlsx"
  "Futures First"
  "Hyderabad"
  "hertshten"
)

# Files allowed to contain the GitHub username "ShreyasSomnathe" (exact casing)
ALLOWLIST_FILES=(
  "README.md"
  "pyproject.toml"
  "LICENSE"
  "scripts/install.sh"
  "scripts/install.ps1"
  "scripts/scan_privacy.sh"
  ".github/workflows/ci.yml"
)

cd "$(dirname "$0")/.."

FAIL=0
for term in "${BLOCKLIST[@]}"; do
  matches=$(grep -rInI \
            --exclude-dir=.git \
            --exclude-dir=__pycache__ \
            --exclude-dir=.pytest_cache \
            --exclude-dir=.ruff_cache \
            --exclude-dir=dist \
            --exclude-dir=build \
            --exclude-dir=.venv \
            --exclude-dir=venv \
            --exclude-dir=superpowers \
            --exclude=scan_privacy.sh \
            --exclude=.gitignore \
            "$term" . 2>/dev/null || true)
  if [ -z "$matches" ]; then
    continue
  fi

  # For shreyas/somnathe, allow ShreyasSomnathe in allowlisted files
  if [ "$term" = "shreyas" ] || [ "$term" = "somnathe" ]; then
    filtered=""
    while IFS= read -r line; do
      [ -z "$line" ] && continue
      file=$(echo "$line" | cut -d: -f1 | sed 's|^\./||')
      is_allowed=0
      for allow in "${ALLOWLIST_FILES[@]}"; do
        if [ "$file" = "$allow" ]; then
          if echo "$line" | grep -q "ShreyasSomnathe"; then
            is_allowed=1
            break
          fi
        fi
      done
      if [ "$is_allowed" -eq 0 ]; then
        filtered="${filtered}${line}"$'\n'
      fi
    done <<< "$matches"
    if [ -n "$filtered" ]; then
      echo "BLOCKED: term '$term' appears in non-allowlisted locations:"
      printf "%s" "$filtered"
      FAIL=1
    fi
  else
    echo "BLOCKED: term '$term' found:"
    echo "$matches"
    FAIL=1
  fi
done

if [ "$FAIL" -ne 0 ]; then
  echo ""
  echo "=============================================="
  echo "PRIVACY SCAN FAILED - fix and re-run before push"
  echo "=============================================="
  exit 1
fi

echo "Privacy scan: clean."
