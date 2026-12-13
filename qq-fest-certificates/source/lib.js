

const f=n=>(+n).toFixed(2);

/* ================= ornament geometry: tapered ram-horn curl (qoshqar muiz) ================= */
function curlPath(s){                       // right-hand horn rising from (0,0), filled & tapered
  const pts=[];
  const x0=0.10*s;
  for(let i=0;i<=8;i++) pts.push([x0,-0.52*s*i/8]);
  const C=[0.53*s,-0.52*s];
  const N=60;
  for(let i=1;i<=N;i++){const t=i/N; const r=0.43*s*(1-0.70*t); const a=Math.PI+t*1.72*Math.PI;
    pts.push([C[0]+r*Math.cos(a), C[1]+r*Math.sin(a)]);}
  const n=pts.length, L=[],R=[];
  for(let i=0;i<n;i++){
    const p=pts[i], q=pts[Math.min(i+1,n-1)], o=pts[Math.max(i-1,0)];
    let dx=q[0]-o[0], dy=q[1]-o[1]; const d=Math.hypot(dx,dy)||1; dx/=d; dy/=d;
    const u=i/(n-1), w=s*(0.15-0.10*u)/2;
    L.push([p[0]-dy*w,p[1]+dx*w]); R.push([p[0]+dy*w,p[1]-dx*w]);
  }
  const e=pts[n-1], we=s*0.05;
  let d='M'+L.map(p=>f(p[0])+','+f(p[1])).join('L');
  d+=`A${f(we)},${f(we)} 0 1 1 ${f(R[n-1][0])},${f(R[n-1][1])}`;
  d+='L'+R.reverse().map(p=>f(p[0])+','+f(p[1])).join('L')+'Z';
  return d;
}
function hornPair(s){const c=curlPath(s); return `<path d="${c}"/><path d="${c}" transform="scale(-1,1)"/>`;}
function qoshqar(s,gap=0.06){                // horns up and down + central lozenge
  return `<g transform="translate(0,${-gap*s})">${hornPair(s)}</g><g transform="scale(1,-1) translate(0,${-gap*s})">${hornPair(s)}</g>
          <path d="M0,${-0.2*s} L${0.13*s},0 L0,${0.2*s} L${-0.13*s},0Z"/>`;
}
function rosette(s){
  let g=''; for(let a=0;a<360;a+=90) g+=`<g transform="rotate(${a}) translate(0,${-0.16*s})">${hornPair(s*0.75)}</g>`;
  return g+`<path d="M0,${-0.17*s} L${0.17*s},0 L0,${0.17*s} L${-0.17*s},0Z"/>`;
}

/* ================= shared defs ================= */
const DEFS=`
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#9c6d1b"/><stop offset=".22" stop-color="#e9c66a"/><stop offset=".42" stop-color="#fbeaa8"/>
  <stop offset=".6" stop-color="#c8952f"/><stop offset=".8" stop-color="#f0d27e"/><stop offset="1" stop-color="#9c6d1b"/></linearGradient>
<linearGradient id="goldV" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff0b5"/><stop offset=".3" stop-color="#e8bf59"/><stop offset=".55" stop-color="#b07e22"/>
  <stop offset=".78" stop-color="#e2b754"/><stop offset="1" stop-color="#8f6117"/></linearGradient>
<linearGradient id="navyBand" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#08485c"/><stop offset=".5" stop-color="#11809a"/><stop offset="1" stop-color="#08485c"/></linearGradient>
<filter id="foil" x="-10%" y="-30%" width="120%" height="160%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="0.55" result="b"/>
  <feSpecularLighting in="b" surfaceScale="3" specularConstant="1.0" specularExponent="14" lighting-color="#fff7dc" result="s">
    <feDistantLight azimuth="235" elevation="40"/></feSpecularLighting>
  <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
  <feDiffuseLighting in="b" surfaceScale="3" diffuseConstant="1.25" lighting-color="#fff" result="d">
    <feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting>
  <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1" result="lit"/>
  <feComposite in="lit" in2="s2" operator="arithmetic" k2="1" k3=".85" result="o"/>
  <feComposite in="o" in2="SourceAlpha" operator="in" result="o2"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation=".7" result="sh"/>
  <feOffset in="sh" dx=".6" dy=".9" result="sho"/>
  <feColorMatrix in="sho" type="matrix" values="0 0 0 0 .25  0 0 0 0 .16  0 0 0 0 .02  0 0 0 .45 0" result="shc"/>
  <feMerge><feMergeNode in="shc"/><feMergeNode in="o2"/></feMerge>
</filter>
<filter id="paper" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="7" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 .45  0 0 0 0 .42  0 0 0 0 .36  0 0 0 -1.1 .62"/>
</filter>
<filter id="clouds" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".004 .006" numOctaves="3" seed="3" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 .55  0 0 0 0 .75  0 0 0 0 .92  0 0 0 1.6 -.75"/>
</filter>`;

/* ================= realistic metal awards ================= */
const METAL={
  gold:  {d:'#6f4a0c',m:'#c08a26',l:'#f0cf6c',h:'#fff4c8',x:'#8d6114'},
  silver:{d:'#4c545d',m:'#9aa3ac',l:'#dde3e8',h:'#ffffff',x:'#6c757e'},
  bronze:{d:'#4f260c',m:'#a35c2c',l:'#df9a66',h:'#ffe0c6',x:'#7a3d16'}
};
function lightFilters(id,ss,blur,el=48){
  return `<filter id="${id}D" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
     <feColorMatrix in="SourceGraphic" type="luminanceToAlpha" result="h"/><feGaussianBlur in="h" stdDeviation="${blur}" result="hb"/>
     <feDiffuseLighting in="hb" surfaceScale="${ss}" diffuseConstant="1.3" lighting-color="#fff"><feDistantLight azimuth="225" elevation="${el}"/></feDiffuseLighting></filter>
   <filter id="${id}S" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
     <feColorMatrix in="SourceGraphic" type="luminanceToAlpha" result="h"/><feGaussianBlur in="h" stdDeviation="${blur}" result="hb"/>
     <feSpecularLighting in="hb" surfaceScale="${ss}" specularConstant="1.1" specularExponent="22" lighting-color="#fff"><feDistantLight azimuth="225" elevation="38"/></feSpecularLighting></filter>`;
}
function metalGrads(id,M){
  return `<radialGradient id="${id}base" cx=".35" cy=".3" r=".85">
      <stop offset="0" stop-color="${M.h}"/><stop offset=".25" stop-color="${M.l}"/><stop offset=".6" stop-color="${M.m}"/><stop offset="1" stop-color="${M.d}"/></radialGradient>
    <linearGradient id="${id}cyl" x1="0" x2="1">
      <stop offset="0" stop-color="${M.d}"/><stop offset=".12" stop-color="${M.m}"/><stop offset=".28" stop-color="${M.h}"/><stop offset=".4" stop-color="${M.l}"/>
      <stop offset=".62" stop-color="${M.m}"/><stop offset=".82" stop-color="${M.l}"/><stop offset=".93" stop-color="${M.m}"/><stop offset="1" stop-color="${M.d}"/></linearGradient>
    <linearGradient id="${id}diag" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="${M.h}"/><stop offset=".35" stop-color="${M.l}"/><stop offset=".7" stop-color="${M.m}"/><stop offset="1" stop-color="${M.d}"/></linearGradient>`;
}
function laurelHM(r,fill){
  let g=''; const leaf='M0,0 C3.2,-3.5 3.2,-9.5 0,-13 C-3.2,-9.5 -3.2,-3.5 0,0Z';
  for(const sd of [-1,1]){
    {let d='';for(let q=0;q<=40;q++){const dg=90+sd*(12+q*3.1), aa=dg*Math.PI/180; d+=(q?'L':'M')+f(Math.cos(aa)*r)+','+f(Math.sin(aa)*r);} g+=`<path d="${d}" fill="none" stroke="${fill}" stroke-width="1.6" stroke-linecap="round"/>`;}
    for(let i=0;i<9;i++){const deg=90+sd*(18+i*12.5), a=deg*Math.PI/180, x=Math.cos(a)*r, y=Math.sin(a)*r;
      const tg=deg+(sd>0?90:-90)+90;
      g+=`<path d="${leaf}" fill="${fill}" transform="translate(${f(x)},${f(y)}) rotate(${f(tg-sd*38)})"/>`;
      g+=`<path d="${leaf}" fill="${fill}" transform="translate(${f(x)},${f(y)}) rotate(${f(tg+sd*38)})"/>`;}
  }
  return g;
}
function medal(kind,num,cx,cy,R){
  const M=METAL[kind], id='m'+kind, k=R/100;
  const star='M0,-9 L2.6,-2.8 L9.2,-2.8 L3.9,1.3 L5.8,8 L0,4 L-5.8,8 L-3.9,1.3 L-9.2,-2.8 L-2.6,-2.8Z';
  const hm=`<circle r="104" fill="#000"/><circle r="100" fill="#d8d8d8"/><circle r="86" fill="#585858"/>
     <circle r="83.5" fill="#8a8a8a"/><circle r="77" fill="none" stroke="#bdbdbd" stroke-width="1.3"/>
     <g>${laurelHM(62,'#e6e6e6')}</g><path d="${star}" transform="translate(0,-46) scale(1.05)" fill="#f0f0f0"/>
     <text y="21" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="62" fill="#ffffff">${num}</text>`;
  return `<g transform="translate(${cx},${cy}) scale(${k})">
   <defs>${metalGrads(id,M)}${lightFilters(id,7,1.3)}
     <radialGradient id="${id}dome" r=".5"><stop offset="0" stop-color="#9a9a9a"/><stop offset="1" stop-color="#7a7a7a"/></radialGradient>
     <clipPath id="${id}clip"><circle r="100"/></clipPath>
     <radialGradient id="${id}shd" r=".5"><stop offset="0" stop-color="#0c2550" stop-opacity=".38"/><stop offset="1" stop-color="#0c2550" stop-opacity="0"/></radialGradient>
     <linearGradient id="${id}sheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/>
       <stop offset=".7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>
   </defs>
   <ellipse cx="14" cy="108" rx="96" ry="13" fill="url(#${id}shd)"/>
   <g style="isolation:isolate" clip-path="url(#${id}clip)">
     <circle r="100" fill="url(#${id}base)"/>
     <circle r="83.5" fill="url(#${id}diag)" opacity=".55"/>
     <g style="mix-blend-mode:multiply" filter="url(#${id}D)">${hm}</g>
     <g style="mix-blend-mode:screen" filter="url(#${id}S)">${hm}</g>
     <circle r="100" fill="url(#${id}sheen)" style="mix-blend-mode:soft-light"/>
   </g>
   <circle r="99.4" fill="none" stroke="${M.d}" stroke-opacity=".6" stroke-width="1.2"/>
  </g>`;
}
function ribbon(cx,top,bottom,w,id,fade){
  // two satin straps in national colours (sky-blue with gold stripes) forming a V
  const sk='#0d9fc6', dk='#0a5d8f';
  const strap=(sx,ex,flip)=>{
    const a=[sx-w/2,top],b=[sx+w/2,top],c=[ex+w*0.42,bottom],d=[ex-w*0.42,bottom];
    return `<path d="M${a} L${b} L${c} L${d}Z" fill="url(#${id}sat)"/>
     <path d="M${a[0]+w*0.18},${top} L${a[0]+w*0.25},${top} L${d[0]+w*0.84*0.18+0.5},${bottom} L${d[0]+w*0.84*0.18-2.5},${bottom}Z" fill="url(#${id}gst)"/>
     <path d="M${b[0]-w*0.25},${top} L${b[0]-w*0.18},${top} L${c[0]-w*0.84*0.18+2.5},${bottom} L${c[0]-w*0.84*0.18-0.5},${bottom}Z" fill="url(#${id}gst)"/>
     <path d="M${a} L${b} L${c} L${d}Z" fill="url(#${id}fold${flip})"/>`;
  };
  return `<defs>
     <linearGradient id="${id}sat" x1="0" x2="1"><stop offset="0" stop-color="${dk}"/><stop offset=".25" stop-color="${sk}"/><stop offset=".45" stop-color="#5fd0ec"/>
       <stop offset=".6" stop-color="${sk}"/><stop offset="1" stop-color="${dk}"/></linearGradient>
     <linearGradient id="${id}gst" x1="0" x2="1"><stop offset="0" stop-color="#b98a25"/><stop offset=".5" stop-color="#ffe9a0"/><stop offset="1" stop-color="#b98a25"/></linearGradient>
     <linearGradient id="${id}foldL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#03243f" stop-opacity=".08"/><stop offset="1" stop-color="#03243f" stop-opacity=".45"/></linearGradient>
     <linearGradient id="${id}foldR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#03243f" stop-opacity=".05"/><stop offset="1" stop-color="#03243f" stop-opacity=".35"/></linearGradient>
     <linearGradient id="${id}fadeG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="${fade}" stop-color="#fff" stop-opacity="1"/></linearGradient>
     <mask id="${id}mask" maskUnits="userSpaceOnUse" x="${cx-200}" y="${top-5}" width="400" height="${bottom-top+10}"><rect x="${cx-200}" y="${top-5}" width="400" height="${bottom-top+10}" fill="url(#${id}fadeG)"/></mask>
     <filter id="${id}rs" x="-20%" y="-10%" width="140%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="2.5"/><feOffset dx="3" dy="3"/>
       <feColorMatrix type="matrix" values="0 0 0 0 .03 0 0 0 0 .12 0 0 0 0 .25 0 0 0 .35 0"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
   </defs>
   <g mask="url(#${id}mask)" filter="url(#${id}rs)">${strap(cx-w*0.95,cx+w*0.12,'L')}${strap(cx+w*0.95,cx-w*0.12,'R')}</g>`;
}
function medalRing(cx,cy,r,kind){
  const M=METAL[kind];
  return `<g><ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="${r*0.55}" fill="none" stroke="${M.d}" stroke-width="${r*0.55}"/>
     <ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="${r*0.55}" fill="none" stroke="url(#m${kind}cyl)" stroke-width="${r*0.38}"/></g>`;
}
function cup(cx,top,S){       // S = scale ; cup designed at ~ 200 wide, 260 tall
  const M=METAL.gold, id='cup';
  const bowl='M-66,0 L66,0 C66,66 46,104 0,112 C-46,104 -66,66 -66,0Z';
  const hmBowl=`<rect x="-120" y="-20" width="240" height="160" fill="#000"/><path d="${bowl}" fill="#9a9a9a"/>
      <g transform="translate(0,48)" fill="#e0e0e0">${rosette(40)}</g>
      <circle cx="0" cy="48" r="30" fill="none" stroke="#d0d0d0" stroke-width="1.6"/>
      <path d="M-58,14 L58,14" stroke="#cfcfcf" stroke-width="2.2"/>`;
  return `<g transform="translate(${cx},${top}) scale(${S})">
   <defs>${metalGrads(id,M)}${lightFilters(id+'b',5,1.2,50)}
     <filter id="cupEmb" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
       <feGaussianBlur in="SourceAlpha" stdDeviation="0.9" result="b"/>
       <feSpecularLighting in="b" surfaceScale="3" specularConstant="1" specularExponent="16" lighting-color="#fff6d8" result="s"><feDistantLight azimuth="225" elevation="40"/></feSpecularLighting>
       <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
       <feDiffuseLighting in="b" surfaceScale="3" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="225" elevation="52"/></feDiffuseLighting>
       <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1" result="lit"/>
       <feComposite in="lit" in2="s2" operator="arithmetic" k2="1" k3=".8" result="o"/>
       <feComposite in="o" in2="SourceAlpha" operator="in" result="o2"/>
       <feOffset in="SourceAlpha" dx="1" dy="1.4" result="so"/><feGaussianBlur in="so" stdDeviation="1" result="sb"/>
       <feColorMatrix in="sb" type="matrix" values="0 0 0 0 .3 0 0 0 0 .18 0 0 0 0 0 0 0 0 .55 0" result="shc"/>
       <feMerge><feMergeNode in="shc"/><feMergeNode in="o2"/></feMerge></filter>
     <filter id="cupSoft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
     <clipPath id="cupClip"><path d="${bowl}"/></clipPath>
     <radialGradient id="cupShd" r=".5"><stop offset="0" stop-color="#0c2550" stop-opacity=".38"/><stop offset="1" stop-color="#0c2550" stop-opacity="0"/></radialGradient>
     <linearGradient id="cupIn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b470c"/><stop offset="1" stop-color="#c8952f"/></linearGradient>
     <linearGradient id="lacq" x1="0" x2="1"><stop offset="0" stop-color="#043a48"/><stop offset=".3" stop-color="#0f7d92"/><stop offset=".45" stop-color="#2aa6b8"/><stop offset=".7" stop-color="#0b6176"/><stop offset="1" stop-color="#043a48"/></linearGradient>
     <linearGradient id="lacqTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5cc3cf"/><stop offset="1" stop-color="#0d6a7e"/></linearGradient>
   </defs>
   <ellipse cx="10" cy="262" rx="105" ry="12" fill="url(#cupShd)"/>
   <!-- handles: layered strokes give a round tube -->
   ${[1,-1].map(d=>{const p=`M${d*60},14 C${d*118},6 ${d*122},84 ${d*30},100`;
      return `<path d="${p}" fill="none" stroke="${M.d}" stroke-width="13" stroke-linecap="round"/>
              <path d="${p}" fill="none" stroke="${M.m}" stroke-width="10" stroke-linecap="round"/>
              <path d="${p}" fill="none" stroke="${M.l}" stroke-width="5" stroke-linecap="round" transform="translate(${-1.2},-1.6)"/>
              <path d="${p}" fill="none" stroke="${M.h}" stroke-width="1.6" stroke-linecap="round" transform="translate(-2,-2.6)" opacity=".9"/>`;}).join('')}
   <!-- bowl -->
   <g style="isolation:isolate">
     <path d="${bowl}" fill="url(#${id}cyl)"/>
     <g clip-path="url(#cupClip)">
       <g transform="translate(0,52)" fill="url(#${id}diag)" filter="url(#cupEmb)">${rosette(38)}</g>
       <circle cx="0" cy="52" r="29" fill="none" stroke="url(#${id}diag)" stroke-width="2" filter="url(#cupEmb)"/>
       <rect x="-70" y="12" width="140" height="3" fill="url(#${id}cyl)" filter="url(#cupEmb)"/>
       <path d="M-40,4 C-40,60 -28,88 -8,104" fill="none" stroke="#fff" stroke-width="7" opacity=".55" filter="url(#cupSoft)"/>
       <path d="M44,8 C44,50 36,76 24,92" fill="none" stroke="#fff" stroke-width="3" opacity=".35" filter="url(#cupSoft)"/>
     </g>
   </g>
   <!-- rim -->
   <ellipse cx="0" cy="0" rx="68" ry="10" fill="url(#${id}cyl)" stroke="${M.d}" stroke-width=".8"/>
   <ellipse cx="0" cy="0.5" rx="61" ry="6.5" fill="url(#cupIn)"/>
   <path d="M-61,0.5 A61,6.5 0 0 0 61,0.5" fill="none" stroke="${M.h}" stroke-width=".9" opacity=".8"/>
   <!-- stem, knot, foot -->
   <path d="M-11,110 L11,110 L8,146 L-8,146Z" fill="url(#${id}cyl)"/>
   <ellipse cx="0" cy="150" rx="20" ry="8" fill="url(#${id}cyl)" stroke="${M.d}" stroke-width=".6"/>
   <ellipse cx="0" cy="147" rx="15" ry="3" fill="${M.h}" opacity=".5"/>
   <path d="M-7,156 L7,156 C9,170 22,180 34,186 L-34,186 C-22,180 -9,170 -7,156Z" fill="url(#${id}cyl)"/>
   <ellipse cx="0" cy="187" rx="38" ry="6" fill="url(#${id}cyl)" stroke="${M.d}" stroke-width=".6"/>
   <!-- lacquered plinth -->
   <path d="M-50,193 L50,193 L58,201 L-58,201Z" fill="url(#lacqTop)"/>
   <rect x="-58" y="201" width="116" height="48" fill="url(#lacq)"/>
   <rect x="-58" y="201" width="116" height="2.5" fill="url(#${id}cyl)"/>
   <rect x="-60" y="247" width="120" height="6" rx="1" fill="url(#${id}cyl)"/>
   <rect x="-34" y="211" width="68" height="28" rx="2" fill="url(#${id}cyl)" stroke="${M.d}" stroke-width=".7"/>
   <rect x="-30" y="215" width="60" height="20" rx="1.5" fill="none" stroke="${M.d}" stroke-width=".5" opacity=".7"/>
   <text x="0" y="232" text-anchor="middle" font-family="Cormorant Garamond" font-weight="700" font-size="19" fill="${M.d}">I</text>
  </g>`;
}
/* ================= Kazakhstan flag: official artwork, waved on a canvas ================= */
function drawFlag(img){
  const cv=document.getElementById('flag'), ctx=cv.getContext('2d');
  const K=cv.width/270;                                    // canvas px per css px
  const fw=214*K, fh=107*K, px=14*K, py=20*K;              // flag size & pole position
  const flat=document.createElement('canvas'); flat.width=2400; flat.height=1200;
  flat.getContext('2d').drawImage(img,0,0,2400,1200);
  const A=7.5*K;
  const ph=t=>2*Math.PI*(t*1.15)+0.5;
  const off=t=>A*Math.sin(ph(t))*Math.pow(t,0.85) + A*0.15*Math.sin(ph(t)*2.1+1)*t - A*0.35*t;
  const slope=t=>Math.cos(ph(t))*Math.pow(t,0.6)+0.3*Math.cos(ph(t)*2.1+1)*t;
  const scl=t=>1-0.035*t+0.03*Math.sin(ph(t)+0.8)*t;      // slight perspective / fold height variation
  const xs=t=>t*fw - 0.02*fw*Math.sin(ph(t))*t;            // fabric compresses in folds
  const fx=px+3.5*K;
  // shadow on the paper
  const sh=document.createElement('canvas'); sh.width=cv.width; sh.height=cv.height; const sc=sh.getContext('2d');
  sc.fillStyle='rgba(12,40,85,0.30)';
  for(let i=0;i<=fw;i++){const t=i/fw; const h=fh*scl(t); sc.fillRect(fx+xs(t)+6*K, py+off(t)+(fh-h)/2+8*K, 1.6, h);}
  ctx.filter=`blur(${5*K}px)`; ctx.drawImage(sh,0,0); ctx.filter='none';
  // flag cloth
  const fl=document.createElement('canvas'); fl.width=cv.width; fl.height=cv.height; const c=fl.getContext('2d');
  for(let i=0;i<=fw;i++){const t=i/fw; const h=fh*scl(t);
    c.drawImage(flat, t*2400, 0, 2400/fw*1.8, 1200, fx+xs(t), py+off(t)+(fh-h)/2, 1.8, h);}
  c.globalCompositeOperation='source-atop';
  for(let i=0;i<=fw;i++){const t=i/fw, s=slope(t);
    c.fillStyle= s>0?`rgba(255,255,255,${(0.26*s).toFixed(3)})`:`rgba(0,35,80,${(-0.30*s).toFixed(3)})`;
    c.fillRect(fx+xs(t),0,1.8,fl.height);}
  const g=c.createLinearGradient(0,py,0,py+fh); g.addColorStop(0,'rgba(255,255,255,.12)'); g.addColorStop(.55,'rgba(255,255,255,0)'); g.addColorStop(1,'rgba(0,30,70,.12)');
  c.fillStyle=g; c.fillRect(0,0,fl.width,fl.height);
  // fine woven texture
  for(let y=0;y<fl.height;y+=Math.max(1,Math.round(K*0.9))){c.fillStyle=`rgba(255,255,255,${y%2?0.025:0})`; c.fillRect(0,y,fl.width,1);}
  c.globalCompositeOperation='source-over';
  ctx.drawImage(fl,0,0);
  // pole: gold cylinder fading into the paper, finial on top
  const pw=5*K, pTop=py-6*K, pBot=cv.height;
  const pg=ctx.createLinearGradient(px-pw/2,0,px+pw/2,0);
  pg.addColorStop(0,'#7a5410');pg.addColorStop(.3,'#fbe7a1');pg.addColorStop(.55,'#c8952f');pg.addColorStop(1,'#6f4a0c');
  const pm=document.createElement('canvas'); pm.width=cv.width; pm.height=cv.height; const pc=pm.getContext('2d');
  pc.fillStyle=pg; pc.fillRect(px-pw/2,pTop,pw,pBot-pTop);
  pc.globalCompositeOperation='destination-in';
  const fg=pc.createLinearGradient(0,pTop,0,pBot); fg.addColorStop(0,'#000'); fg.addColorStop(.62,'#000'); fg.addColorStop(1,'rgba(0,0,0,0)');
  pc.fillStyle=fg; pc.fillRect(0,0,pm.width,pm.height);
  ctx.drawImage(pm,0,0);
  // rings tying flag to pole
  for(const yy of [py+off(0)+4*K, py+off(0)+fh-4*K]){
    ctx.fillStyle='#8d6114'; ctx.fillRect(px-pw*0.75,yy-1.6*K,pw*1.5,3.2*K);
    ctx.fillStyle='rgba(255,240,190,.8)'; ctx.fillRect(px-pw*0.75,yy-1.6*K,pw*1.5,1*K);}
  // finial
  const r=6*K, fy=pTop-r*0.7;
  const rg=ctx.createRadialGradient(px-r*0.35,fy-r*0.4,r*0.1,px,fy,r);
  rg.addColorStop(0,'#fff6d0');rg.addColorStop(.4,'#e9c35e');rg.addColorStop(1,'#7a5410');
  ctx.fillStyle=rg; ctx.beginPath(); ctx.arc(px,fy,r,0,Math.PI*2); ctx.fill();
  ctx.fillStyle='#a87a23'; ctx.fillRect(px-pw*0.9,pTop-1*K,pw*1.8,2.4*K);
}

