"""Recompute schedule hashes and compare binary profile streams.
Each record contains 19 little-endian unsigned 16-bit integers."""
import gzip, hashlib, struct, subprocess, sys, re, shutil
from pathlib import Path as P
def digest(b):return hashlib.sha256(b).hexdigest()
def run(cmd,b):
    p=subprocess.run(cmd,input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    return p.stdout
def n(b):
    assert len(b)%38==0
    return len(b)//38
def index(tag):
    name=tag.split('-')[-1]
    return int(name if name in ('14','15','18') else name[0])
def cases():
    allnames='3 9 14 15 18 43 44 451 452 453 4541 4542 4543 461 462 463 4641 4642 4643 84 85 861 862 863 864'.split()
    restored='18 43 44 84 85 451 452 453 461 462 463 861 862 863'.split()
    out=[p for name in allnames for p in ([name,'r1-'+name,'r2-'+name] if name in restored else [name])]
    assert len(out)==53
    assert P('cases.txt').read_text().split()==out
    return out
def replay(tag):
    j=str(index(tag))
    post=gzip.decompress(P('streams',tag+'.gz').read_bytes())
    assert int(run(['./verify','47','9',j],post).split()[0])==n(post)
    assert run(['./moment','9'],post)==post
    runs=[post]
    for u,v in [('300','45'),('20000','200'),('350000','900')]:
        runs.append(run(['./layer',j,u,v],runs[-1]))
    return runs
def main():
    assert __debug__ and sys.argv[1:]==['verify']
    lines=P('reference','mixed.tsv').read_text().splitlines()[1:]
    expect={r.split()[0]:r.split()for r in lines}
    assert list(expect)==cases() and len(expect)==len(lines)
    late=[];total=[0]*4
    for tag in cases():
        v=replay(tag)
        counts=list(map(n,v))
        print(tag,index(tag),*counts,flush=True)
        assert not v[-1],tag
        assert [tag,str(index(tag))]+list(map(str,counts))+list(map(digest,v))==expect[tag]
        total=[a+b for a,b in zip(total,counts)]
        for z in struct.iter_unpack('<19H',v[-2]):
            late.append(tag+' '+' '.join(map(str,z)))
    assert total==[224596,57770,17,0]
    assert P('reference','late.txt').read_text()==''.join(s+'\n'for s in late)
    print('Post-moment streams matched.',*total)
if __name__=='__main__':main()
