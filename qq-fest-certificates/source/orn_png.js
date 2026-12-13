const fs=require('fs');const {chromium}=require('playwright');
const lib=fs.readFileSync('lib.js','utf8');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1024,height:1024}});
await p.setContent(`<html><body style="margin:0;background:#000"><svg id="s" width="1024" height="1024" viewBox="-130 -130 260 260"></svg><script>${lib}
document.getElementById('s').innerHTML='<g fill="#fff">'+rosette(150)+'</g><circle r="118" fill="none" stroke="#fff" stroke-width="5"/><circle r="104" fill="none" stroke="#fff" stroke-width="2"/>';</script></body></html>`);
await p.screenshot({path:'r/orn.png'});await b.close()})();
