import fs from 'node:fs';
import {chromium} from 'playwright-core';
import {launchOptions} from '../../../benchmark/web_slicing/serve.mjs';
const [url,dest]=process.argv.slice(2);
const browsers=[];
try {
  for(let i=0;i<5;i++)browsers.push(await chromium.launch({...launchOptions,headless:true}));
  const pages=await Promise.all(browsers.map(b=>b.newPage({viewport:{width:1600,height:900}})));
  const results=await Promise.all(pages.map(async p=>{
    try{
      await p.goto(url,{timeout:90000});
      await p.waitForFunction(()=>window.__SIM2WEB__?.summary()?.events?.firstRender,null,{timeout:90000});
      return await p.evaluate(()=>({ms:window.__SIM2WEB__.summary().events.firstRender,requests:performance.getEntriesByType('resource').map(r=>r.name)}));
    }catch(e){return {error:String(e)};}
  }));
  fs.writeFileSync(dest,JSON.stringify(results,null,2));
}finally{await Promise.all(browsers.map(b=>b.close()));}
