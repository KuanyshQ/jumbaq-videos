const fs=require('fs');const {chromium}=require('playwright');
const D=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const [n,name] of [[1,'I-oryn'],[2,'II-oryn'],[3,'III-oryn']]){
  fs.copyFileSync(`out_${n}.png`,`${D}/QQ_FEST_sertifikat_${name}.png`);
  const img=fs.readFileSync(`out_${n}.png`).toString('base64');
  await p.setContent(`<html><body style="margin:0"><img src="data:image/png;base64,${img}" style="width:297mm;height:210mm;display:block"></body></html>`);
  await p.pdf({path:`${D}/QQ_FEST_sertifikat_${name}.pdf`,width:'297mm',height:'210mm',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});
}
await b.close()})();
