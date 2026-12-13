"""Stage only the immutable archive and verify each staged blob, including LFS objects."""
from bench import *
items=json.loads((OUT/'archive_inventory.json').read_text())
paths={}
for folder,name,commit,size,sha256 in items:
    file=OUT.parent/folder/name
    assert file.stat().st_size==size and sha(file)==sha256
    key=file.relative_to(ROOT).as_posix()
    assert file.suffix.lower() not in ['.pyc','.odb','.npz','.vtu','.vtp','.whl','.exe']
    paths[key]=sha256
prefix=['git','-c','core.autocrlf=false','--literal-pathspecs']
subprocess.run(prefix+['add','-f','--pathspec-from-file=-','--pathspec-file-nul'],input=b'\0'.join(p.encode() for p in paths),check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
lfs=0
for name,digest in paths.items():
    proc.stdin.write((':'+name+'\n').encode())
    proc.stdin.flush()
    size=int(proc.stdout.readline().split()[-1])
    raw=proc.stdout.read(size)
    proc.stdout.read(1)
    if raw.startswith(b'version https://git-lfs.github.com/spec/'):
        lfs+=1
        assert ('sha256:'+digest).encode() in raw
    else:assert hashlib.sha256(raw).hexdigest()==digest,name
proc.stdin.close()
assert proc.wait()==0
save(OUT/'archive_check.json',dict(files=len(paths),lfs=lfs,mismatches=0))
