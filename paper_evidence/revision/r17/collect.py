"""Copy tracked evidence from the original commits, preserving Git LFS content."""
import subprocess, hashlib
from pathlib import Path
from bench import OUT,ROOT,save
source=Path("G:/成果/papers/02/SimWebView")
inventory=[]
for rev,folder in [("3e05d03","r13"),("c239d55","r14"),("94885fa","r15_dot"),("a975370","r16")]:
    ref=rev+":paper_evidence/"+folder
    tree=subprocess.check_output(["git","ls-tree","-r","-z",ref]).split(b"\0")
    pipe=subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for item in tree:
        if not item: continue
        meta,name=item.split(b"\t",1)
        name=name.decode("utf8")
        if name.lower().endswith((".vtu",".vtp",".odb",".npz",".exe",".whl",".e")): continue
        target=OUT.parent/folder/name
        pipe.stdin.write(meta.split()[2]+b"\n")
        pipe.stdin.flush()
        n=int(pipe.stdout.readline().split()[-1])
        raw=pipe.stdout.read(n)
        pipe.stdout.read(1)
        if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
            oid=raw.splitlines()[1].decode().split(":")[1]
            for root in [source,ROOT]:
                f=root/".git/lfs/objects"/oid[:2]/oid[2:4]/oid
                if f.exists():
                    raw=f.read_bytes()
                    assert hashlib.sha256(raw).hexdigest()==oid
                    break
            else:
                inventory.append([folder,name,rev,"LFS pointer",oid])
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw)
                continue
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(raw)
        inventory.append([folder,name,rev,len(raw),hashlib.sha256(raw).hexdigest()])
    pipe.stdin.close()
    assert pipe.wait()==0
save(OUT/"archive_inventory.json",inventory)
print(len(inventory),[x[1] for x in inventory if x[3]=="LFS pointer"][:10])
