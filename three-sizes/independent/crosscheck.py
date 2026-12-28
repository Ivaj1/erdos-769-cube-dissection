"""Post-computation checks. Only this script in this directory reads the other kit."""
import json
from itertools import product
from pathlib import Path
from collections import Counter
import re
from verify import check, witness_error

base = Path(__file__).resolve().parent
mine = json.loads((base/'results.json').read_text())
other = json.loads((base.parent/'results.json').read_text())

for name, stage in [('D','candidates'), ('W','W'), ('F','T')]:
    check(sorted(other[name]) == sorted(mine['D'][stage]), name)
check(other['spectrum'] == mine['K'], 'distinct counts')
check(mine['E']['T'] == mine['D']['T'] == mine['P3'], 'three sides')
expected = sorted(mine['P1'] + mine['P2'] + mine['P3'])
for group in [other['certificates'], mine['witnesses']]:
    check(sorted(w['profile'] for w in group) == expected, 'profile coverage')
    for w in group:
        p = w['profile']
        check(witness_error(p,w['tiles']) is None, ('coordinate check',p))
        cells = Counter()
        for side, corner in w['tiles']:
            cells.update(product(*(range(x,x+side) for x in corner)))
        check(len(cells)==p[0]**3 and set(cells.values())=={1},('cell check',p))
print('All D, W and final profiles agree. Both sets of 40 witnesses cover each cell once.')

rows = []
for line in (base.parent/'short47.log').read_text().splitlines():
    if re.fullmatch(r'\d+ \(\d+, \d+, \d+\) \(\d+, \d+, \d+\)',line):
        q,a,b,c,i,j,k = map(int,re.findall(r'\d+',line))
        rows.append([q,[a,b,c],[i,j,k]])
check(sorted(rows)==mine['E']['at47'], 'special profiles')
caps = {}
for r in mine['special']:
    if 'capacity' in r['reason']:
        c = r['reason']['capacity']
        caps[str(r['profile'][0])] = [c['F2'],c['vectors'],c['F3'],r['reason']['required']]
check(caps=={q:row[:4] for q,row in other['capacities'].items()},'capacities')
print('All nine E rows at 47, three plane arrays, vector counts, bounds and demands agree.')
