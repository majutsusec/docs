#!/usr/bin/env bash
# Install actionlint with checksum verification (NMS-652).
set -euo pipefail

ACTIONLINT_VERSION="${ACTIONLINT_VERSION:-1.7.7}"
dest="${ACTIONLINT_DEST:?ACTIONLINT_DEST required}"

mkdir -p "${dest}"
tmpdir="$(mktemp -d)"
trap 'rm -rf "${tmpdir}"' EXIT

arch="$(uname -m)"
case "${arch}" in
  x86_64) arch=amd64 ;;
  aarch64 | arm64) arch=arm64 ;;
  *)
    echo "unsupported arch: ${arch}" >&2
    exit 1
    ;;
esac

base="https://github.com/rhysd/actionlint/releases/download/v${ACTIONLINT_VERSION}"
archive="actionlint_${ACTIONLINT_VERSION}_linux_${arch}.tar.gz"
checksums="actionlint_${ACTIONLINT_VERSION}_checksums.txt"

curl -fsSL "${base}/${checksums}" -o "${tmpdir}/checksums.txt"
curl -fsSL "${base}/${archive}" -o "${tmpdir}/${archive}"

expected="$(grep " ${archive}\$" "${tmpdir}/checksums.txt" | awk '{print $1}')"
actual="$(sha256sum "${tmpdir}/${archive}" | awk '{print $1}')"
if [ "${expected}" != "${actual}" ]; then
  echo "checksum mismatch for ${archive}" >&2
  exit 1
fi

tar -xzf "${tmpdir}/${archive}" -C "${tmpdir}"
install -m 0755 "${tmpdir}/actionlint" "${dest}/actionlint"
echo "actionlint ${ACTIONLINT_VERSION} -> ${dest}/actionlint"