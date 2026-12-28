from multi2 import *
def make():
 with open("supports.txt","w")as ff:
    for K in [40,47]:
        for q0,r0 in read("tight12.txt"):
            if K==40 and (q0%2 or top.get((47,0,q0),0)<10):continue
            Q=q0 if K==47 else q0//2
            k0=10 if K==47 else 9
            c=0;seen=set()
            for i,q,u,H,b,t,V in roots(K):
                m=min(r0-int(K==40),top.get((K,i,Q),0))
                if Q%q or m<k0:continue
                search=Search(K,i,q,u,H,b,Q,k0)
                for x,R,T,L,W in search.run():
                    # upper envelopes of admissible active spans
                    row=(K,Q,i,m,len(x),*(e for p in lo(x)for e in p),len(L),*(e for p in sorted(L.items())for e in p),len(W),*W)
                    if row in seen:continue
                    seen.add(row);c+=1
                    print(*row,file=ff)
            print(K,Q,c,flush=True)
if __name__=="__main__":make()