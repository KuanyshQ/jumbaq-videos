const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:1200}});
await p.goto('file://'+process.cwd()+'/flagtex.html');await p.waitForTimeout(300);await p.screenshot({path:'r/flag_tex.png'});await b.close()})();
