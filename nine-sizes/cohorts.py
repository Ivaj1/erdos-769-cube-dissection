from itertools import product
from pathlib import Path
import sys,json
sys.path.insert(0,'prior')
from controls import verify,fill
from newtests import record
out={}
for k in (2,3):
    q=4*k
    tiles=[(a,b,c,2*k) for a,b,c in product((0,2*k),repeat=3) if a or b]
    tiles.extend((a,b,c,k) for a,b,c in product((0,k),(0,k),range(0,q,k)) if a or b or c)
    if k==3:tiles.append((0,0,0,2))
    cubes=fill(q,tiles)
    n=29 if k==2 else 41
    verify(q,cubes,n)
    record(q,cubes)
    active=[s for x,y,z,s in cubes if s%k]
    if k==3:assert sorted(active)==[1]*19+[2]
    else:assert active==[1]*8
    out[str(q)]=cubes
    print('verified',q,len(cubes),len(active))
Path('cohorts.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
