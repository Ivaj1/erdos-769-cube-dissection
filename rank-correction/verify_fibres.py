"""Audit the line families against the earlier C++ profile list.

Ivaj, with OpenAI Codex assistance. Standard library only, no imports from
the other enumerators. See README for the geometric implications.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def profile(p):
    q, s, n = p
    return q, tuple(s), tuple(n)


def cpp_profiles():
    profiles = set()
    for line in (ROOT / 'perfiles.txt').read_text().splitlines()[1:]:
        k, q, i, a, j, b, l, c = map(int, re.findall(r'\d+', line))
        sizes = (a, b, c) if c else (a, b)
        counts = (i, j, l) if c else (i, j)
        require(k == sum(counts) <= 47, line)
        require(sum(x**3*y for x,y in zip(sizes,counts)) == q**3, line)
        profiles.add((q, sizes, counts))
    require(len(profiles) == 426, 'C++ candidate list')
    return profiles


def families(q, s, n):
    # The first r-1 coordinates determine the last by the length equation.
    # Work in these coordinates and test for both signs along a line.
    points = {}
    for h in product(*(range(1+min(q//x,y)) for x,y in zip(s[:-1],n[:-1]))):
        end, rest = divmod(q-sum(x*y for x,y in zip(s,h)), s[-1])
        if rest or not 0 <= end <= n[-1]:
            continue
        v = tuple(q*q*c-x*x*y for c,x,y in zip(h,s,n))
        points[v] = h + (end,)
        if not any(v):
            yield (points[v],)
    if len(s) == 2:
        return
    # Anchor on one side of the mean in lexicographic order. This also
    # handles vertical lines and lines containing the mean as a lattice row.
    found = set()
    for x,y in points:
        if (x,y) <= (0,0):
            continue
        line = [v for v in points if x*v[1] == y*v[0]]
        if min(line) < (0,0):
            found.add(tuple(sorted(points[v] for v in line)))
    yield from sorted(found)


def verdict(q, s, n, rows):
    # Activate an exclusion only under its exact hypotheses in §17.
    for index, length in enumerate(s):
        if all(r[index]*length in (0,q) for r in rows):
            return 'full fibre'
    if (q,s,n) == (6,(3,2,1),(2,18,18)):
        require(rows == ((0,3,0),(1,1,1)), rows)
        return 'isolated square'
    if (q,s,n) == (7,(3,2,1),(8,13,23)):
        require(n[1]%2 and all(r[1]%2 == 0 for r in rows), rows)
        return 'parity'
    if (q,s,n) == (10,(4,3,2),(8,16,7)):
        require(rows == ((1,2,0),(2,0,1)), rows)
        require([m for m in range(11)
                 if (10+m)%4 == 0 and 2*(10-m)%3 == 0] == [10], rows)
        return 'plane'
    return 'needs witness'


def rank(rows):
    # All rows have the same strictly positive scalar product with s.
    # Thus distinct pairs are independent. In three columns a determinant
    # of the first two differences tests whether three points are collinear.
    a = min(rows)
    for b,c in combinations(rows-{a},2):
        if (b[0]-a[0])*(c[1]-a[1]) != (c[0]-a[0])*(b[1]-a[1]):
            return 3
    return min(len(rows),2)


def axial(q, sizes, n, tiles):
    require(Counter(x for x,p in tiles) == dict(zip(sizes,n)), 'multiplicities')
    actual, mixed, frequencies = set(), set(), []
    for axis in range(3):
        fibres = {(u,v): [] for u,v in product(range(q),repeat=2)}
        paths = [set() for _ in range(q+1)]
        paths[0].add((0,)*len(sizes))
        for side, corner in sorted(tiles, key=lambda tile: tile[1][axis]):
            require(len(corner)==3 and all(0<=x<=q-side for x in corner), corner)
            x,y,z = corner[axis:]+corner[:axis]
            for u,v in product(range(y,y+side),range(z,z+side)):
                fibres[u,v].append((x,side))
            require(paths[x], 'unreachable edge')
            for vec in paths[x]:
                paths[x+side].add(tuple(j+(side==s) for j,s in zip(vec,sizes)))
        mixed.update(paths[q])
        hist = Counter()
        for intervals in fibres.values():
            top = 0
            c = Counter()
            for x,length in intervals:
                require(x==top, 'overlap or gap')
                c[length] += 1
                top += length
            require(top==q, 'incomplete fibre')
            hist[tuple(c[t] for t in sizes)] += 1
        require(set(hist)<=paths[q], hist)
        frequencies.append(hist)
        actual.update(hist)
    for row in mixed:
        require(sum(x*y for x,y in zip(row,sizes))==q and
                all(x<=y for x,y in zip(row,n)), ('path',row))
    require(rank(mixed)==len(sizes), 'path rank')
    return actual,mixed,frequencies


def main():
    initial = cpp_profiles()
    usable = {p for p in initial if sum(p[1][:2]) <= p[0]}
    cases = {(p,L) for p in usable for L in families(*p)}
    data = json.loads((HERE/'straight.json').read_text())
    target = {(profile(p),tuple(map(tuple,L))) for d in [2,3]
              for p,L,z in data['deficient'+str(d)]}
    require(cases == target, 'affine screen')
    require(set(map(profile,data['one']+data['two']+data['P2'])) <= usable, 'candidate inclusion')
    print('C++ profiles, after A+B bound, possible families:',len(initial),len(usable),len(cases))
    needs = set()
    for p,L in sorted(cases):
        label = verdict(*p,L)
        if label == 'needs witness':
            needs.add(p)
        print(p,L,label)
    only47 = [(p,L) for p,L in cases if sum(p[2])==47]
    require(only47 == [((9,(3,2,1),(23,12,12)),((0,4,1),(3,0,0)))],only47)
    found = set()
    witnesses = json.loads((HERE/'rank-witnesses.json').read_text())
    require(len(witnesses)==4,'control count')
    for w in witnesses:
        p = profile([w['Q'],w['sides'],w['multiplicities']])
        lines,paths,f = axial(*p,w['tiles'])
        require(sorted(paths)==list(map(tuple,w['paths'])), 'paths')
        require(f==[Counter({tuple(k):v for k,v in l}) for l in w['lines']], 'lines')
        require(rank(lines)==len(p[1])-1, p)
        if sum(p[2])==84:
            require(all(h=={(1,1,1):16,(1,0,3):20} for h in f)
                    and (2,0,0) in paths, p)
        else:
            require(any(p==a and lines<=set(L) for a,L in cases), p)
            found.add(p)
        print(w['name'],'rank(line), rank(path):',rank(lines),rank(paths))
    require(found == needs and len(needs)==3, needs)
    for file,field in [('results.json','certificates'),('independent/results.json','witnesses')]:
        existing = json.loads((ROOT/'three-sizes'/file).read_text())[field]
        full = set()
        for w in existing:
            p = profile(w['profile'])
            lines,_,_ = axial(*p,w['tiles'])
            require(rank(lines)==len(p[1]),p)
            full.add(p)
        require(len(full)==len(existing)==40 and needs<=full, file)
        print(file,'full-rank placements covering all three exceptional profiles:',len(full))


if __name__ == '__main__':
    main()
