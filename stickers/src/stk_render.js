// node stk_render.js outDir fps loopSec [static_t]
const { chromium } = require('playwright'); const path=require('path'), fs=require('fs');
const [out,fps,loop,st]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
(async()=>{
  const b=await chromium.launch({args:['--allow-file-access-from-files']});
  const ids=await (async()=>{const p=await b.newPage();await p.goto('file://'+path.join(__dirname,'stk/index.html'));const r=await p.evaluate(()=>window.IDS);await p.close();return r})();
  await Promise.all([0,1,2,3].map(async w=>{
    const p=await b.newPage({viewport:{width:512,height:512}});p.on('pageerror',e=>console.error('ERR',e.message));
    await p.goto('file://'+path.join(__dirname,'stk/index.html'));await p.evaluate(()=>window.ready);
    for(let k=w;k<ids.length;k+=4){const id=ids[k];const dir=path.join(out,String(k+1).padStart(2,'0')+'_'+id);fs.mkdirSync(dir,{recursive:true});
      const ts=st!==undefined?[+st]:Array.from({length:Math.round(fps*loop)},(_,i)=>i/(fps*loop));
      for(let i=0;i<ts.length;i++){await p.evaluate(([id,t])=>new Promise(r=>{window.draw(id,t);requestAnimationFrame(()=>requestAnimationFrame(r))}),[id,ts[i]]);
        await p.screenshot({path:path.join(dir,String(i).padStart(3,'0')+'.png'),omitBackground:true});}}
  }));
  await b.close();console.log('done',ids.length);
})();
