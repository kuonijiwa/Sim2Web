// Each trial launches a new browser/profile. Capture exactly the same initial camera before the sweep.
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import http from 'node:http'
import os from 'node:os'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {chromium,firefox} from 'playwright-core'
const here=path.dirname(fileURLToPath(import.meta.url)), [key,engine,exe,site,mode='benchmark']=process.argv.slice(2)
const mime={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json'}
const server=http.createServer((req,res)=>{
 const file=path.resolve(site,'.'+new URL(req.url,'http://localhost').pathname)
 if(!file.startsWith(path.resolve(site)+path.sep)||!fs.existsSync(file)){res.writeHead(404);res.end();return}
 res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream','Cache-Control':'no-store'})
 fs.createReadStream(file).pipe(res)
})
await new Promise(r=>server.listen(0,'127.0.0.1',r))
const results=[]
const output=mode==='legend'?path.resolve(here,'../T10_extrema'):mode==='scale'?path.resolve(here,'../T9_scale'):here
fs.mkdirSync(output,{recursive:true})
const index=JSON.parse(fs.readFileSync(path.join(site,'model_cache/index.json')))
for(let run=1;run<=(mode==='benchmark'?3:1);run++){
 const sampleCpu=()=>os.cpus().map(c=>c.times).reduce((a,t)=>({idle:a.idle+t.idle,total:a.total+Object.values(t).reduce((s,v)=>s+v,0)}),{idle:0,total:0})
 const cpu0=sampleCpu();await new Promise(r=>setTimeout(r,500));const cpu1=sampleCpu()
 let browser
 let monitor, memoryResult
 if(process.platform==='win32' && mode!=='legend'){
   const python=process.env.R13_PYTHON || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
   monitor=spawn(python,['-S',path.join(here,'memory_windows.py'),String(process.pid)],{windowsHide:true})
   const chunks=[]
   monitor.stdout.on('data',c=>chunks.push(c))
   memoryResult=new Promise(resolve=>monitor.on('close',code=>{
     try{resolve(code===0?JSON.parse(Buffer.concat(chunks).toString()):{exit_code:code})}
     catch(e){resolve({error:String(e)})}
   }))
 }
 const record={run,engine,key,errors:[],host_free_memory_bytes_before:os.freemem(),host_cpu_busy_percent_before:100*(1-(cpu1.idle-cpu0.idle)/Math.max(1,cpu1.total-cpu0.total))},start=Date.now()
 try{
  const gecko=engine==='Firefox'
  browser=await (gecko?firefox:chromium).launch({headless:true,executablePath:exe,...(gecko?{firefoxUserPrefs:{'webgl.disabled':false,'webgl.force-enabled':true}}:{args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-precise-memory-info']})})
  record.version=browser.version()
  const page=await browser.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1})
  page.on('pageerror',e=>record.errors.push(String(e)))
  await page.goto('http://127.0.0.1:'+server.address().port+'/index.html?prefetch=0'+(mode==='legend'?'#range=p5_p95':''))
  await page.waitForFunction(()=>window.__SIM2WEB__?.summary()?.events?.firstRender,null,{timeout:90000})
  await page.evaluate(()=>document.fonts.ready)
  record.initial_actors=await page.evaluate(()=>window.__SIM2WEB__.describeActors())
  record.canvas=await page.locator('canvas').first().boundingBox()
  record.expected_field=index.viewer.default_field
  record.expected_association=index.fields[record.expected_field].association
  record.initial_field_matches=Object.values(record.initial_actors).every(a=>!a.scalarVisibility||(a.array===record.expected_field&&a.association===record.expected_association&&a.arrayFound))
  record.first_ms=await page.evaluate(()=>window.__SIM2WEB__.summary().events.firstRender)
  const settle=()=>page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
  await settle()
  if(run===1 && mode==='benchmark') await page.screenshot({path:path.join(output,key+'_'+engine+'_initial.png')})
  if(mode==='legend'){
   for (const y of [.5,.45,.55,.4,.6,.35,.65]){
    for(const x of [.5,.45,.55,.4,.6,.35,.65]){
     const pick=await page.evaluate(([a,b])=>window.__SIM2WEB__.pickAt(a,b),[x,y])
     if(pick){record.pick=pick;break}
    }
    if(record.pick)break
   }
   await settle()
   record.legend=await page.locator('.legend').first().innerText()
   await page.screenshot({path:path.join(output,'percentiles_probe.png')})
   record.field=index.viewer.default_field
   record.indexed_stage_range=index.stages[0].fields[record.field]
   await page.goto('about:blank')
   await page.goto('http://127.0.0.1:'+server.address().port+'/index.html?prefetch=0#range=full')
   await page.waitForFunction(()=>window.__SIM2WEB__?.summary()?.events?.firstRender,null,{timeout:90000})
   await settle()
   record.full_legend=await page.locator('.legend').first().innerText()
   await page.screenshot({path:path.join(output,'full_range.png')})
   break
  }
  record.switches=[]
  await page.evaluate(()=>{window._r13heap=0;window._r13sample=setInterval(()=>{window._r13heap=Math.max(window._r13heap,performance.memory?.usedJSHeapSize||0)},50)})
  for(const [axis,entries] of Object.entries(index.stages[0].sections)){
    const selected=[...new Set([0,Math.floor(entries.length/2),entries.length-1])].filter(i=>i>=0&&i<entries.length)
    for(const k of selected){
      const result=await page.evaluate(([a,i])=>window.__SIM2WEB__.setSection(a,i),[axis,k])
      record.switches.push({axis,k,ms:result.ms,cached:result.cached})
    }
  }
  record.sampled_peak_js_heap_bytes=await page.evaluate(()=>{clearInterval(window._r13sample);return window._r13heap||null})
 }catch(e){record.error=String(e)}
 finally{
  if(monitor){monitor.stdin.end();record.process_memory=await memoryResult}
  if(browser) await browser.close()
  record.wall_seconds=(Date.now()-start)/1000
  results.push(record);fs.writeFileSync(path.join(output,key+'_'+engine+'.json'),JSON.stringify(results,null,2))
 }
}
server.close()
if(results.some(r=>r.error))process.exitCode=1
