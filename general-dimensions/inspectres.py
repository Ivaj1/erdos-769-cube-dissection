from projscan import *
from itertools import product,combinations
from math import gcd,comb
def system(E):
    k=1+E[-1][1]
    L=[[0]*k for _ in range(k)]
    for x,y in E:
        L[x][x]+=1;L[y][y]+=1;L[x][y]-=1;L[y][x]-=1
    components=[]
    for u in range(k):
        if any(u in c for c in components):continue
        c={u}
        while True:
            z=c|{y for x,y in E if x in c}|{x for x,y in E if y in c}
            if z==c:break
            c=z
        components.append(sorted(c))
    J=[v for c in components for v in c[1:]]
    M=[[L[i][j]for j in J]for i in J]
    return J,M,components
def det(M):
    M=[r[:] for r in M]
    z=1
    for j in range(len(M)):
        v=M[j][j]
        assert v>0
        for i in range(j+1,len(M)):
            for h in range(j+1,len(M)):
                b=M[i][h]*v-M[i][j]*M[j][h];assert b%z==0
                M[i][h]=b//z
        z=v
    return z
def kernel(L,p):
    A=[row[:]for row in L]
    c=[];n=len(L)
    for j in range(n):
        h=len(c)
        i=next((i for i in range(h,n) if A[i][j]%p),None)
        if i==None:continue
        A[h],A[i]=A[i],A[h];s=pow(A[h][j],-1,p)
        A[h]=[x*s%p for x in A[h]]
        for i in range(n):
            if i==h:continue
            A[i]=[(x-A[i][j]*y)%p for x,y in zip(A[i],A[h])]
        c.append(j)
    free=[j for j in range(n) if j not in c]
    for a in product(range(p),repeat=len(free)):
        if not any(a):continue
        v=[0]*n
        for j,x in zip(free,a):v[j]=x
        for i,j in enumerate(c):v[j]=-sum(A[i][k]*v[k] for k in free)%p
        yield v
def data(E):
    J,L,C=system(E)
    D=det(L);assert 1<=D<=comb(len(E),len(J))
    for p in range(5,D+1):
        if D%p or any(p%i==0 for i in range(2,p)):continue
        for v in kernel(L,p):
            Z=[0]*(E[-1][1]+1)
            for i,a in zip(J,v):Z[i]=a
            r=tuple((Z[b]-Z[a])%p for a,b in E)
            if 0 in r or r[0]!=1:continue
            yield p,Z,r,C
def masks(E,p,Y):
    for n in [2,3,4,5]:
        for ids in combinations(range(len(E)),n):
            L=0;x=0
            for i in ids:
                a,b=E[i]
                if a<L or x!=Y[a]:break
                L=b;x=Y[b]
            else:
                if not x:yield ids
def check(E,p,Z,C):
    for a in product(range(p),repeat=len(C)):
        Y=Z[:]
        for u,c in zip(a,C):
            for v in c:Y[v]=(Y[v]+u)%p
        A=list(masks(E,p,Y))
        if len(set(i for t in A for i in t))==len(E):yield Y,A
