#!/usr/bin/env bash
# Scan the repository git history for secrets.
# The verbose flag is omitted: a Finding line can print an unmatched token tail.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=scripts/gitleaks-common.sh
source "${ROOT}/scripts/gitleaks-common.sh"
ensure_gitleaks "${ROOT}"

defaults=""
cleanup() {
  if [[ -n "${defaults}" ]]; then
    rm -f "${defaults}"
  fi
}
trap cleanup EXIT

gitleaks detect \
  --source "${ROOT}" \
  --config "${ROOT}/.gitleaks.toml" \
  --redact \
  --exit-code 1 \
  --no-banner

defaults="$(mktemp)"
cat > "${defaults}" <<'EOF'
title = "gitleaks-defaults"
[extend]
useDefault = true
EOF
gitleaks detect \
  --source "${ROOT}" \
  --config "${defaults}" \
  --redact \
  --exit-code 1 \
  --no-banner