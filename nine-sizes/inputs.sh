set -euo pipefail
unset PYTHONOPTIMIZE
export LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$here" && sha256sum --quiet -c SHA256SUMS)
cmp "$here/eight.sha256" "$here/../eight-sizes/SHA256SUMS"
(cd "$here/../eight-sizes" && sha256sum --quiet -c SHA256SUMS)
(cd "$here/../seven-sizes" && sha256sum --quiet -c "$here/../eight-sizes/published.sha256")
