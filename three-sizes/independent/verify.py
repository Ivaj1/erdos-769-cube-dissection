#!/usr/bin/env python3
"""Independent exact check of the E769 specification, at most three sizes.
Ivaj, with AI assistance. Python 3.10+ standard library. No data input.
"""
from functools import cache
from itertools import combinations, product
from math import gcd
from collections import Counter
import json

LIMIT = 47


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def fewer():
    single = {(q, (1,), (q**3,)) for q in range(1, LIMIT+1) if q**3 <= LIMIT}
    double = set()
    for q in range(2, 25):
        for b, a in combinations(range(1, q), 2):
            if a+b > q or gcd(a, b) != 1 or (q % a and q % b):
                continue
            for i in range(1, min(LIMIT-1, (q//a)**3)+1):
                j, rem = divmod(q**3 - i*a**3, b**3)
                if rem == 0 and j > 0 and i+j <= min(LIMIT, (q//b)**3):
                    double.add((q, (a, b), (i, j)))
    return single, double


def normals(i, j, k, r, upper_y, upper_z):
    # Rays of intersection of two homogeneous planes. Flip toward X>0.
    for u, v in product(range(upper_y+1), range(upper_z+1)):
        x = i*v - j*u
        if not x:
            continue
        for h in range(1, r+1):
            y, z = k*v-j*h, i*h-k*u
            if (x > 0 and y > z > 0) or (x < 0 and y < z < 0):
                scale = gcd(x, y, z) * (1 if x > 0 else -1)
                yield x//scale, y//scale, z//scale


def one_plane(i, j, k, r, upper_y, upper_z):
    # Determine the side with nonzero coefficient. The free side runs
    # over its entire interval, even when the other coefficient vanishes.
    for x in range(1, max(i*upper_z, j*upper_y)+1):
        q = r*x
        if i:
            # From kX=iY+jZ and Y>Z, (i+j)Z<kX.
            for z in range(1, (k*x-1)//(i+j)+1):
                y, rem = divmod(k*x-j*z, i)
                if not rem and y < q and gcd(x, y, z) == 1:
                    yield x, y, z
        else:
            z, rem = divmod(k*x, j)
            if not rem:
                for y in range(z+1, q):
                    if gcd(x, y, z) == 1:
                        yield x, y, z


def side_sets(generator):
    seen = set()
    for pos in range(3):
        bounds = [3, 8, 45]
        top = bounds.pop(pos)
        for r in range(2, top+1):
            for m in (1, 2, 3):
                # m=i+j. For r>3, m+r-k<=3.
                for k in range(1 if r <= 3 else r+m-3, r+1):
                    for i in range(m+1):
                        for x, y, z in generator(i, m-i, k, r, *bounds):
                            s = [y, z]
                            s.insert(pos, x)
                            a, b, c = s
                            q = r*x
                            if a > b > c > 0 and a+b <= q < min(4*a, 9*b):
                                if all(q % larger for larger in s[:pos]):
                                    seen.add((q, a, b, c))
    return seen


def profiles(sides):
    found = set()
    for q, a, b, c in sides:
        # Parameterize by the first two counts and solve for the last.
        cap = min(LIMIT, (q//c)**3)
        lower = q//c if q % a and q % b else 1  # C divides Q in the former case
        va, vb, vc = a**3, b**3, c**3
        for i in range(1, min(cap-1-lower, (q//a)**3)+1):
            left = q**3 - i*va
            lo = max(1, -((vc*(cap-i)-left)//(vb-vc)))
            hi = min((left-vc*lower)//vb, (q//b)**3-i, cap-i-lower)
            for j in range(lo, hi+1):
                l, rem = divmod(left-vb*j, vc)
                if rem == 0 and i*a*a+j*b*b+l*c*c >= 2*q*q:
                    check(l >= lower and i+j+l <= cap, 'volume bounds')
                    found.add((q, (a,b,c), (i,j,l)))
    return found


def at_limit(sides):
    # Second count parameterization for the special total, independent of profiles().
    ans = set()
    for q, a, b, c in sides:
        for i in range(1, min(LIMIT-2, (q//a)**3)+1):
            j, rem = divmod(q**3-LIMIT*c**3-i*(a**3-c**3), b**3-c**3)
            l = LIMIT-i-j
            if rem or min(j,l) <= 0 or i+j > (q//b)**3 or LIMIT > (q//c)**3:
                continue
            if i*a*a+j*b*b+l*c*c < 2*q*q or (q%a and q%b and l*c < q):
                continue
            ans.add((q,(a,b,c),(i,j,l)))
    return ans


def sections(q, sides, n, dim):
    # Enumerate section histograms by solving for the smallest count.
    a,b,c = (s**(dim-1) for s in sides)
    for i in range(min(q**(dim-1)//a, n[0])+1):
        rest = q**(dim-1)-a*i
        for j in range(min(rest//b, n[1])+1):
            k, rem = divmod(rest-b*j,c)
            if rem == 0 and k <= n[2]:
                yield (i,j,k)


@cache
def stack(q, sides, n, dim=3, recursive=True):
    # At expiration events only. An intervening layer is already full.
    allowed = [h for h in sections(q,sides,n,dim)
               if dim == 2 or not recursive or stack(q,sides,h,2)]
    if not allowed:
        return False
    for s, count, values in zip(sides, n, zip(*allowed)):
        if not q*min(values) <= s*count <= q*max(values):
            return False

    @cache
    def visit(t, stock, pending):
        if t == q:
            return not any(stock) and not pending
        live = [0,0,0]
        for end, i, mult in pending:
            live[i] += mult
        for h in allowed:
            add = tuple(x-y for x,y in zip(h,live))
            if any(k < 0 or k > left or (k and t+s > q)
                   for k,left,s in zip(add,stock,sides)):
                continue
            events = sorted(pending + tuple((t+s,i,k) for i,(s,k)
                                            in enumerate(zip(sides,add)) if k))
            nxt = events[0][0]
            remain = tuple(v for v in events if v[0] != nxt)
            if visit(nxt, tuple(x-y for x,y in zip(stock,add)), remain):
                return True
        return False

    ok = visit(0,n,())
    visit.cache_clear()
    return ok


def residues(profile):
    q,s,n = profile
    for i,r in enumerate(s):
        j,k = (i+1)%3, (i+2)%3
        a,b = s[j],s[k]
        for m in sorted({q//r, (q+r-1)//r}):
            rhs = m*q*q - r*r*n[i]
            xl,xh = a//r*n[j], ((a+r-1)//r)*n[j]
            yl,yh = b//r*n[k], ((b+r-1)//r)*n[k]
            for x in range(xl,xh+1):
                y,rem = divmod(rhs-x*a*a,b*b)
                if rem == 0 and yl <= y <= yh:
                    break
            else:
                return dict(side=r, layers=m, coefficients=[a*a,b*b],
                            target=rhs, x=[xl,xh], y=[yl,yh])
    return None


def compositions(n, length):
    if length == 1:
        yield (n,)
    else:
        for h in range(n+1):
            for more in compositions(n-h,length-1):
                yield (h,)+more


def cover(weights):
    # Minimum weight vertex cover of a path. Costs indexed by last bit.
    omit, take = 0, 0
    for price in weights:
        omit, take = take, min(omit, take)+price
    return min(omit,take)


def capacity(q,n):
    def lift(lower, count):
        eligible = 0
        upper = -1
        for x in compositions(count,q-2):
            z = (0,0)+x+(0,0)
            hits = [sum(z[t:t+3]) for t in range(q)]
            if max(hits) >= len(lower):
                continue
            weights = [lower[h] for h in hits]
            eligible += 1
            upper = max(upper, cover(weights))
        return upper, eligible

    f1 = [(q-3*j)//2 for j in range(q//3+1)]
    f2 = [lift(f1,j)[0] for j in range((q//3)**2+1)]
    check(min(f2)>=0, 'missing lower capacity')
    f3,count = lift(f2,n)
    return dict(F1=f1, F2=f2, F3=f3, vectors=count)


def exclusion(p):
    q, s, n = p
    fail = residues(p)
    if fail:
        return dict(residue=fail)
    if s == (5,3,1):
        opts = list(sections(q,s,n,3))
        if all(2*j <= k for i,j,k in opts) and 2*s[1]*n[1] > s[2]*n[2]:
            return dict(section_options=opts, required=2*s[1]*n[1], available=s[2]*n[2])
    if s == (3,2,1):
        info = capacity(q,n[0])
        if info['F3']<n[1]:
            return dict(capacity=info, required=n[1])
    return None


def candidates():
    p1,p2 = fewer()
    print('one size:',len(p1),'two sizes:',len(p2))
    report = {}
    final = []
    for label, fn in [('D',one_plane),('E',normals)]:
        pool = side_sets(fn)
        allp = profiles(pool)
        special = at_limit(pool)
        check(special == {p for p in allp if sum(p[2])==LIMIT}, '47 via two parameterizations')
        print(label,'side tuples',len(pool),'profiles',len(allp),'at 47',len(special))
        weak = {p for p in allp if stack(*p,recursive=False)}
        full = {p for p in weak if stack(*p)}
        print(label,'W',len(weak),'at 47',len(weak & special),'T',len(full),'at 47',len(full & special))
        final.append(full)
        report[label] = dict(candidates=sorted(allp),W=sorted(weak),T=sorted(full),
                             at47=sorted(special))
    check(final[0]==final[1],'T discrepancy')
    check(set(report['E']['candidates'])<=set(report['D']['candidates']),'E outside D')
    return (p1,p2,final[0]),report


def pack(q,s,n):
    # First try scanning corners by size, then reserve a subcube at the
    # origin and fill its complement with a grid. This need not be complete.
    def scan(side, counts):
        cells = set()
        out = []
        for length, left in zip(s,counts):
            if not left:
                continue
            for origin in product(range(side-length+1),repeat=3):
                piece = set(product(*(range(v,v+length) for v in origin)))
                if not cells.isdisjoint(piece):
                    continue
                cells.update(piece)
                out.append((length,origin))
                left -= 1
                if not left:
                    break
            if left:
                return None
        return out
    result = scan(q,n)
    if result:
        return result
    for i, size in enumerate(s):
        if q % size:
            continue
        for inside in range(size,q,size):
            shell = [(size,v) for v in product(range(0,q,size),repeat=3) if max(v)>=inside]
            counts = list(n)
            counts[i] -= len(shell)
            if counts[i] >= 0:
                inner = scan(inside,counts)
                if inner:
                    return shell+inner
    # Allow separate uniform refinements of cells of a common macro-grid.
    for block in range(2,q):
        if q % block or any(block % size for size in s):
            continue
        origins = iter(product(range(0,q,block),repeat=3))
        if all(count % ((block//size)**3)==0 for size,count in zip(s,n)):
            out = []
            for size,count in zip(s,n):
                for _ in range(count//((block//size)**3)):
                    corner = next(origins)
                    out += [(size,v) for v in product(*(range(x,x+block,size) for x in corner))]
            return out
    raise ValueError(('no witness',q,s,n))


def witness_error(profile, tiles):
    q,s,n = profile
    if type(q) is not int or q < 1 or not 1 <= len(s) == len(n) <= 3:
        return 'shape'
    if any(type(x) is not int or x <= 0 for x in (*s,*n)):
        return 'profile'
    if gcd(*s) != 1 or list(s) != sorted(set(s),reverse=True) or sum(n)>LIMIT:
        return 'normalization'
    for side, v in tiles:
        if len(v)!=3 or type(side) is not int or side<1:
            return 'tile'
        if any(type(x) is not int or x<0 or x+side>q for x in v):
            return 'bounds'
    if Counter(k for k,v in tiles) != dict(zip(s,n)):
        return 'counts'
    if sum(k**3 for k,v in tiles) != q**3:
        return 'volume'
    for (a,x),(b,y) in combinations(tiles,2):
        if all(u+a>v and v+b>u for u,v in zip(x,y)):
            return 'overlap'
    return None


def controls(p,tiles):
    check(witness_error(p,tiles) is None, ('positive',p))
    for j in range(len(tiles)):
        check(witness_error(p,tiles[:j]+tiles[j+1:])=='counts', 'missing tile')
    check(witness_error(p, [(tiles[0][0],(p[0],0,0))]+tiles[1:])=='bounds', 'bounds')
    for j, t in enumerate(tiles):
        if any(other[0]==t[0] for other in tiles[:j]):
            dup=tiles.copy()
            dup[j]=next(other for other in tiles[:j] if other[0]==t[0])
            check(witness_error(p,dup)=='overlap', 'duplicate')
            return True
    return False


def main():
    parts, report = candidates()
    witnesses = []
    profiles_all = set.union(*parts)
    failures = []
    for p in report['E']['at47']:
        reason = exclusion(p)
        print('special',p,reason if reason else 'UNRESOLVED')
        check(reason is not None, ('special case unresolved',p))
        failures.append(dict(profile=p,reason=reason))
    check(not any(sum(p[2])==LIMIT for p in profiles_all), 'survivor at limit')
    dups = 0
    for p in sorted(profiles_all):
        w = pack(*p)
        dups += controls(p,w)
        witnesses.append(dict(profile=p,tiles=w))
    check(witness_error((2,(1,),(7,)),[(1,(0,0,0))]*7)=='volume', 'volume')
    for weights in product((0,1,4),repeat=5):
        brute = min(sum(w*x for w,x in zip(weights,bits))
                    for bits in product(range(2),repeat=5)
                    if all(i or j for i,j in zip(bits,bits[1:])))
        check(cover(weights)==brute,'path cover')
    totals = sorted({sum(p[2]) for p in profiles_all})
    report.update(P1=sorted(parts[0]), P2=sorted(parts[1]), P3=sorted(parts[2]),
                  K=totals, special=failures, feasible47=[], witnesses=witnesses)
    with open('results.json','w',encoding='utf-8') as file:
        json.dump(report,file,sort_keys=True,separators=(',',':'))
        file.write('\n')
    print('positive witnesses:',len(witnesses))
    print('negative controls: removed',sum(sum(p[2]) for p in profiles_all),
          'out of bounds',len(witnesses),'same-size duplicates',dups,'wrong volume 1')
    print('all 243 length-five cover controls agree')
    print('P1 P2 P3',*(len(p) for p in parts))
    print('K',*totals)
    print('feasible profiles at 47: none (up to three sizes)')


if __name__ == '__main__':
    main()
