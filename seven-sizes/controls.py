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
def remove(dimensions,tiles,axis,twice_t):
    cut=[p for p in tiles if 2*p[axis]<twice_t<2*(p[axis]+p[3])]
    assert len({p[3] for p in cut})==1
    s=cut[0][3]
    assert len(cut)*s*s==dimensions[(axis+1)%3]*dimensions[(axis+2)%3]
    out=[]
    for p in tiles:
        if p in cut:continue
        row=list(p)
        if 2*p[axis]>twice_t:row[axis]-=s
        out.append(tuple(row))
    dims=list(dimensions)
    dims[axis]-=s
    for p in out:
        assert all(0<=p[j] and p[j]+p[3]<=dims[j] for j in range(3))
    assert sum(x[3]**3 for x in out)==dims[0]*dims[1]*dims[2]
    for a,b in combinations(out,2):
        assert any(a[i]+a[3]<=b[i] or b[i]+b[3]<=a[i] for i in range(3))
    return dims,out
def test_removal(cases):
    q,p=cases[43]
    dims=[q]*3
    for j in range(3):dims,p=remove(dims,p,j,2*q-1)
    assert dims==[32]*3
    verify(32,p,36)
    q,p=cases[20]
    dims=[q]*3
    for j in range(3):dims,p=remove(dims,p,j,2*q-1)
    assert dims==[2]*3
    verify(2,p,1)
    # A staggered full section, with the removed squares at unequal heights.
    p=fill(6,[(x,y,(x+y)//3%2,3) for x,y in product((0,3),repeat=2)])
    verify(6,p,112)
    dims,p=remove((6,6,6),p,2,5)
    assert len(p)==108 and dims==[6,6,3]
    print('uniform plane deletion checked at 43, 20 and a staggered section')
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    cases=bases()
    assert sorted(k%7 for k in cases)==list(range(7))
    print('bases in residue order',sorted(cases,key=lambda k:k%7))
    assert max(cases)-6==48
    for start in [1,20,38,39]:
        k=start
        while k+7<48:
            cases[k+7]=bisect(*cases[k])
            k+=7
    cases[50]=bisect(*cases[43])
    test_removal(cases)
    q,p=cases[8]
    corrupt=[p[:-1]+[p[0]],p[:-1]+[(q,0,0,1)],p[:-1]]
    for t in corrupt:
        try:verify(q,t,len(t))
        except ValueError:pass
        else:raise ValueError('bad geometry accepted')
    print('invalid controls rejected',len(corrupt))
    profiles=[]
    for k,(q,p) in sorted(cases.items()):
        verify(q,p,k)
        n=Counter(c[3] for c in p)
        s=sorted(n,reverse=True)
        line=' '.join(map(str,[q]+[z for a in s for z in (a,n[a])]))
        if 28<=k<=47:
            res=subprocess.run(['./generator',str(k),str(len(s))],text=True,capture_output=True,check=True)
            assert line in res.stdout.splitlines(),(k,line)
            print('generator retained',k,line)
        if k>=28:
            profiles.append(line)
    Path('witnesses.json').write_text(json.dumps(cases,sort_keys=True,indent=None)+'\n')
    inp='\n'.join(profiles)+'\n'
    for cmd in ['./filter','./small','./screen']:
        res=subprocess.run([cmd],input=inp,text=True,capture_output=True,check=True)
        assert res.stdout==inp,(cmd,res.stdout)
        print(cmd,'retained',len(profiles),'profiles, including 43 with six and 50 with seven lengths')
if __name__=='__main__':main()
