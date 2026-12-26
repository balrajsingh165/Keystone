#!/bin/sh
# Install the Keystone CLI on Linux or macOS. Nothing else is needed: no Python, no Node.
#
#   curl -fsSL https://github.com/balrajsingh165/Keystone/releases/latest/download/install.sh | sh
#
# KEYSTONE_VERSION      release tag to install, such as v0.4.1 (default: the latest release)
# KEYSTONE_INSTALL_DIR  where to put the keystone command (default: ~/.local/bin)
# KEYSTONE_DOWNLOAD_URL folder holding the release files, for a mirror (default: GitHub Releases)
# KEYSTONE_LOCAL_DIR    unzipped offline kit to install from, with no network at all
set -eu

repo="balrajsingh165/Keystone"
version="${KEYSTONE_VERSION:-latest}"
dir="${KEYSTONE_INSTALL_DIR:-$HOME/.local/bin}"

case "$(uname -s)" in
  Linux) os=linux ;;
  Darwin) os=macos ;;
  *) echo "keystone: unsupported system $(uname -s). On Windows run install.ps1." >&2; exit 1 ;;
esac
case "$(uname -m)" in
  x86_64 | amd64) arch=x64 ;;
  arm64 | aarch64) arch=arm64 ;;
  *) echo "keystone: unsupported processor $(uname -m)." >&2; exit 1 ;;
esac

asset="keystone-$os-$arch"
if [ -n "${KEYSTONE_DOWNLOAD_URL:-}" ]; then
  base="$KEYSTONE_DOWNLOAD_URL"
elif [ "$version" = latest ]; then
  base="https://github.com/$repo/releases/latest/download"
else
  base="https://github.com/$repo/releases/download/$version"
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
fetch() {
  if [ -n "${KEYSTONE_LOCAL_DIR:-}" ]; then
    cp "$KEYSTONE_LOCAL_DIR/$1" "$2"
  else
    curl -fsSL "$base/$1" -o "$2"
  fi
}
fetch "$asset" "$tmp/keystone"
fetch SHA256SUMS "$tmp/SHA256SUMS"

expected="$(awk -v name="$asset" '$2 == name || $2 == "*" name { print $1 }' "$tmp/SHA256SUMS")"
if command -v sha256sum >/dev/null 2>&1; then
  actual="$(sha256sum "$tmp/keystone" | awk '{ print $1 }')"
else
  actual="$(shasum -a 256 "$tmp/keystone" | awk '{ print $1 }')"
fi
if [ -z "$expected" ] || [ "$expected" != "$actual" ]; then
  echo "keystone: checksum mismatch for $asset; nothing was installed." >&2
  exit 1
fi

mkdir -p "$dir"
chmod 0755 "$tmp/keystone"
mv "$tmp/keystone" "$dir/keystone"
echo "Installed $("$dir/keystone" --version) to $dir/keystone"
case ":$PATH:" in
  *":$dir:"*) ;;
  *) echo "Add $dir to your PATH to run keystone from anywhere." ;;
esac
