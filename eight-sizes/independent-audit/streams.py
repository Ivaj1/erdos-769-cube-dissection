"""Confirm every census digest and the pass-to-pass ordering on a fresh replay."""
from pathlib import Path
import gzip, hashlib, struct, sys
from collections import Counter
from math import gcd

if not __debug__: raise RuntimeError("Enable Python assertions")
ref=Path(sys.argv[1])
data=Path(sys.argv[2])
def read(path):
    return gzip.open(path,'rb').read() if path.suffix=='.gz' else path.read_bytes()
def monotone(src,dst,width):
    assert len(src)%width==len(dst)%width==0
    i=0
    for j in range(0,len(dst),width):
        while i<len(src) and src[i:i+width]!=dst[j:j+width]:i+=width
        assert i<len(src)
        i+=width
def textset(path):
    return {tuple(map(int,line.split())) for line in path.read_text().splitlines()}

seen=set()
front=Counter()
final=Counter()
aux=Counter()
numbers={}
for row in (ref/'census.txt').read_text().splitlines():
    tokens=row.split()
    K,r,i,n,q,ngrid=map(int,tokens[:6])
    assert (K,r,i) not in seen
    seen.add((K,r,i))
    main=K==47 and r==8
    folder=data/('' if main else 'forty' if K==40 else 'nine')
    paths=[folder/f'fast{i}.bin.gz',folder/('combined.bin' if main and i==4 else f'rest{i}.bin'),folder/f'maybe{i}.bin']
    if main:paths.append(folder/f'checked{i}.bin')
    blobs=[read(path) for path in paths]
    if i==4 and main:
        assert n==2223523
        assert blobs[1]==b''.join(read(folder/f'rest4-{a}.bin') for a in (0,1300000,1650000))
    fmt=struct.Struct('<'+str(2*r+1)+'H')
    sizes=[len(b)//fmt.size for b in blobs]
    assert sizes==[n,*map(int,tokens[6:5+len(paths)])]
    assert [hashlib.sha256(b).hexdigest() for b in blobs]==tokens[5+len(paths):]
    grids=set()
    last=()
    for p in fmt.iter_unpack(blobs[0]):
        assert last<p
        last=p
        Q=p[0]
        grids.add(Q)
        sides,stock=p[1::2],p[2::2]
        assert gcd(Q,*sides)==1 and all(stock) and sum(stock)==K
        assert Q>sides[0] and sides[-1]>0 and all(a>b for a,b in zip(sides,sides[1:]))
        assert sum(s**3*t for s,t in zip(sides,stock))==Q**3
        assert all(sum(stock[:h+1])<=(Q//s)**3 for h,s in enumerate(sides))
    assert max(grids,default=0)==q and len(grids)==ngrid
    for a,b in zip(blobs,blobs[1:]):monotone(a,b,fmt.size)
    if main:
        front.update(fmt.iter_unpack(blobs[2]))
        final.update(fmt.iter_unpack(blobs[3]))
    elif K==40:aux.update(fmt.iter_unpack(blobs[2]))
    else:assert not blobs[2]
    nums=numbers.setdefault((K,r),[0]*len(paths))
    numbers[K,r]=[a+b for a,b in zip(nums,sizes)]
allids=set(range(3,19))
rest={3,4,8,9,14,15,18}
assert seen=={(k,8,j) for k in (40,47) for j in allids}|{(47,9,j) for j in allids-rest}
assert set(front)==textset(ref/'before.txt') and len(front)==411
assert set(final)==textset(ref/'terminal.txt') and len(final)==5
assert set(aux)==textset(ref/'forty/terminal.txt') and len(aux)==1
assert numbers=={(47,8):[3238919,400586,441,6],(40,8):[265587,17166,1],(47,9):[1263173,22583,0]}
print(len(seen),'family runs. All decompressed hashes, arithmetic, order and subsequences agree.')
for key,v in sorted(numbers.items()):print(*key,*v)
for label,rows in [('second',front),('third',final)]:
    print(label,'distinct',len(rows),'multiplicities',sorted(Counter(rows.values()).items()))
