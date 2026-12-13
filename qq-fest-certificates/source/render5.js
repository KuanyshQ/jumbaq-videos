// usage: node render5.js BGPREFIX OUTDIR(optional for final)
const fs=require('fs');const {chromium}=require('playwright');
const logo=fs.readFileSync('logo_inner.svg','utf8'), tpl=fs.readFileSync('cert5.html','utf8');
const pre=process.argv[2]||'r/full_', D=process.argv[3];
const names={1:'I-oryn',2:'II-oryn',3:'III-oryn'};
(async()=>{const b=await chromium.launch();
for(const n of [1,2,3]){ if(!fs.existsSync(`${pre}${n}.png`)) continue;
  fs.writeFileSync(`c5_${n}.html`,tpl.replace('%%LOGO%%',logo).replace('%%BG%%',`${pre}${n}.png`));
  const p=await b.newPage({viewport:{width:1123,height:794},deviceScaleFactor:3508/1123});
  await p.goto('file://'+process.cwd()+`/c5_${n}.html`); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
  await p.screenshot({path:`o5_${n}.png`});
  if(D){ fs.copyFileSync(`o5_${n}.png`,`${D}/QQ_FEST_sertifikat_${names[n]}.png`);
    await p.pdf({path:`${D}/QQ_FEST_sertifikat_${names[n]}.pdf`,width:'297mm',height:'210mm',printBackground:true,margin:{top:0,bottom:0,left:0,right:0},pageRanges:'1',scale:297/(1123*25.4/96)});}
  await p.close();}
await b.close()})();
