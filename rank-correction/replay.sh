#!/usr/bin/env bash
# Ivaj, with OpenAI Codex assistance. Run from a clean checkout.
set -euo pipefail
if (( $# > 1 )) || [[ $# -eq 1 && $1 != --lean ]]; then
    echo "Usage: bash rank-correction/replay.sh [--lean]" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
python3 -B -c 'import sys; sys.exit(0 if __debug__ and sys.version_info >= (3,10) else "Use Python 3.10+ without optimization")'
sha256sum --quiet -c SHA256SUMS
(cd three-sizes && sha256sum --quiet -c SHA256SUMS)
(cd three-sizes/independent && sha256sum --quiet -c precomparison.sha256)
(cd rank-correction && sha256sum --quiet -c SHA256SUMS)
echo "All manifests match."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp -R three-sizes rank-correction perfiles.cpp perfiles.txt verificar.py "$work/"
cd "$work"
g++ -O2 -Wall -std=c++17 perfiles.cpp -o generate
./generate > fresh.txt
cmp perfiles.txt fresh.txt
head -n 1 fresh.txt
python3 -B - <<'PY'
import verificar as v
import json
from pathlib import Path
v.check3d()
d = json.loads(Path("three-sizes/independent/results.json").read_text())
actual = []
for k,q,i,a,j,b,h,c in v.survive("perfiles.txt"):
    if v.compatible(q,(a,b,c),(i,j,h)):
        actual.append([q,[a,b,c] if c else [a,b],[i,j,h] if c else [i,j]])
assert sorted(actual) == sorted(d['P2']+d['P3'])
assert sum(line.startswith('47 ') for line in Path('perfiles.txt').read_text().splitlines()) == 16
print("All 37 nonuniform profiles match.")
PY
cd three-sizes
python3 -B short47.py > fresh-short47.log
cmp short47.log fresh-short47.log
python3 -B audit.py --json fresh-results.json > fresh-python.log
cmp results.json fresh-results.json
cmp python.log fresh-python.log
lean_output=lean.log
if [[ ${1:-} == --lean ]]; then
    lean --version
    lean -j1 --memory=820 Check.lean > fresh-lean.log
    cmp lean.log fresh-lean.log
    lean_output=fresh-lean.log
    echo "Fresh Lean output matches."
else
    echo "Using archived Lean output. Pass --lean for a fresh run."
fi
python3 -B compare.py fresh-results.json "$lean_output" fresh-short47.log | tee fresh-comparison.log
cmp comparison.log fresh-comparison.log
(
    cd independent
    python3 -B verify.py > fresh.txt
    cmp run.txt fresh.txt
    sha256sum --quiet -c precomparison.sha256
    python3 -B crosscheck.py
)
cd ../rank-correction
python3 -B straight.py > fresh-straight.log
cmp straight.log fresh-straight.log
cmp straight.json "$root/rank-correction/straight.json"
python3 -B rank_checks.py > fresh-rank.log
cmp rank.log fresh-rank.log
cmp rank-witnesses.json "$root/rank-correction/rank-witnesses.json"
python3 -B verify_fibres.py > fresh-fibres.log
cmp fibres.log fresh-fibres.log
cat fresh-fibres.log
echo "All three-dimensional checks selected above passed."
