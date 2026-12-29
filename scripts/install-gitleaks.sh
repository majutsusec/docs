#!/usr/bin/env bash
# Download a pinned gitleaks release and verify it against the official checksums file.
set -euo pipefail

GITLEAKS_VERSION="${GITLEAKS_VERSION:-8.30.1}"
DEST="${GITLEAKS_DEST:-/usr/local/bin}"

os="$(uname -s)"
arch="$(uname -m)"

case "${os}" in
  Linux) platform_os="linux" ;;
  Darwin) platform_os="darwin" ;;
  *)
    echo "unsupported OS: ${os}" >&2
    exit 1
    ;;
esac

case "${arch}" in
  x86_64|amd64) platform_arch="x64" ;;
  aarch64|arm64) platform_arch="arm64" ;;
  *)
    echo "unsupported architecture: ${arch}" >&2
    exit 1
    ;;
esac

asset="gitleaks_${GITLEAKS_VERSION}_${platform_os}_${platform_arch}.tar.gz"
base_url="https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}"

tmp="$(mktemp -d)"
trap 'rm -rf "${tmp}"' EXIT

curl -sSfL "${base_url}/${asset}" -o "${tmp}/${asset}"
curl -sSfL "${base_url}/gitleaks_${GITLEAKS_VERSION}_checksums.txt" -o "${tmp}/checksums.txt"

expected="$(awk -v asset="${asset}" '$2 == asset { print $1; found=1 } END { exit !found }' "${tmp}/checksums.txt")"

if command -v sha256sum >/dev/null 2>&1; then
  actual="$(sha256sum "${tmp}/${asset}" | awk '{ print $1 }')"
else
  actual="$(shasum -a 256 "${tmp}/${asset}" | awk '{ print $1 }')"
fi

if [[ "${actual}" != "${expected}" ]]; then
  echo "checksum mismatch for ${asset}: expected ${expected}, got ${actual}" >&2
  exit 1
fi

mkdir -p "${DEST}"
tar -xzf "${tmp}/${asset}" -C "${tmp}" gitleaks
install -m 0755 "${tmp}/gitleaks" "${DEST}/gitleaks"
"${DEST}/gitleaks" version