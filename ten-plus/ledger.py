"""Check coverage and compute canonical digests for all the finite stages.
Run after build.sh generated its tables, or on the included compressed traces."""
from pathlib import Path
from hashlib import sha256
import gzip,sys
from collections import Counter,defaultdict
from high import parse,read
D={}
def rows(path):
    d=(gzip.open(path,'rb').read() if path.endswith('.gz') else Path(path).read_bytes())
    assert not d or d.endswith(b'\n'),path
    A=d.decode('ascii').splitlines()
    D[path]=[len(A),sha256(d).hexdigest()]
    return A
def txt(p):return rows(p+'.txt')
def keep(p):return set(txt(p))
def counts(p):return Counter(txt(p))
def pending(p):
    return [s.split(' ',1)[1] for s in txt(p+'-pend')]
for x in ['rectangle','tight3','report3','single','tight12','report12','plans','before-supports','supports']:txt(x)
assert len(read("remaining-high.txt"))==46 and sum(r-9 for q,r in read('remaining-high.txt'))==616
assert len(read("tight12.txt"))==24 and sum(r-9 for q,r in read('tight12.txt'))==227
streams=[
 ("cap","before-supports","cap"),("second","priority","second"),("ref","ref","ref-stock"),("repeat","repeat","repeat-stock"),("sixty","sixty","sixty-stock"),("rr72","rr72","rr72-stock"),("late72","late72","late72-stock"),
 *((f"hi{j}",f"hh{j}",f"hi{j}-stock")for j in [80,96,120]),
 ("last80","joined80","last80-stock"),("end80","end80","end80-stock"),
 *((f"g96-{j}",f"g96-{j}",f"g96-{j}-stock")for j in [19,3,9]),
 ("correction","correction","correction-stock")]
allstocks=set()
B={}
tot=[0]*9
def loadstocks(v):
    return rows(v+'.gz') if v.startswith(('g96-','last80-','end80-')) else txt(v)
for name,inp,stock in streams:
    a=txt(inp); b=txt(name+'-pend'); c=loadstocks(stock)
    pairs=Counter(tuple(map(int,s.split()[:2])) for s in a)
    assert all(16<=q<=120 and k in [40,47]for k,q in pairs)
    for line in b:
        j,s=line.split(' ',1)
        assert a[int(j)-1]==s
    assert len(set(b))==len(b)
    B[name]=set(c)
    allstocks.update(c)
    # Confirm every complete profile has the right count, volume and order.
    for s in c:
        k,q,i,*u=map(int,s.split())
        assert sum(u[1::2])==k and sum(x**3*n for x,n in zip(u[::2],u[1::2]))==q**3
        assert u[::2]==sorted(set(u[::2]),reverse=True)
        assert 2<=i<=22 and 9<=len(u)//2<=23
    if Path(stock+'.log').exists():
        ls=[list(map(int,s.split()[:9]))for s in open(stock+'.log')]
        assert {tuple(z[:2]):z[2] for z in ls}==pairs
        assert sum(z[3]for z in ls)==len(b) and sum(z[8] for z in ls)==len(c)
        tot=[h+sum(z[j]for z in ls)for j,h in enumerate(tot)]
    print(f'{name:14} {len(a):8} {len(b):7} {len(c):8}')
print("distinct stock records",len(allstocks))
print("column sums, starting at input rows",*tot[2:])
# Cover every corrected root, including the one repeat from Q=96.
added=keep('supports')-keep('before-supports')
surv=set()
for s in added:
    k,q,i,h,u,P,W=parse(s)
    if sum(sorted(u.elements(),reverse=True)[:2])<=q:surv.add(s)
assert len(added)==3868 and len(surv)==59
assert keep('correction')==surv|set(pending('g96-9'))
assert not pending("correction") and not B['correction']
# Work queues. Re-expansion at the specified levels is part of build.sh.
def grid(s):return int(s.split()[1])
A=pending("cap");keep_priority=keep("priority")
assert [s for s in A if grid(s)<=44 or grid(s) in {54,81,84,90,108}]==txt('priority')
assert {grid(s) for s in A if s not in keep_priority}=={48,56,60,72,80,96,120}
assert all(grid(s)==90 for s in pending("second"))
import refine
assert Counter(refine.base())==Counter(A)-counts('priority')+Counter(pending('second'))
assert pending('ref')==txt('repeat') and pending('repeat')==txt('sixty')
assert pending('rr72')==txt('late72') and not pending('late72') and not pending('sixty')
assert all(grid(s)==60 for s in txt('sixty'))
assert pending('last80')==txt('end80') and not pending('end80')
assert not txt('joined120')
assert Counter(pending('hi96'))==sum((counts('g96-'+str(j))for j in [3,9,19]),Counter())
assert not pending("g96-3") and not pending("g96-19")
# Recompute family attachment by independent componentwise comparison.
catalog=defaultdict(list)
for q,b,*v in read('tri.txt'):
    catalog[q,tuple(v[::2])].append(dict(zip(v[::2],v[1::2])))
def attach(S):
    out=set()
    for s in S:
        k,q,i,*u=map(int,s.split())
        if i<=18:out.add(s);continue
        a=dict(zip(u[::2],u[1::2]))
        for j,key in enumerate(sorted(catalog),1):
            p=key[0]
            if q%p:continue
            if any(all(a.get(x*(q//p),0)>=v for x,v in r.items())for r in catalog[key]):
                assert j!=1
                out.add(' '.join(map(str,[k,q,j,*u])))
    return out
required=attach(allstocks)
discharged=set()
for j in ['forty','heap','large','add','tail60','more72','new80','new96','new120','g96-3','g96-9','g96-19','last80','end80','deep']:
    if j in ['last80','end80']:
        start=B[j]
        assert attach(start)==start
    elif j=='deep':start=keep(j)
    else:
        start=keep(j+'-group')
        if j.startswith('g96-'):source=B[j]
        else:source=keep(j)
        assert attach(source)==start
    s=start
    for letter in ('a','b','c'):
        if j=="deep" and letter=='a':continue
        if not Path(f"{j}-{letter}.txt").exists():break
        t=keep(j+'-'+letter)
        assert t<=s
        s=t
    discharged.update(start-s)
    print(f"{j:12} groups {len(start):8} forwarded {len(s):6}")
assert txt('deep-b')==sum([txt('d96-%02d-retry'%i)for i in range(4)],[])
assert txt('deep')==sum([rows('d96-%02d'%i)for i in range(4)],[])
assert required<=discharged,len(required-discharged)
print('positioned requirements',len(required),'undischarged',len(required-discharged))
for p in ['pins80','pins120']:txt(p)
Path("trace.tsv").write_text("".join(f"{p}\t{n}\t{v}\n"for p,(n,v) in sorted(D.items())))
