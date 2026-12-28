"""Extract regular data files into a fresh directory and check logical hashes."""
import tarfile,sys,gzip,re
from hashlib import sha256
from pathlib import Path
if not __debug__:raise RuntimeError('enable assertions')
src,out=map(Path,sys.argv[1:])
out.mkdir()
rows={s:(int(n),h)for s,n,h in (row.split()for row in (src/'trace.tsv').read_text().splitlines())}
assert len(rows)==119
with tarfile.open(src/'streams.tar.xz','r:xz') as tree:
    for file in tree:
        assert file.isfile() and re.fullmatch(r'[A-Za-z0-9-]+(?:\.txt|\.gz)?',file.name)
        n,h=rows.pop(file.name)
        raw=tree.extractfile(file).read()
        b=gzip.decompress(raw) if file.name.endswith('.gz') else raw
        assert b.count(b'\n')==n and sha256(b).hexdigest()==h
        (out/file.name).write_bytes(raw)
assert not rows
