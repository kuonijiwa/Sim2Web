// Record completed HTTP transfers, using CDP's monotonic clock converted to epoch ms.
export function traffic(cdp) {
  const requests=new Map(), finished=[];
  let offset;
  cdp.on('Network.requestWillBeSent',e=>{
    if(!e.request.url.startsWith('http'))return;
    offset ??= 1000*(e.wallTime-e.timestamp);
    const url=new URL(e.request.url);
    requests.set(e.requestId,{path:url.pathname,host:url.hostname,start:1000*e.timestamp+offset});
  });
  cdp.on('Network.responseReceived',e=>{
    const r=requests.get(e.requestId);
    if(r) Object.assign(r,{status:e.response.status,diskCache:e.response.fromDiskCache});
  });
  cdp.on('Network.loadingFinished',e=>{
    const r=requests.get(e.requestId);
    if(r) finished.push({...r,end:e.timestamp*1000+offset,encoded:e.encodedDataLength});
  });
  return (origin,ms)=>{
    const rows=finished.map(r=>({...r,start:r.start-origin,end:r.end-origin}));
    const atFrame=rows.filter(r=>r.end<=ms);
    return {origin,ms,encodedBytes:atFrame.reduce((s,r)=>s+r.encoded,0),rows,
       spanning:rows.filter(r=>r.start<=ms&&r.end>ms).map(r=>r.path)};
  };
}
