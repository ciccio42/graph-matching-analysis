#!/usr/bin/env bash
# Clone every external repository listed in dependencies.txt at its pinned revision.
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
    if [[ ! -d "${dest}/.git" ]]; then
        mkdir -p "$(dirname "${dest}")"
        git clone "${url}" "${dest}"
    else
        git -C "${dest}" fetch --all --tags
    fi
    git -C "${dest}" -c advice.detachedHead=false checkout "${ref}"
done < "${ROOT}/dependencies.txt"
