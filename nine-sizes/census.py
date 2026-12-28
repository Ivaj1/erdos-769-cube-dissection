"""Census, formats and repeatable checks for the pure witness generator."""
from streams import P,digest,run,n
import gzip,struct,sys,shutil
ids='3 43 44 45 46 84 85 86 9 14 15 18'.split()
def idx(name):return name[0] if len(name)==2 and name[0]in'48' else name
def main():
    assert __debug__
    mode=sys.argv[1]
    assert mode in ('verify','check','pack','progress')
    root=P(sys.argv[2]) if mode=='pack' else P('.')
    out=['tag\tfamily\tn\tx\ty\tz\th_n\th_x\th_y\th_z']
    late=[]
    for name in ids:
        tag='p'+name
        j=idx(name)
        if mode=='progress' and not P('z'+tag+'.bin').exists():
            print(tag,'PENDING')
            continue
        if mode=='verify':
            data=gzip.decompress(P('streams',tag+'.gz').read_bytes())
            assert int(run(['./verify','47','9',j],data).split()[0])==n(data)
            assert run(['./moment','9'],data)==data
            v=[data]
            for u,w in [('300','45'),('20000','200'),('350000','900')]:
                v.append(run(['./layer',j,u,w],v[-1]))
        else:
            data=gzip.decompress(P(tag+'.gz').read_bytes())
            tail=P(tag+'.log').read_text().splitlines()[-1]
            assert tail.startswith('end '+j+' ') and ' unique '+str(n(data))+' ' in tail
            assert int(P('v'+tag+'.log').read_text().split()[0])==n(data)
            v=[data]+[P(g+tag+'.bin').read_bytes()for g in 'xyz']
            if mode=='pack':
                (root/'streams'/(tag+'.gz')).write_bytes(gzip.compress(data,mtime=0))
                for p in ['','v','x','y','z']:shutil.copyfile(p+tag+'.log',root/'logs'/(p+tag+'.log'))
        print(tag,j,*map(n,v),flush=True)
        assert not v[-1],tag
        out.append('\t'.join([tag,j]+list(map(str,map(n,v)))+list(map(digest,v))))
        for row in struct.iter_unpack('<19H',v[-2]):
            late.append(tag+' '+' '.join(map(str,row)))
    if mode=='progress':return
    for file,rows in [('pure.tsv',out),('pure-late.txt',late)]:
        p=root/'reference'/file
        t=''.join(row+'\n'for row in rows)
        if mode=='pack':p.write_text(t)
        else:assert p.read_text()==t,file
    print('All pure streams accounted for.')
if __name__=='__main__':main()
