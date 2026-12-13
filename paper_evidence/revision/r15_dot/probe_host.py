#!/usr/bin/env python3
"""Capture local capabilities. The qdisc target is a private temporary veth only."""
import datetime, errno, json, os, pathlib, shutil, socket, subprocess

out=pathlib.Path(__file__).parent
def invoke(argv):
    try:
        r=subprocess.run(argv,text=True,capture_output=True,timeout=20)
        result=dict(argv=argv,exit=r.returncode,stdout=r.stdout,stderr=r.stderr)
    except (OSError,subprocess.TimeoutExpired) as e:
        result=dict(argv=argv,exit=None,stderr=str(e))
    with (out/'commands.jsonl').open('a') as f:
        print(json.dumps(result),file=f)
    return result
def probe(fam):
    try:
        with socket.socket(fam) as s:
            if fam==socket.AF_INET: s.bind(('127.0.0.1',0))
        return 'OK'
    except OSError as e:
        return f'{e.errno}: {e.strerror}'

host=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),os=pathlib.Path('/etc/os-release').read_text(),
          kernel=os.uname().release,machine=os.uname().machine,
          available_logical_cpu=len(os.sched_getaffinity(0)),
          processor=next(x.split(':',1)[1].strip() for x in pathlib.Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),
          meminfo=pathlib.Path('/proc/meminfo').read_text().splitlines()[:3],
          permissions=[x for x in pathlib.Path('/proc/self/status').read_text().splitlines() if x.startswith(('Uid:', 'Cap', 'Seccomp'))],
          visible_gpu_devices=list(map(str,pathlib.Path('/dev/dri').glob('*')))+list(map(str,pathlib.Path('/dev').glob('nvidia*'))),
          loopback_socket=probe(socket.AF_INET),unix_socket=probe(socket.AF_UNIX),
          tools={x:shutil.which(x) for x in ('ip','tc','sudo','nginx','node','npm','git','git-lfs','chromium','firefox')})
suffix=str(os.getpid())[-6:]
ns='r15probe'+suffix
v0,v1='r15a'+suffix,'r15b'+suffix
priv=[] if os.geteuid()==0 or not shutil.which('sudo') else ['sudo','-n']
invoke(['id'])
invoke(['sudo','-n','id'])
ns_result=invoke(priv+['ip','netns','add',ns])
veth_result=invoke(priv+['ip','link','add',v0,'type','veth','peer','name',v1])
if veth_result['exit']==0:
    invoke(priv+['tc','qdisc','add','dev',v0,'root','netem','delay','50ms','loss','1%'])
    invoke(priv+['tc','qdisc','replace','dev',v0,'root','tbf','rate','20mbit','burst','32kb','latency','50ms'])
    invoke(priv+['ip','link','del',v0])
else:
    invoke(priv+['tc','qdisc','show'])
    host['qdisc_note']='No private veth; no qdisc installed. Initial preflight tc adds also returned Operation not permitted before reaching any qdisc.'
if ns_result['exit']==0:
    invoke(priv+['ip','netns','del',ns])
(out/'host.json').write_text(json.dumps(host,indent=2)+'\n')
