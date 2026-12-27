#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp ./FoxSage13.deb.XXXXXX)
trap 'rm -f "$tmp"' EXIT
cat parts/deb.?? > "$tmp"
echo "a58b31eb2c65e5fcfdb65d788fa4785c61d8aa5aedd33df52b816a62606c8666  $tmp" | sha256sum -c -
chmod 644 "$tmp"
mv -n "$tmp" FoxSage13.deb
sha256sum -c SHA256SUMS
