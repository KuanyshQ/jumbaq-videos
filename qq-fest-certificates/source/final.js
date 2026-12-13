const fs=require('fs');const {chromium}=require('playwright');const D=process.argv[2];
(async()=>{const b=await chromium.launch();
for(const [n,name] of [[1,'I-oryn'],[2,'II-oryn'],[3,'III-oryn']]){
  const p=await b.newPage({viewport:{width:1123,height:794}});
  await p.goto('file://'+process.cwd()+`/cert_${n}.html`);await p.waitForSelector('body[data-ready]');
  await p.pdf({path:`${D}/QQ_FEST_sertifikat_${name}.pdf`,width:'297mm',height:'210mm',printBackground:true,margin:{top:0,bottom:0,left:0,right:0},pageRanges:'1',preferCSSPageSize:false,scale:297/(1123*25.4/96)});
  fs.copyFileSync(`out_${n}.png`,`${D}/QQ_FEST_sertifikat_${name}.png`);
  await p.close();}
await b.close()})();
