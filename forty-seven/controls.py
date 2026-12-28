#!/usr/bin/env python3
"""Geometric controls. Always reject overlaps before accumulating volume."""
from itertools import product,combinations
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
def verify(q,p,k):
    if len(p)!=k or any(not 0<s<=q or min(x,y,z)<0 or max(x,y,z)+s>q for x,y,z,s in p):
        raise ValueError('count or bounds')
    for a,b in combinations(p,2):
        if all(a[i]<b[i]+b[3] and b[i]<a[i]+a[3] for i in range(3)):
            raise ValueError('overlap')
    if sum(c[3]**3 for c in p)!=q**3:raise ValueError('gap')
def fill(q,p):
    return p+[(*t,1) for t in product(range(q),repeat=3)
             if not any(all(0<=t[j]-a[j]<a[3] for j in range(3)) for a in p)]
def bisect(q,p):
    # Split the first smallest cube. Rescale if its side is odd.
    p=list(p)
    j=min(range(len(p)),key=lambda i:p[i][3])
    if p[j][3]%2:
        q*=2
        p=[tuple(2*x for x in c) for c in p]
    x,y,z,s=p.pop(j)
    w=s//2
    return q,p+[(x+a,y+b,z+c,w) for a,b,c in product((0,w),repeat=3)]
def bases():
    ex={1:(1,[(0,0,0,1)])}
    for q in (3,4):
        ex[q**3-(q-1)**3+1]=(q,fill(q,[(0,0,0,q-1)]))
    mid=[(*p,3) for p in product((0,3),repeat=3)]
    upper=[p for p in mid if p[2]]
    ex[39]=(6,fill(6,[p for p in mid if p[1] or p[2]]+
                         [(x,0,0,2) for x in range(0,6,2)]))
    ex[49]=(6,fill(6,upper+[(x,y,1,2) for x,y in product(range(0,6,2),repeat=2)]))
    ex[51]=(6,fill(6,upper+[(0,0,0,3)]+[(x,4,0,2) for x in range(0,6,2)]+
                          [(4,y,0,2) for y in range(0,4,2)]))
    ex[54]=(8,fill(8,[(*p,4) for p in product((0,4),repeat=3) if p[1] or p[2]]+
                     [(0,0,0,3),(3,0,0,3)]+[(6,y,z,2) for y,z in product((0,2),repeat=2)]))
    return ex
def main():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    cases=bases()
    assert sorted(k%7 for k in cases)==list(range(7))
    print('bases in residue order',sorted(cases,key=lambda k:k%7))
    assert max(cases)-6==48
    for start in [1,20,38,39]:
        k=start
        while k+7<48:
            cases[k+7]=bisect(*cases[k])
            k+=7
    print('constructed below 48',sorted(k for k in cases if k<48))
    q,p=cases[8]
    corrupt=[p[:-1]+[p[0]],p[:-1]+[(q,0,0,1)],p[:-1]]
    for t in corrupt:
        try:verify(q,t,len(t))
        except ValueError:pass
        else:raise ValueError('bad geometry accepted')
    print('invalid controls rejected',len(corrupt))
    catalogs={r:{tuple(map(int,line.split())) for line in open('catalog%d.txt'%r)}
              for r in range(2,6)}
    output=[]
    for k,(q,p) in sorted(cases.items()):
        verify(q,p,k)
        n=Counter(c[3] for c in p)
        s=sorted(n,reverse=True)
        if k<=47 and 2<=len(s)<=5:assert (q,*s) in catalogs[len(s)], (k,q,s)
        if k>1:
            line=' '.join(map(str,[q]+[z for a in s for z in (a,n[a])]))
            output.append(line)
            print('positive',k,'profile',line)
    Path('witnesses.json').write_text(json.dumps(cases,sort_keys=True,indent=None)+'\n')
    inp='\n'.join(output)+'\n'
    cmd=sys.argv[1] if len(sys.argv)>1 else './eliminate'
    res=subprocess.run([cmd],input=inp,text=True,capture_output=True,check=True)
    assert res.stdout==inp, res.stdout
    print('all proper geometric controls retained',len(output))
if __name__=='__main__':main()
