#!/usr/bin/env bash
# Local development/test certificate only. Production mounts a CA-issued certificate.
set -euo pipefail
cert_dir="${1:-infra/nginx/certs}"
mkdir -p "$cert_dir"
if [[ -e "$cert_dir/privkey.pem" || -e "$cert_dir/fullchain.pem" ]]; then
    echo "Certificate files already exist in $cert_dir; refusing to overwrite." >&2
    exit 1
fi
umask 077
openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 30 \
    -keyout "$cert_dir/privkey.pem" -out "$cert_dir/fullchain.pem" \
    -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,DNS:nginx,IP:127.0.0.1' \
    2>"$cert_dir/generate.log" || { cat "$cert_dir/generate.log" >&2; exit 1; }
rm -f "$cert_dir/generate.log"
chmod 644 "$cert_dir/fullchain.pem"
