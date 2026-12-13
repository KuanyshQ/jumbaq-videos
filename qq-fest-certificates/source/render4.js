const fs=require('fs');const {chromium}=require('playwright');
const logo=fs.readFileSync('logo_inner.svg','utf8');
const tpl=fs.readFileSync('cert4.html','utf8');
const places={1:'I-ОРЫНМЕН',2:'II-ОРЫНМЕН',3:'III-ОРЫНМЕН'};
const scale=+(process.argv[2]||1)*3508/1123/3.125;
(async()=>{
  const b=await chromium.launch();
  for(const n of (process.argv[3]||'1,2,3').split(',')){
    const html=tpl.replace('%%LOGO%%',logo).replace('%%PLACE%%',places[n]).replace('%%N%%',n);
    fs.writeFileSync(`cert_${n}.html`,html);
    const p=await b.newPage({viewport:{width:1123,height:794},deviceScaleFactor:scale});
    p.on('console',m=>console.log('console',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
    await p.goto('file://'+process.cwd()+`/cert_${n}.html`);
    await p.waitForSelector('body[data-ready]');
    await p.waitForTimeout(300);
    await p.screenshot({path:`out_${n}.png`});
    await p.close();
  }
  await b.close();
})();
