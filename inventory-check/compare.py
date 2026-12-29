"""Post-freeze comparison only. Run with the repository root and pilot output."""
from hashlib import sha256
from math import gcd
from pathlib import Path
from sys import argv

if not __debug__:
    raise SystemExit("Enable assertions")
root, fresh = map(Path, argv[1:])
ref = root / "seven-sizes/reference"


def rows(file, initial=False):
    result = set()
    for line in file.read_text(encoding="ascii").splitlines():
        raw = tuple(map(int, line.split()))
        row = raw[:1] + raw[2:] if initial else raw
        q, sides, counts = row[0], row[1::2], row[2::2]
        assert len(sides) == len(counts) > 0
        assert q > sides[0] and sides[-1] > 0 and min(counts) > 0
        assert tuple(sorted(set(sides), reverse=True)) == sides
        assert gcd(q, *sides) == 1 and row not in result
        vol = sum(n * a**3 for n, a in zip(counts, sides))
        if initial:
            assert vol < q**3 and sum(counts) < 47
        else:
            assert vol == q**3 and sum(counts) == 47
            assert sides[0] + sides[1] <= q < min(4*sides[0], 9*sides[1])
            assert sum(n * a**2 for n, a in zip(counts, sides)) >= 2*q*q
            assert all(sum(counts[:i]) <= (q//a)**3 for i, a in enumerate(sides, 1))
        result.add(row)
    return result


def report(label, data):
    payload = ''.join(' '.join(map(str, r))+'\n' for r in sorted(data)).encode('ascii')
    print(label, len(data), sha256(payload).hexdigest())


initial = rows(ref / "tri.txt", True)
pilot = rows(fresh)
anchored = set().union(*(rows(ref / f"s47-{r}.txt") for r in range(2, 6)))
original = rows(root / "forty-seven/reference/profiles.txt")
six = rows(ref / "s47-6.txt")
assert len(initial) == 138 and len({r[1::2] + (r[0],) for r in initial}) == 18
assert anchored <= pilot and len(pilot) == 4659
assert anchored-original == {(36, 16, 2, 12, 17, 10, 6, 8, 6, 1, 16)}
report("unions", initial)
for r in range(2, 6):
    report(f"relaxed-{r}", {row for row in pilot if len(row) == 1 + 2*r})
report("relaxed-all", pilot)
report("section-based", anchored)
report("from-empty", original)
report("six", six)
print("section-based outside relaxed", len(anchored-pilot))
print("relaxed outside section-based", len(pilot-anchored))
print("section-based outside from-empty", len(anchored-original))
