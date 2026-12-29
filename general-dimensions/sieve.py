from inspectres import *
def reject(A,m):
    for i in range(m):
        for j,k in combinations((x for x in range(m) if x!=i),2):
            if all(int(i in a)>=int(j in a)+int(k in a) for a in A):
                return 'double'

    return 'open'

def rows(E):
 return [tuple(i for i,(a,b) in enumerate(E) if a<=j<b)for j in range(E[-1][1])]
def inconsistent(E,F,v,r):
    def mat(L):
        return [[int(a<=i<b)for i in range(L[-1][1])]for a,b in L]
    X=mat(E);Y=mat(F)
    A=[x+[-t for t in Y[v[i]]]for i,x in enumerate(X)]
    base={}
    def reduce_row(w):
        for k,row in base.items():
            if w[k]:w=[x*row[k]-w[k]*y for x,y in zip(w,row)]
        return w
    for w in A:
        w=reduce_row(w)
        if any(w):
            k=next(k for k,x in enumerate(w)if x)
            base[k]=w
    for i,j in combinations(range(len(r)),2):
        if r[i]==r[j]:continue
        w=[x-y for x,y in zip(X[i],X[j])]+[0]*len(Y[0])
        if not any(reduce_row(w)):return True
    return False

def matches(E,F,r,s,p,A,B):
    # Each partial strip must extend to a mask of its exact size on the other axis.
    n=len(E)
    X=[row for row in rows(E)if row]
    Y=[row for row in rows(F)if row]
    def options(rows,masks):
        return [[sum(1<<h for h in mask) for mask in masks if len(mask)==len(row)]for row in rows]
    H=options(X,B)
    G=options(Y,A)
    if not all(H+G):return
    for t in range(1,p):
        if sorted(t*x%p for x in r)!=sorted(s):continue
        def extend(v,used,H,G):
            i=len(v)
            if i==n:
                yield v
                return
            for j in range(n):
                if used>>j&1 or s[j]!=r[i]*t%p:continue
                if i and E[i]==E[i-1] and j<=v[-1]:continue
                if j and F[j]==F[j-1] and not (used>>(j-1)&1):continue
                HH=[[m for m in h if bool(m>>j&1)==(i in row)] for row,h in zip(X,H)]
                if not all(HH):continue
                GG=[[m for m in g if bool(m>>i&1)==(j in row)] for row,g in zip(Y,G)]
                if all(GG):yield from extend(v+(j,),used|(1<<j),HH,GG)
        yield from extend((),0,H,G)

def pairs(O):
    stats=Counter()
    for i,(E,p,r,Y,A) in enumerate(O):
        for j,(F,l,s,Z,B)in enumerate(O):
            if len(E)!=len(F) or p!=l:continue
            for v in matches(E,F,r,s,p,A,B):
                a=pair(E,F,r,s,p,A,B,v)
                assert a>=2
                stats[len(E),p,a]+=1
                if a==3:yield i,j,v
    print('Canonical pairs (n,p,stage) where stage 2 means forced equality', stats)
def pair(E,F,r,s,p,A,B,v):
    # X intervals indexed by i, Y intervals indexed by v[i].
    if any(s[v[h]]!=r[h]*s[v[0]]%p for h in range(len(E))):return 0
    if any(tuple(sorted(v[k]for k in row))not in B for row in rows(E)if row):return 1
    if any(tuple(sorted(v.index(k)for k in row))not in A for row in rows(F)if row):return 1
    if inconsistent(E,F,v,r):return 2
    return 3

def test():
    # Actual p=5 example with A/min^2=25, outside the strict bound.
    squares=[(0,0,3),(3,0,2),(0,3,2),(3,3,2),(3,2,1),(4,2,1),(2,3,1),(2,4,1)]
    assert all(sum(x<=i<x+l and y<=j<y+l for x,y,l in squares)==1
               for i in range(5)for j in range(5))
    def axis(k):
        z=sorted({u[k]+b for u in squares for b in [0,u[2]]})
        labels=sorted(range(8),key=lambda i:(squares[i][k]+squares[i][2],squares[i][k]))
        Q=tuple((z.index(squares[i][k]),z.index(squares[i][k]+squares[i][2])) for i in labels)
        assert Q in orders(8)
        f=pow(squares[labels[0]][2],-1,5)
        for p,Z,r,C in data(Q):
            for Y,A in check(Q,p,Z,C):
                if p==5 and Y==[t*f%5 for t in z]:
                    assert tuple(squares[i][2]*f%5 for i in labels)==r
                    return labels,Q,r,A
        raise AssertionError('control missing')
    I,E,r,A=axis(0)
    J,F,s,B=axis(1)
    v=tuple(J.index(x) for x in I)
    assert pair(E,F,r,s,5,A,B,v)==3
    assert any(pair(E,F,r,s,5,A,B,u)==3 for u in matches(E,F,r,s,5,A,B))
    bad=list(r);bad[2]=bad[2]%4+1
    assert pair(E,F,bad,s,5,A,B,v)==0
    assert pair(E,F,r,s,5,[],B,v)==1
    assert not ranked([(0,1),(1,2),(0,2)])
    assert widths([(0,1),(1,2),(0,2)])==[1,1,2]
    assert reject([(0,1),(0,2)],3)=='double'
    print('controls: genuine 5 by 5 tiling passed, mutations rejected')

def main():
    O=[]
    print('n    orders   width   rank   residues  cover  single_survivors')
    import sys
    cut=None if '--full' in sys.argv else 11
    for m in range(4,11):
        a=b=c=e=f=h=0
        a=raw_count(m)
        for E in orders(m,cut):
            if sum(x*x for x in widths(E))>=11:continue
            b+=1
            if m>=9 and not ranked(E):continue
            c+=1
            for p,Z,r,C in data(E):
                e+=1
                for Y,A in check(E,p,Z,C):
                    f+=1
                    if m<8 or reject(A,m)=='open':
                        h+=1
                        O.append((E,p,r,Y,A))
        print(m,a,b,c,e,f,h)
    print('Single-axis survivors in order')
    for q in O:print(q)
    assert Counter((len(q[0]),q[1])for q in O)=={(7,7):2,(8,5):4,(10,7):44,(10,5):13}
    S=list(pairs(O))
    print('Unresolved:',len(S))
    for u in S:print('OPEN',u)
    assert not S
    test()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    main()
