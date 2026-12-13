// build ornament SVGs (filled paths) for Blender import
const fs=require('fs'),vm=require('vm');
const ctx={Math,console};vm.createContext(ctx);vm.runInContext(fs.readFileSync('lib.js','utf8')+';this.curlPath=curlPath;this.qoshqar=qoshqar;this.rosette=rosette;this.hornPair=hornPair;',ctx);
const {qoshqar,rosette,curlPath}=ctx;
// corner piece, corner at (0,0), growing to +x,+y (SVG y down)
let g='';
g+=`<g transform="translate(46,46) rotate(-45)">${qoshqar(48,0.05)}</g>`;
g+=`<g transform="translate(46,46)">${rosette(30)}</g>`;
// scrolling horns along the top edge and left edge
const run=(horiz)=>{let s='';const n=4;
  for(let i=0;i<n;i++){const d=118+i*44, sc=20-i*3.2;
    const tr=horiz?`translate(${d},16) rotate(90)`:`translate(16,${d})`;
    s+=`<g transform="${tr}">${qoshqar(sc,0.08)}</g>`;}
  return s;};
g+=run(true)+run(false);
// small lozenges at ends
g+=`<path d="M300,16 l7,-7 l7,7 l-7,7z"/><path d="M16,300 l7,7 l-7,7 l-7,-7z"/>`;
fs.writeFileSync('r/corner.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="330" height="330" viewBox="0 0 330 330"><g fill="#000">${g}</g></svg>`);
// centre-bottom ornament (horizontal)
let h=`<g transform="translate(150,30)">${rosette(36)}</g>`;
for(const d of [1,-1]) for(let i=0;i<3;i++){h+=`<g transform="translate(${150+d*(52+i*34)},30) rotate(90)">${qoshqar(15-i*3,0.08)}</g>`;}
fs.writeFileSync('r/mid.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="300" height="60" viewBox="0 0 300 60"><g fill="#000">${h}</g></svg>`);
// big faint watermark rosette (for paper emboss) as PNG later
console.log('ok');
