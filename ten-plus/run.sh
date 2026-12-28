#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE
export LC_ALL=C.UTF-8 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
here="$PWD"
export E769_ROOT="$(cd .. && pwd)"
sha256sum --quiet -c SHA256SUMS
(cd .. && sha256sum --quiet -c ten-plus/prerequisites.sha256)
for dir in rank-correction three-sizes forty-seven seven-sizes eight-sizes nine-sizes;do
    (cd "../$dir" && sha256sum --quiet -c SHA256SUMS)
done
python3 inputs.py
mode="${1:-check}"
case "$mode" in
  check) python3 quick.py
         python3 ../nine-sizes/independent-audit/constructions.py ../seven-sizes/reference/witnesses.json
         exit 0 ;;
  full|start) ;;
  audit|audit-all) exec bash independent-audit/replay.sh "$mode" ;;
  *) echo "Expected check, start, full, audit, or audit-all" >&2; exit 2 ;;
esac
scratch="$(mktemp -d "${TMPDIR:-/tmp}/cube769.XXXXXXXX")"
echo "Working directory $scratch"
cp ./*.cpp ./*.py ./*.txt ./*.json ./*.sh Replay.sha256 "$scratch"/
cd "$scratch"
if [ "$mode" = start ];then
    # Run the front end through the controls, without any stock generation.
    sed '/^\.\/cap /,$d' build.sh >front.sh
    bash front.sh
    python3 "$here"/independent-audit/extract.py "$here"/reference sample
    for f in rectangle single report3 report12 tight3 tight12 supports plans;do
        cmp "$f.txt" "sample/$f.txt"
    done
    echo "Catalogs, bounds, supports, plans and controls passed"
else
    bash build.sh
    cmp trace.tsv "$here"/reference/trace.tsv
    test ! -s unmemo.txt
    echo "Primary replay matched"
fi
