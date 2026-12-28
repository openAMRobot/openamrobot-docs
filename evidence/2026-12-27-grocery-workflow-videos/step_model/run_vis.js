const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage();p.on('console',m=>console.error(m.text()));p.on('pageerror',e=>console.error(e.message));
await p.goto('http://localhost:8766/vis.html');await p.waitForFunction(()=>window.__res,null,{timeout:900000});
fs.writeFileSync(process.argv[2],JSON.stringify(await p.evaluate(()=>window.__res)));await b.close();})();
