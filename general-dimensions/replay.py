"""Run in a freshly unpacked copy. No network and no optional packages."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")

base=Path(__file__).resolve().parent
def verify():
    for row in (base/'SHA256SUMS').read_text().splitlines():
        expected,name=row.split('  ',1)
        if hashlib.sha256((base/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(name)
def step(script,target,*args):
    print('Checking',script,flush=True)
    res=run([sys.executable,'-B',script,*args],capture_output=True,cwd=base)
    if res.returncode:
        sys.stderr.buffer.write(res.stderr)
        raise RuntimeError(script)
    if res.stdout!=(base/target).read_bytes():raise ValueError(target)
    return res.stdout
if __name__=='__main__':
    verify()
    with TemporaryDirectory()as d:
        a=Path(d)/'sieve.txt'
        b=Path(d)/'certs.jsonl'
        step('constants.py','constants.txt')
        a.write_bytes(step('sieve.py','sieve.txt'))
        b.write_bytes(step('witnesses.py','certs.jsonl',a))
        step('crosscheck.py','labelled.txt',a,b)
    print('All reference outputs reproduced.')
