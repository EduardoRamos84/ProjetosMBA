#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
for python in python3.12 python3.13 python3; do
    if command -v "$python" >/dev/null 2>&1; then
        exec "$python" -B iniciar.py
    fi
done
echo "Instale o Python 3.12 com o módulo venv." >&2
exit 1
