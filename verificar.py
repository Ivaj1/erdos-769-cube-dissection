import re,itertools
def feasible(q,lens,n,dim):
    rows=[]
    for r in itertools.product(*(range(min(t,(q//s)**dim)+1) if s else [0] for s,t in zip(lens,n))):
        if sum(x*s**dim for x,s in zip(r,lens))!=q**dim: continue
        if any(s and sum(r[:i+1])>(q//s)**dim for i,s in enumerate(lens)):continue
        if dim==2 and not feasible(q,lens,r,1):continue
        rows.append(r[:2])
    if not rows:return False
    # In the scaled convex hull of feasible slice counts
    D=q
    U,V=lens[0]*n[0],lens[1]*n[1]
    pts=sorted(set(rows))
    def half(it):
        h=[]
        for p in it:
            while len(h)>1 and cross(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        return h
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if len(pts)==1:return (U,V)==tuple(D*a for a in pts[0])
    H=half(pts)[:-1]+half(pts[::-1])[:-1]
    if not (pts[0][0]*D<=U<=pts[-1][0]*D and min(b for a,b in pts)*D<=V<=max(b for a,b in pts)*D):return False
    return all((d-a)*(V-b*D)>=(e-b)*(U-a*D) for (a,b),(d,e) in zip(H,H[1:]+H[:1]))
def survive(p):
    for line in open(p):
        if not line[0].isdigit():continue
        k,q,i,a,j,b,h,c=map(int,re.findall('[0-9]+',line))
        if a+b>q:continue
        if not feasible(q,(a,b,c),(i,j,h),2):continue
        yield (k,q,i,a,j,b,h,c)

from functools import lru_cache
def compatible(q,S,nums):
    # A planar section with prescribed counts must admit an exact tiling.
    @lru_cache(None)
    def plane(h,r):
        z=min(h)
        if z==q:return not any(r)
        x=h.index(z)
        for i,(l,k) in enumerate(zip(S,r)):
            if not k or z+l>q or x+l>q or h[x:x+l]!=(z,)*l:continue
            if plane(h[:x]+(z+l,)*l+h[x+l:],r[:i]+(k-1,)+r[i+1:]):return True
        return False
    L=[r for r in itertools.product(*(range(min(t,(q//s)**2)+1) if s else [0] for t,s in zip(nums,S)))
       if sum(l*l*x for l,x in zip(S,r))==q*q
       and all(not s or sum(r[:d+1])<=(q//s)**2 for d,s in enumerate(S))
       and (len(S)!=3 or feasible(q,S,r,1)) and plane((0,)*q,r)]
    plane.cache_clear()
    @lru_cache(None)
    def f(z,starts,left):
        if z==q:return not any(left)
        active=tuple(sum(h) for h in starts)
        for r in L:
            inc=tuple(x-y for x,y in zip(r,active))
            if any(x<0 or x>l or (x and z+s>q) for x,l,s in zip(inc,left,S)):continue
            updated=tuple((h+(x,))[1:] if h else () for h,x in zip(starts,inc))
            rest=tuple(l-x for l,x in zip(left,inc))
            if f(z+1,updated,rest):return True
        return False
    ans=f(0,tuple((0,)*(s-1) for s in S),nums)
    f.cache_clear()
    return ans
def check3d():
    rows=list(survive("perfiles.txt"))
    final=[]
    for k,q,i,a,j,b,h,c in rows:
        if compatible(q,(a,b,c),(i,j,h)):final.append((k,q,i,a,j,b,h,c))
    counts=sorted(set(x[0] for x in final) | {1,8,27})
    unique={1,8,15,20,22,27,29,34,36,38,39,41,43,45,46}
    print('3D after hulls:',len(rows),'after stacking:',len(final))
    print('3D k <= 47 with <= 3 side lengths:',counts)
    print('3D at 47, after hulls:',[x[1] for x in rows if x[0]==47])
    assert set(counts)==unique and len(rows)==87 and len(final)==37
    assert {15,20,22,29,34,38,39,46}.issubset(counts)
    assert compatible(8,(4,3,2,1),(6,2,4,42))
    assert compatible(6,(3,2,1),(5,5,41))
    assert compatible(6,(3,2,1),(4,9,36))
    assert not compatible(6,(3,2,1),(3,13,31))
from math import isqrt
from fractions import Fraction as F

def radical(a,b,c):
    """a+sqrt(b) >= sqrt(c), for nonnegative integers."""
    assert min(a,b,c)>=0
    f=c-b-a*a
    return f<=0 or 4*a*a*b>=f*f

def dyadic(K):
    passed=0
    final=[]
    # j<1156 for K<=51, since 32-4*sqrt(51)>3, so sqrt(j)<34.
    assert 0<K<=51
    for j in range(1,1156):
        budget=K-((1-j)%15)
        for m in range(1,budget+1):
            r=16*j-m
            if r<12 or not radical(2*m,r*(budget-m),1024*j):continue
            passed+=1
            rest=budget-m
            for b in range(min(rest,16*r//625)+1):
                for a in range(min(rest-b,(16*r-625*b)//81)+1):
                    for l in range(min(rest-b-a,16*r-625*b-81*a)+1):
                        n=rest-a-b-l
                        w=16*r-625*b-81*a-l
                        if w>0 and n<16:continue
                        if radical(2*(l+9*a+25*b),n*w,1024*r):
                            final.append((j,m,r,b,a,l,n,w))
    if K==51:assert passed==287
    print('4D power-of-two board, K <=',K,
          'first filter',passed,'final survivors',len(final))
    return final

def arithmetic():
    # 6 squares prime to 3. Patterns in the 3 x 3 matrix of short arcs.
    triples=[p for p in itertools.combinations_with_replacement(range(7),3) if sum(p)==6]
    patterns=[]
    for r,c in itertools.product(triples,repeat=2):
        if any((i+j-2)<0 or (i+j-2)%3 for i,j in itertools.product(r,c)):continue
        if min(r+c)==0:continue # zero row/column and opposite lines all of size 2
        patterns.append((r,c))
    assert patterns==[((1,1,4),(1,1,4))]
    print('4D, modulus 3: possible row and column patterns',patterns)
    # Q divisible by 9, at most 51 tiles
    assert 48*F(7,27)**2+3*F(1,3)**2<4
    # q multiple of 3, not 9, also divisible by 2
    left=[]
    for n in (48,51):
        for v in range(52-n): # odd multiples of three
            for x in range(n+1): # odd nonmultiples of three
                if x+v not in (16,32,48):continue
                if x+v==16 and x*v:continue
                # Cauchy with multiplier 1/6
                E=F(x,36)+F(n-x,9)+F(v,4)
                if E<4 or (E==4 and x and n-x):continue
                left.append((n,x,v))
    assert left==[(51,16,0)]
    # q divisible by 12, 16 odd tiles all prime to three
    assert not [y for y in range(36)
                if 1+F(y,4)>=4 and 1+F(y,36)+F(35-y,9)>=4]
    # q=6, n=51, all prime to 3, Q^4, count avoid 3,6
    assert not [(i,j,l,51-i-j-l) for i in range(52)
                for j in range(52-i) for l in range(52-i-j)
                if 51-i-j<=1 and i+16*j+256*l+625*(51-i-j-l)==6**4]
    print('4D, odd divisors: exclusions for 51 checked')
    assert not dyadic(51)
import json
from itertools import product

def cells(tile):
    *p,s=tile
    return product(*(range(v,v+s) for v in p))

def validate(q,tiles,d,n):
    assert len(tiles)==n
    occupied=set()
    for tile in tiles:
        *p,s=tile
        assert len(p)==d and all(type(x)==int for x in tile)
        assert s>0 and all(0<=x<=q-s for x in p)
        for x in cells(tile):
            assert x not in occupied
            occupied.add(x)
    assert len(occupied)==q**d
    assert sum(t[-1]**d for t in tiles)==q**d

def fill(q,d,big):
    used=set()
    for tile in big:used.update(cells(tile))
    return big+[(*x,1) for x in product(range(q),repeat=d) if x not in used]

def split(q,T,index):
    # Split the requested cube into eight equal subcubes.
    *o,s=T[index]
    child=[(*(2*x+i*s for x,i in zip(o,e)),s) for e in product(range(2),repeat=3)]
    rest=[tuple(2*x for x in t) for i,t in enumerate(T) if i!=index]
    return 2*q,rest+child

def three():
    examples={1:(1,[(0,0,0,1)])}
    for q in (3,4):
        t=fill(q,3,[(0,0,0,q-1)])
        examples[len(t)]=(q,t)
    base=[(*p,3) for p in product((0,3),repeat=3)]
    # Two adjacent 3-cubes give a 6 x 3 x 3 cavity
    t=[c for c in base if c[1] or c[2]]+[(x,0,0,2) for x in (0,2,4)]
    examples[39]=(6,fill(6,3,t))
    # Top slab and 3 x 3 array in the middle slab
    top=[c for c in base if c[2]==3]
    examples[49]=(6,fill(6,3,top+[(x,y,1,2) for x,y in product((0,2,4),repeat=2)]))
    examples[51]=(6,fill(6,3,top+[(0,0,0,3)]+[(x,4,0,2) for x in (0,2,4)]
                                  +[(4,y,0,2) for y in (0,2)]))
    v=[(*p,4) for p in product((0,4),repeat=3) if p[1] or p[2]]
    examples[54]=(8,fill(8,3,v+[(0,0,0,3),(3,0,0,3)]
                              +[(6,y,z,2) for y,z in product((0,2),repeat=2)]))
    for k in sorted(examples):
        q,T=examples[k]
        validate(q,T,3,k)
    assert sorted(k%7 for k in examples)==list(range(7))
    assert max(examples)-7+1==48
    allsmall={}
    for k in (1,20,38,39):
        q,T=examples[k]
        while k<48:
            validate(q,T,3,k)
            assert len({c[-1] for c in T})<=3
            allsmall[k]=(q,T)
            if k==39:
                T=fill(6,3,[t for t in T if t[-1]==3 or (t[-1]==2 and t[0]!=4)])
            else:
                q,T=split(q,T,max(range(k),key=lambda j:T[j][-1]))
            k+=7
    print('3D constructive controls:',sorted(allsmall))
    print('3D bases mod 7:',sorted(examples,key=lambda k:k%7),'cutoff <= 48')
    return examples

def four():
    # Coordinates re-encoded in regular blocks, credited to Josepho, eadd573
    with open('bloques4.json',encoding='utf-8') as f:raw=json.load(f)
    counts=[]
    for r in range(15):
        q,k,blocks=raw[str(r)]
        big=[]
        for s,o,sizes in blocks:
            assert len(o)==len(sizes)==4 and min(sizes)>0
            big.extend([(*(a+s*j for a,j in zip(o,index)),s)
                      for index in product(*(range(m) for m in sizes))])
        T=fill(q,4,big)
        validate(q,T,4,k)
        assert k%15==r
        counts.append(k)
        if r==13:
            for changed in [T[1:],T[:-1]+[T[0]],T[:-1]+[(q,0,0,0,1)]]:
                try:validate(q,changed,4,k)
                except AssertionError:continue
                raise RuntimeError('negative control undetected')
    print('4D Josepho:',counts,'cutoff <=',max(counts)-14,'mutations rejected')
    assert max(counts)-14==689

def finite_controls():
    # Useful checks, not a proof of the geometric or asymptotic statements.
    for p in [5,7]:
        assert not [a for a in product(range(8),repeat=(p-1)//2)
          if sum(a)==7 and sum(v*j*j for j,v in enumerate(a,1))%p==0 and all(sum(v*min((h*j)%p,(-h*j)%p)
          for j,v in enumerate(a,1))>=2*p for h in range(1,p))]
    for d in range(8,201):
        # Quantities with half-integer exponents are squared before comparing.
        assert F(13,10)**(d-2) >= F(101*d,400)**2
        assert F(d-2,d)**(d-2)>F(4,11)**2
    for a in range(50):
        for b in range(50):
            for c in range(50):
                assert radical(a,b,c)==(a*(10**9)+isqrt(b*10**18)>=isqrt(c*10**18))
    print("Scalar controls and small-prime cases OK")

if __name__=="__main__":
    if not __debug__:raise SystemExit("Run without -O. Assertions required.")
    finite_controls()
    arithmetic()
    check3d()
    three()
    four()

