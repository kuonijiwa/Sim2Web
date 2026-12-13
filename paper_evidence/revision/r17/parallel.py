from bench import *
import concurrent.futures, threading, http.client, socket, statistics, math
def worker(n,trial):
    record=json.loads((OUT/'web/A_LAN_1.result.json').read_text())
    files={p:(TEMP/'concurrent'/p.lstrip('/')).stat().st_size for p in record['firstFiles']}
    assert any('/sections/' in p for p in files) and any(p.endswith('.js') for p in files)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    addr=f'127.0.0.1:{port}'
    command=[TEMP/'caddy/caddy.exe','file-server','--root',TEMP/'concurrent','--listen',addr]
    server=subprocess.Popen(command,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                with socket.create_connection(('127.0.0.1',port),.5):break
            except OSError:time.sleep(.1)
        proc=psutil.Process(server.pid)
        def cpu():return sum(proc.cpu_times()[:2])
        dest=OUT/'parallel'/f'{n}_{trial}.result.json'
        if n==5:
            subprocess.run(['node',OUT/'five.mjs','http://'+addr+record['path'],dest],check=True)
            return
        barrier=threading.Barrier(n+1,timeout=60)
        def visit(i):
            conn=http.client.HTTPConnection('127.0.0.1',port,timeout=60)
            barrier.wait()
            t=time.perf_counter()
            try:
                for path,sz in files.items():
                    conn.request("GET",path)
                    r=conn.getresponse()
                    if r.status!=200 or len(r.read())!=sz:raise ValueError(path)
                return {'client':i,'ms':1000*(time.perf_counter()-t)}
            except Exception as exc:return dict(client=i,error=str(exc))
            finally:conn.close()
        with concurrent.futures.ThreadPoolExecutor(max_workers=n) as pool:
            futures=[pool.submit(visit,i) for i in range(n)]
            t0=cpu()
            start=time.perf_counter()
            barrier.wait()
            values=[f.result() for f in futures]
            dt=time.perf_counter()-start
            used=cpu()-t0
        times=sorted(v['ms'] for v in values if 'ms' in v)
        save(dest,dict(command=command,server='Caddy 2.10.2',clients=values,files=files,
            median_ms=statistics.median(times) if times else None,p95_ms=times[math.ceil(.95*len(times))-1] if times else None,
            failures=n-len(times),seconds=dt,cpu_seconds=used,cpu_percent_one_core=100*used/dt,server_peak=proc.memory_info().peak_wset))
    finally:
        if server.poll() is None:server.terminate()
        server.wait()
if __name__=="__main__":
    if len(sys.argv)>1:worker(*map(int,sys.argv[1:]))
    else:
        for i in range(1,4):
            for n in (1,10,20,50,5):run(f'parallel/{n}_{i}',[sys.executable,__file__,str(n),str(i)])
