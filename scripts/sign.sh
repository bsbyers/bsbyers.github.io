#!/usr/bin/env bash
# Sign every published essay.md with Brandon's Ed25519 key. Run locally; never commit the private key.
#
# One-time setup (keep the private key off GitHub, e.g. in ~/.keys):
#   openssl genpkey -algorithm ed25519 -out ~/.keys/bsbyers-ed25519.pem
#   openssl pkey -in ~/.keys/bsbyers-ed25519.pem -pubout -out public/.well-known/bsbyers-ed25519.pub.pem
#   Then put the public key (multibase or JWK) into public/.well-known/did.json in place of PUBLIC_KEY_PLACEHOLDER.
#
# Usage: scripts/sign.sh [path-to-private-key]
# Writes essay.md.sig (raw Ed25519 signature, base64) next to each essay.md.
# Verify: openssl pkeyutl -verify -pubin -inkey bsbyers-ed25519.pub.pem -rawin -in essay.md -sigfile <(base64 -d essay.md.sig)
set -euo pipefail
KEY="${1:-$HOME/.keys/bsbyers-ed25519.pem}"
cd "$(dirname "$0")/.."
[ -f "$KEY" ] || { echo "No private key at $KEY (see the setup notes at the top of this file)"; exit 1; }
for f in public/writing/*/v*/essay.md; do
  openssl pkeyutl -sign -inkey "$KEY" -rawin -in "$f" | base64 -w0 > "$f.sig"
  echo "signed $f"
done
