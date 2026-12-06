#!/usr/bin/env bash
# Clone every external repository listed in dependencies.txt on its branch
# (an existing clone is left as it is).
# Usage: scripts/fetch_dependencies.sh [name-filter]
#   e.g. scripts/fetch_dependencies.sh vf3lib   # fetch only matching entries
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FILTER="${1:-}"

while read -r path url ref; do
    [[ -z "${path}" || "${path}" == \#* ]] && continue
    [[ -n "${FILTER}" && "${path}" != *"${FILTER}"* ]] && continue

    dest="${ROOT}/${path}"
    echo ">>> ${path} (${ref})"
    if [[ -d "${dest}/.git" ]]; then
        echo "    already present, skipped"
        continue
    fi
    mkdir -p "$(dirname "${dest}")"
    git clone --branch "${ref}" "${url}" "${dest}"
done < "${ROOT}/dependencies.txt"
