"""Read every binary stream, check the profile equations separately, hash the bytes."""
from pathlib import Path
from hashlib import sha256
import gzip,subprocess,sys
def identity(path,width):
    f=gzip.open(path,'rb') if str(path).endswith(".gz") else open(path,'rb')
    h=sha256();n=0
    for chunk in iter(lambda:f.read(131072),b""):
        h.update(chunk);n+=len(chunk)
    f.close()
    assert n%width==0
    return str(n//width),h.hexdigest()
def data(K,r,folder,I):
    p=Path(folder)
    width=2*(2*r+1)
    for j in I:
        path=p/f'fast{j}.bin.gz'
        proc=subprocess.Popen(['./verify',str(K),str(r),str(j)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        with gzip.open(path,'rb') as f:
            for chunk in iter(lambda:f.read(131072),b""):proc.stdin.write(chunk)
        proc.stdin.close()
        rec=proc.stdout.read().decode().split()
        assert proc.wait()==0 and len(rec)==3
        n,h=identity(path,width)
        assert n==rec[0]
        rest='combined.bin' if r==8 and j==4 and K==47 else f'rest{j}.bin'
        steps=[p/rest,p/f'maybe{j}.bin']
        if K==47 and r==8:steps.append(p/f'checked{j}.bin')
        cuts=[identity(t,width) for t in steps]
        print(K,r,j,*rec,*(c[0] for c in cuts),h,*(c[1]for c in cuts),flush=True)
if __name__=="__main__":
    data(47,8,'.',range(3,19))
    if len(sys.argv)>1:data(40,8,'forty',range(3,19))
    data(47,9,'nine',list(map(int,sys.argv[1:])))
