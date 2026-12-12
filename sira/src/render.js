// usage: node render.js outDir [times...]  (no times => all frames, split across workers)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const out = process.argv[2]; const times = process.argv.slice(3).map(Number);
const FPS = 30, WORKERS = 4;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const url = 'file://' + path.join(__dirname, 'build/index.html');
  async function worker(list) {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    page.on('pageerror', e => console.error('PAGEERR', e.message));
    await page.goto(url); await page.evaluate(() => window.ready);
    await page.waitForTimeout(300);
    for (const [name, t] of list) {
      await page.evaluate(t => { const V=window.WARP_V,R=window.WARP_R; let v=t,k=1; if(V){ let i=0; while(i<R.length-2&&t>R[i+1])i++; k=(R[i+1]-R[i])/(V[i+1]-V[i]); v=V[i]+(t-R[i])/k; v=Math.min(v,V[V.length-1]-1e-3);} window.WARPK=k; window.render(v); }, t);
      await page.screenshot({ path: path.join(out, name), type: 'jpeg', quality: 93 });
    }
  }
  let jobs;
  if (times.length) jobs = times.map(t => [`t_${t.toFixed(2)}.jpg`, t]);
  else { const dur = await (async () => { const p = await browser.newPage(); await p.goto(url); const d = await p.evaluate(() => window.WARP_R ? window.WARP_R[window.WARP_R.length-1] : window.DUR); await p.close(); return d; })();
    const n = Math.round(dur * FPS); jobs = []; for (let i = 0; i < n; i++) jobs.push([`f_${String(i).padStart(5, '0')}.jpg`, i / FPS]); }
  const parts = Array.from({ length: WORKERS }, (_, w) => jobs.filter((_, i) => i % WORKERS === w));
  const t0 = Date.now(); await Promise.all(parts.map(worker));
  console.log('frames', jobs.length, 'sec', ((Date.now() - t0) / 1000).toFixed(1));
  await browser.close();
})();
