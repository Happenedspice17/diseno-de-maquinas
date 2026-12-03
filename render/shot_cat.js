const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT='/home/claude';
const TYPES={'.html':'text/html','.js':'text/javascript','.stl':'application/octet-stream','.json':'application/json'};
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const out={};
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w||1600,height:j.h||1200}});
await p.route('http://cat.local/**',route=>{const u=new URL(route.request().url());const f=path.join(ROOT,decodeURIComponent(u.pathname));
 if(!f.startsWith(ROOT)||!fs.existsSync(f)) return route.fulfill({status:404,body:'nf'});
 route.fulfill({status:200,body:fs.readFileSync(f),headers:{'content-type':TYPES[path.extname(f)]||'application/octet-stream'}});});
await p.goto('http://cat.local/render/cat.html?'+Math.random()+'#'+encodeURIComponent(JSON.stringify(j)));
await p.waitForFunction('window.DONE===true',{timeout:300000});
const c=await p.$('canvas');await c.screenshot({path:j.out,omitBackground:true});out[j.name]=await p.evaluate('window.PROJ');await p.close();console.log(j.out);}
fs.writeFileSync(process.argv[3],JSON.stringify(out));await b.close();})();
