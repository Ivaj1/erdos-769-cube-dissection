"""Recheck all archived records without repeating expensive enumeration."""
from pathlib import Path
from hashlib import sha256
import subprocess,sys,tempfile,tarfile,shutil,os
os.chdir(Path(__file__).resolve().parent)
subprocess.run(["sha256sum","--quiet","-c","SHA256SUMS"],check=True)
subprocess.run([sys.executable,"inputs.py"],check=True)
with tempfile.TemporaryDirectory(prefix="verification-",dir=".") as wd:
    p=Path(wd)
    base=Path("reference")
    for pat in ("*.py","*.txt"):
        for a in Path(".").glob(pat):shutil.copyfile(a,p/a.name)
    for a in base.glob("*.log"):shutil.copyfile(a,p/a.name)
    with tarfile.open(base/"streams.tar.xz","r:xz") as t:
        for entry in t:
            assert entry.isfile() and '/' not in entry.name and entry.name not in {'.','..'}
            with t.extractfile(entry) as fi:(p/entry.name).write_bytes(fi.read())
    subprocess.run([sys.executable,"ledger.py"],cwd=p,check=True)
    data=(p/"trace.tsv").read_bytes()
    assert data==(base/"trace.tsv").read_bytes()
    assert sha256(data).hexdigest()==Path("Replay.sha256").read_text().split()[0]
    print("All recorded streams and the coverage ledger match.")
