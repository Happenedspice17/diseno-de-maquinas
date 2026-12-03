const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1600,height:1300}});
for(const j of jobs){await p.goto('http://localhost:8765/render/index.html?'+Math.random()+'#'+encodeURIComponent(JSON.stringify(j)));
await p.waitForFunction('window.DONE===true',{timeout:120000});
const c=await p.$('canvas');await c.screenshot({path:j.out});console.log(j.out);}
await b.close();})();
