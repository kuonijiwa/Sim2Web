// Run from the repository root. Arguments: site, output directory, optional azimuth, elevation, scale, height.
import {chromium} from 'playwright-core';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
import {staticServer} from '../../../benchmark/web_slicing/serve.mjs';
const [site,output,az='166',el='31',scale='102',h='1097']=process.argv.slice(2);
const old=JSON.parse(await fs.readFile('paper_evidence/web_slicing_figures_stages/r11/print_check.json','utf8')).figures['3'].panels.window;
const camera=[...old.camera],focal=camera.slice(3,6);
const distance=Math.hypot(...camera.slice(0,3).map((x,i)=>x-focal[i]));
const [a,e]=[az,el].map(x=>Number(x)*Math.PI/180);
if(+az!==211||+el!==31){
  const sight=[Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)];
  camera.splice(0,3,...sight.map((x,i)=>focal[i]+x*distance));
  camera.splice(6,3,-Math.sin(e)*Math.cos(a),-Math.sin(e)*Math.sin(a),Math.cos(e));
}
camera[9]=+scale;
const state={...old.settings,cam:camera.join(',')};
const viewport={width:1950,height:+h},deviceScaleFactor=2;
const server=await staticServer(site,{gzip:false});
const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless:true,args:['--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
try {
  const page=await browser.newPage({viewport,deviceScaleFactor});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  await page.goto(server.url+'/index.html?prefetch=0#'+new URLSearchParams(state));
  await page.waitForFunction(()=>window.__SIM2WEB__?.summary().events.firstRender,null,{timeout:120000});
  const cdp=await page.context().newCDPSession(page);
  // Read the live VTK scene from the viewer's own API closure. No response or script substitution.
  const fn=(await cdp.send('Runtime.evaluate',{expression:'window.__SIM2WEB__.resetCamera'})).result;
  const props=async value=>cdp.send('Runtime.getProperties',{objectId:value.objectId,ownProperties:true});
  const scopes=(await props(fn)).internalProperties.find(p=>p.name==='[[Scopes]]').value;
  let scene;
  for(const {value} of (await props(scopes)).result){
    if(!value?.objectId||!value.description.startsWith('Closure'))continue;
    const vars=(await props(value)).result;
    const found=vars.find(p=>p.value?.objectId&&p.value.type==='object'&&p.name===fn.description.match(/=>\s*([\w$]+)\.resetCamera/)[1]);
    if(found){scene=found.value;break;}
  }
  assert(scene,fn.description);
  async function live(setLight=false) {
    const {result,exceptionDetails}=await cdp.send('Runtime.callFunctionOn',{objectId:scene.objectId,
      functionDeclaration:`function(disable) {
        const lighting={};
        for(const [name,{actor}] of this.actors){
          if(!actor.getVisibility())continue;
          const prop=actor.getProperty();
          if(disable)prop.setLighting(false);
          lighting[name]=prop.getLighting();
        }
        if(disable)this.render();
        return {lighting,camera:this.getCamera(),parallel:this.renderer.getActiveCamera().getParallelProjection(),
           marker:this.marker.actor.getVisibility(),center:this.marker.source.getCenter()};
      }`,arguments:[{value:setLight}],returnByValue:true});
    assert(!exceptionDetails,JSON.stringify(exceptionDetails));return result.value;
  }
  const before=await live(true);
  const scope=page.getByLabel('Search in');
  await scope.selectOption({label:'All visible objects'});
  const rec={browser:browser.version(),viewport,deviceScaleFactor,angles:[+az,+el,0],state,before,
    stages:await page.evaluate(()=>window.__SIM2WEB__.stages()),errors};
  for(const mode of ['min','max']){
    await page.getByRole('button',{name:'Locate '+mode+'imum',exact:true}).click();
    await page.mouse.move(1,1);
    await page.locator('.location-ring').waitFor({state:'visible',timeout:5000});
    await page.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));});
    const view=await live();
    const dom=await page.evaluate(()=>{
      const q=s=>document.querySelector(s),box=s=>q(s).getBoundingClientRect().toJSON();
      return {actors:window.__SIM2WEB__.describeActors(),color:window.__SIM2WEB__.activeColoring(),
        stage:q('.panel section:first-of-type select').selectedOptions[0].textContent,
        scaleAll:q('.panel section:first-of-type input[type=checkbox]').checked,
        panel:q('.panel').innerText,probe:q('.probe').innerText,active:q('.probe .active').innerText,
        scope:q('[aria-label="Search in"]').selectedOptions[0].textContent,
        legend:q('.legend').innerText,ticks:[...document.querySelectorAll('.legend .tick')].map(n=>n.textContent),
        panelHeight:[q('.panel .body').clientHeight,q('.panel .body').scrollHeight,q('.panel .body').scrollTop],
        probeBox:box('.probe'),legendBox:box('.legend'),ring:box('.location-ring')};
    });
    assert(view.marker && view.parallel && Object.values(view.lighting).every(x=>x===false));
    assert.equal(dom.scope,'All visible objects');
    assert.equal(dom.color.name,'Stress_Min_Principal');
    assert.equal(dom.color.colormap,'turbo');
    assert.equal(dom.color.bands,8);
    assert.deepEqual(Object.keys(dom.actors).sort(),['layer:excavation','section']);
    assert.deepEqual(rec.stages,['I-1','I-3','II-2','III-3','IV-2']);
    assert.equal(dom.stage,'5. IV-2');
    assert(!dom.scaleAll && dom.panel.includes('X = 38.0 m') && dom.legend.includes('P5–P95'));
    assert(dom.panelHeight[0]===dom.panelHeight[1] && dom.panelHeight[2]===0, JSON.stringify(dom.panelHeight));
    assert(dom.probeBox.top>=0 && dom.legendBox.bottom<=viewport.height && dom.probeBox.bottom<=dom.legendBox.top);
    assert(dom.ring.width>0 && dom.ring.height>0);
    rec[mode]={view,...dom};
    console.log(mode,dom.active,dom.panelHeight,dom.ticks,view.center);
    await page.screenshot({path:path.join(output,'r20_fig2_locate_'+mode+'.png'),type:'png'});
  }
  assert.deepEqual(errors,[]);
  await fs.writeFile(path.join(output,'capture.json'),JSON.stringify(rec,null,2)+'\n');
}finally{await browser.close();server.close();}
