#!/usr/bin/env bash
# Shared helpers for the docs gitleaks scripts.
# shellcheck shell=bash

gitleaks_root() {
  cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
}

# Put pinned gitleaks on PATH. A different version already on PATH is not used.
ensure_gitleaks() {
  local root="$1"
  local version="${GITLEAKS_VERSION:-8.30.1}"
  if command -v gitleaks >/dev/null 2>&1; then
    if gitleaks version 2>/dev/null | grep -q "${version}"; then
      return 0
    fi
    echo "gitleaks on PATH is not ${version}; installing the pinned binary" >&2
  fi
  local dest="${GITLEAKS_DEST:-${root}/.tools}"
  GITLEAKS_VERSION="${version}" GITLEAKS_DEST="${dest}" "${root}/scripts/install-gitleaks.sh" >&2
  export PATH="${dest}:${PATH}"
  if ! gitleaks version 2>/dev/null | grep -q "${version}"; then
    echo "gitleaks ${version} is not on PATH after install" >&2
    exit 1
  fi
}