// The picture WhatsApp shows with a news page. node tools/preview.js 2026 15 back   → share/2026-15-back.jpg
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),R=path.join(__dirname,'..');
const [y,w,k]=process.argv.slice(2),A=JSON.parse(fs.readFileSync(`${R}/commentary/${y}/${w}-${k}.json`));
const uri=(f,t)=>`data:${t};base64,${fs.readFileSync(path.join(R,f)).toString('base64')}`,img=f=>uri(f,'image/webp'),font=(n,f)=>`@font-face{font-family:${n};src:url(${uri('fonts/'+f+'.woff2','font/woff2')})}`;
const key=m=>m.toLowerCase().replace(/[^a-z]/g,'');
let body;
if(k==='back'){const s=A.stories[0];body=`<div class="mast">The Cuntish Gazette</div><div class="pg"><h1 class="g">${s.title}</h1><img src="${img(s.photo)}"></div>`}
else{const big=A.games.filter(g=>g.main||(g.rounds||[]).length).slice(0,2),f=(m,c)=>`<img src="${img(`img/box/${key(m)}-${c}.webp`)}">`;
 body=`<div class="ring n${big.length}">${big.map(g=>`<div class="pair"><div class="r">${f(g.a,'red')}</div><div class="b">${f(g.b,'blue')}</div><i>v</i></div>`).join('')}</div><h1 class="f">${JSON.parse(fs.readFileSync(`${R}/share/${y}-${w}-ahead.json`))[0].title}</h1>`}
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1200,height:630}});
await p.setContent(`<style>${font('C','consent')}${font('T','gothic')}${font('G','gravitas')}*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;display:flex;flex-direction:column;background:#17140f;color:#fff;text-align:center}
.mast{background:#f1ebdc;color:#17140f;font:400 74px/90px C}.pg{display:flex;height:540px}.pg img{width:810px;height:540px}h1{font-weight:400}.f span{width:1140px;text-wrap:balance}h1 span{display:inline-block}
.g span{width:min-content}.g{width:390px;display:flex;align-items:center;justify-content:center;font:400 190px/.98 T;text-transform:uppercase}.ring{flex:1;min-height:0;display:flex;gap:8px}.pair{flex:1;display:flex;position:relative}.pair div{flex:1;display:flex;align-items:flex-end;justify-content:center;overflow:hidden}.r{background:#c8202c}.b{background:#1f4fae}.pair img{height:100%;max-height:480px}.n2 .pair img{height:370px}
.pair i{position:absolute;left:50%;top:26px;transform:translateX(-50%);font:400 44px/74px G;width:78px;height:78px;border-radius:50%;background:#f9d648;color:#17140f;border:4px solid #17140f}.f{height:160px;display:flex;align-items:center;justify-content:center;font:400 92px/1.12 G;background:#f9d648;color:#17140f}</style>${body}`);
await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));const h=document.querySelector('h1');h.innerHTML='<span>'+h.innerHTML+'</span>';const s=h.firstChild,g=h.className==='g';let z=parseFloat(getComputedStyle(h).fontSize);while(z>20&&(s.scrollWidth>(g?346:1140)||s.offsetWidth>(g?346:1140)||s.offsetHeight>(g?500:146)))h.style.fontSize=(z-=2)+'px'});
await p.screenshot({path:`${R}/share/${y}-${w}-${k}.jpg`,type:'jpeg',quality:82});await b.close();console.log(`share/${y}-${w}-${k}.jpg`)})()
