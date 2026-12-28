"""Pin the exact published prerequisites. This also works in a clean scratch build."""
from pathlib import Path
import os
if not __debug__:raise RuntimeError("assertions required")
root=Path(os.environ.get("E769_ROOT",Path(__file__).resolve().parents[1]))
P=root/"nine-sizes"
def check(name,expected):
    assert Path(name).read_bytes()==expected,name
for name in ["remaining-high.txt","exact.txt","best8.txt","ord.txt","thresholds.txt","positives.json"]:
    check(name,(P/"reference"/name).read_bytes())
check("integrated.py",(P/"integrated.py").read_bytes())
check("moment.cpp",(P/"moment.cpp").read_bytes().replace(b"constexpr int R=12;",b"constexpr int R=40;"))
seven=root/"seven-sizes"/"reference"
check("tri.txt",(seven/"tri.txt").read_bytes())
check("fullnet.txt",b"".join(line.rstrip()+b"\n"for line in (seven/"fullnet.txt").read_bytes().splitlines()))
for i in range(3,19):
    n=f"rule{i}.txt"
    check(n,(root/"eight-sizes"/"reference"/n).read_bytes())
check("rule2.txt",b"3 1 1 1\n15 4 5 5 5\n")
print("published predecessor inputs checked")
