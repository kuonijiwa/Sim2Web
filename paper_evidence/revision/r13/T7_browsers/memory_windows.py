"""Sample ONLY the benchmark's descendant browser processes (shared resident pages can count twice)."""
import ctypes as c
from ctypes import wintypes as w
import json,sys,threading,time
class Entry(c.Structure):
    _fields_=[("size",w.DWORD),("use",w.DWORD),("pid",w.DWORD),("heap",c.c_size_t),("module",w.DWORD),("threads",w.DWORD),("parent",w.DWORD),("priority",w.LONG),("flags",w.DWORD),("exe",w.WCHAR*260)]
class Memory(c.Structure):
    _fields_=[("size",w.DWORD),("faults",w.DWORD)]+[(name,c.c_size_t) for name in ("peak_ws","ws","peak_pool","pool","peak_other","other","commit","peak_commit","private")]
kernel=c.windll.kernel32
kernel.CreateToolhelp32Snapshot.restype=w.HANDLE
kernel.OpenProcess.restype=w.HANDLE
kernel.CloseHandle.argtypes=[w.HANDLE]
kernel.Process32FirstW.argtypes=kernel.Process32NextW.argtypes=[w.HANDLE,c.POINTER(Entry)]
c.windll.psapi.GetProcessMemoryInfo.argtypes=[w.HANDLE,c.POINTER(Memory),w.DWORD]
def tree(root):
    snap=kernel.CreateToolhelp32Snapshot(2,0)
    mapping={}
    e=Entry();e.size=c.sizeof(e)
    ok=kernel.Process32FirstW(snap,c.byref(e))
    while ok:
        mapping[e.pid]=(e.parent,e.exe.lower())
        ok=kernel.Process32NextW(snap,c.byref(e))
    kernel.CloseHandle(snap)
    def belongs(pid):
        seen=set()
        while pid in mapping and pid not in seen:
            if pid==root:return True
            seen.add(pid);pid=mapping[pid][0]
        return False
    return [pid for pid,(_,name) in mapping.items() if name in ("chrome.exe","msedge.exe","firefox.exe","plugin-container.exe","crashpad_handler.exe") and belongs(pid)]
done=threading.Event()
def stop():
    sys.stdin.buffer.read();done.set()
threading.Thread(target=stop,daemon=True).start()
root=int(sys.argv[1]);max_ws=max_private=most=samples=failed=0
while not done.is_set():
    ids=tree(root);ws=private=0
    for pid in ids:
        h=kernel.OpenProcess(0x0410,False,pid)
        if not h:failed+=1;continue
        m=Memory();m.size=c.sizeof(m)
        if c.windll.psapi.GetProcessMemoryInfo(h,c.byref(m),m.size):
            ws+=m.ws;private+=m.private
        else:failed+=1
        kernel.CloseHandle(h)
    max_ws=max(max_ws,ws);max_private=max(max_private,private);most=max(most,len(ids));samples+=1
    done.wait(.2)
print(json.dumps(dict(sampled_peak_sum_working_sets_bytes=max_ws,sampled_peak_sum_private_bytes=max_private,max_processes=most,samples=samples,unreadable_process_samples=failed,min_interval_s=.2)))
