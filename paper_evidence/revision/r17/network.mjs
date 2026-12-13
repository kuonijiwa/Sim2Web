import fs from 'node:fs';
import path from 'node:path';
import {chromium,firefox} from 'playwright-core';
import {staticServer,launchOptions} from '../../../benchmark/web_slicing/serve.mjs';
import {configureNetwork} from '../../../benchmark/web_slicing/instrument.mjs';
const [root,k,mode,trial,output]=process.argv.slice(2);
const old=mode==='before';
const site=(old||mode.startsWith('r16'))?'F:/sim2web_r16_measurements/'+k+'/site':path.join(root,k,'site');
const config=JSON.parse(fs.readFileSync('F:/sim2web_r14_measurements/web_slicing/data_'+k+'/case.json'));
const result={k,mode,trial,errors:[],requests:[],switches:[],retry:[]};
const ui=['Chrome','Edge','Firefox'].includes(mode);
const gecko=mode==='Firefox';
const server=await staticServer(site,{overlays:ui?{}:wSectionBounds(site)});
const browser=mode==="Edge"?await launchEdge():await (gecko?firefox:chromium).launch(gecko?{headless:true,executablePath:'C:/swv_run_20261121/playwright_browsers/firefox-1466/firefox/firefox.exe',firefoxUserPrefs:{'webgl.disabled':false,'webgl.force-enabled':true}}:
 {...launchOptions,headless:ui||old});
result.browser=browser.version();
try {
  const page=await browser.newPage({viewport:{width:1600,height:900}});
  page.on('pageerror',e=>result.errors.push(e.message));
  page.on('requestfailed',r=>result.errors.push(r.failure()?.errorText));
  page.on('response',r=>result.requests.push([new URL(r.url()).pathname,r.status()]));
  let stats;
  if (!ui) {
    const cdp=await page.context().newCDPSession(page);
    stats=await configureNetwork(page,cdp,mode.endsWith('LAN')?'LAN':'4G',false);
    if(old) {
      await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:50,downloadThroughput:2500000,uploadThroughput:625000,packetLoss:1});
      result.cdpPacketLossAccepted=true;
    }
    if(mode==='jitter') {
      result.latencies=[];
      let seed=Number(trial)*92821;
      await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:30,downloadThroughput:2500000,uploadThroughput:625000});
      await page.route('**/*',async route=>{
        seed=(seed*16807)%2147483647;
        const latency=30+Math.floor(seed/2147483647*41);
        result.latencies.push(latency);
        await new Promise(resolve=>setTimeout(resolve,latency-30));
        await route.continue();
      });
    }
    if(old||mode==='interrupt'){
      await page.route('**/sections/*.vtp',async route=>{
        result.abort=route.request().url();
        await route.abort('connectionreset');
      },{times:1});
      await page.addInitScript(()=>{
        window.retryLog=[];
        new MutationObserver(()=>{
          const s=document.querySelector('.status')?.innerText;
          if(s&&window.retryLog.at(-1)!==s)window.retryLog.push(s);
        }).observe(document,{childList:true,subtree:true,characterData:true});
      });
    }
  }
  const layers=[...config.layers.map(x=>x+':0:1'),'r6_camera_bounds:1:0'];
  const q=new URLSearchParams({field:'TotalDisplacement',axis:'x',pos:String(config.positions[config.first_index]),section:'1',parallel:'1',range:'full',layers:layers.join(','),cam:config.camera.join(',')});
  result.path='/index.html?prefetch=0#'+(ui?'range=p5_p95&section=1':q);
  await page.goto(server.url+result.path);
  await page.waitForFunction(()=>window.__SIM2WEB__?.summary()?.events?.firstRender || document.querySelector('.status.error'),null,{timeout:45000});
  result.status=await page.locator('.status').innerText();
  result.retry=await page.evaluate(()=>window.retryLog||[]);
  const first=await page.evaluate(()=>({ms:window.__SIM2WEB__?.summary()?.events?.firstRender,origin:performance.timeOrigin}));
  result.first=first.ms;
  if(!first.ms) throw Error(result.status);
  result.firstFiles=result.requests.filter(r=>r[1]===200).map(r=>r[0]);
  if(ui) {
    for(const [field,scope,which] of [['Stress_Min_Principal','','minimum'],['TotalDisplacement','section','maximum']]){
      await page.evaluate(f=>window.__SIM2WEB__.setField(f),field);
      await page.locator('[aria-label="Search in"]').selectOption(scope);
      await page.getByRole('button',{name:'Locate '+which}).click();
      await page.waitForTimeout(350);
      result[which]=await page.locator('.probe').innerText();
      result[which+'Marker']=await page.locator('.location-ring').isVisible();
      result[which+'Fits']=await page.locator('.probe').evaluate(e=>e.scrollWidth<=e.clientWidth && [...e.querySelectorAll('td')].every(t=>t.scrollWidth<=t.clientWidth));
      await page.screenshot({path:output+'_'+which+'.png'});
    }
  } else {
    result.bytes=stats.upTo(first.origin+first.ms);
    if(k==='A' && mode==='LAN' && trial==='1') {
      const overlays=wSectionBounds(site);
      for(const resource of result.firstFiles) {
        const dest=path.join(root,'concurrent',resource.slice(1));
        fs.mkdirSync(path.dirname(dest),{recursive:true});
        fs.writeFileSync(dest,overlays[resource]??fs.readFileSync(path.join(site,resource.slice(1))));
      }
    }
    const idx=JSON.parse(fs.readFileSync(path.join(site,'model_cache/index.json'))).stages[0].sections.x;
    const targets=config.positions.map(v=>idx.findIndex(r=>Math.abs(r.value-v)<.001)).filter((v,i)=>i!==config.first_index&&v>=0);
    for(let i=0;targets.length<10&&i<idx.length;i++)if(!targets.includes(i)&&idx[i].value!==config.positions[config.first_index])targets.push(i);
    for(const j of targets.slice(0,10)){
      const r=await page.evaluate(i=>window.__SIM2WEB__.setSection('x',i),j);
      if(!r||r.value!==idx[j].value)throw Error('wrong section');
      result.switches.push(r);
    }
  }
  result.ok=ui||result.switches.length===10;
} catch(e){result.failure=String(e);result.ok=false;}
finally{fs.writeFileSync(output+'.result.json',JSON.stringify(result,null,2));await browser.close();server.close();}
if(!result.ok&&!old)process.exitCode=1;

function wSectionBounds(root) {
  // Keep all prescribed depths in the stock viewer's startup clipping range.
  const indexRoute = '/model_cache/index.json';
  const boundsRoute = '/model_cache/r6_camera_bounds.vtp';
  const rawIndex = fs.readFileSync(path.join(root, indexRoute.slice(1)), 'utf8');
  const index = JSON.parse(rawIndex);
  const [xmin, xmax] = [config.positions[0] - 1, config.positions.at(-1) + 1];
  const [, , , , y, z, , , , radius] = config.camera;
  const points = [xmin,y-radius,z-radius,xmax,y+radius,z+radius,xmin,y+radius,z-radius].join(' ');
  const vtp = `<VTKFile type="PolyData" version="0.1" byte_order="LittleEndian">
    <PolyData><Piece NumberOfPoints="3" NumberOfVerts="0" NumberOfLines="0" NumberOfStrips="0" NumberOfPolys="1">
    <Points><DataArray type="Float64" NumberOfComponents="3" format="ascii">${points}</DataArray></Points>
    <Polys><DataArray type="Int32" Name="connectivity" format="ascii">0 1 2</DataArray>
    <DataArray type="Int32" Name="offsets" format="ascii">3</DataArray></Polys>
    </Piece></PolyData></VTKFile>`;
  index.stages[0].layers.push({id:'r6_camera_bounds',label:'Benchmark camera bounds',role:'supplementary',
    kind:'exterior',file:boundsRoute.slice(1),bytes:Buffer.byteLength(vtp),points:3,cells:1});
  return {[indexRoute]:JSON.stringify(index,null,2)+'\n',[boundsRoute]:vtp};
}

async function launchEdge(){
  // Use a fresh, non-default profile and an ephemeral loopback CDP endpoint.
  const {spawn}=await import('node:child_process');
  const reuse=process.env.R17_EDGE_PROFILE;
  if(reuse&&!/^edge-profile-[a-z0-9]+$/i.test(reuse))throw Error('Expected scratch profile');
  const dir=reuse?path.join(root,reuse):fs.mkdtempSync(path.join(root,'edge-profile-'));
  const child=reuse?null:spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    ['--headless=new','--user-data-dir='+dir,'--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',
    '--no-first-run','--no-default-browser-check','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','about:blank'],
    {windowsHide:true,stdio:'inherit'});
  try {
    for(let i=0;i<150;i++) {
      await new Promise(r=>setTimeout(r,100));
      if (child?.exitCode)throw Error('Edge exited '+child.exitCode);
      const file=path.join(dir,'DevToolsActivePort');
      if(!fs.existsSync(file))continue;
      const port=Number(fs.readFileSync(file,'utf8').split('\n')[0]);
      if(!port)continue;
      const instance=await chromium.connectOverCDP('http://127.0.0.1:'+port);
      return {version:()=>instance.version(),newPage:opts=>instance.newPage(opts),
        async close(){await (await instance.newBrowserCDPSession()).send('Browser.close').catch(()=>{});await instance.close();}};
    }
    throw Error('Edge startup timeout');
  }catch(e){child?.kill();throw e;}
}
