const {chromium}=require('playwright');const p=require('path');
const N={1:'maqala_jurnalga-shygady',2:'5-bagyt_komektesemiz',3:'maqala_uaqyt-joq',4:'maqala_3-qadam',5:'maqala_resmi-tizim',6:'5-bagyt_qaisysy-jetispeidi'};
(async()=>{const b=await chromium.launch();for(const s of['','1'])for(const k in N){const h=s?1920:1350;
const g=await b.newPage({viewport:{width:1080,height:h}});await g.goto('file://'+p.resolve(__dirname,'ads.html')+`?b=${k}&s=${s}`);await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(150);
const o=await g.evaluate(()=>{const B=document.querySelector('.b');return [...B.querySelectorAll('h1,p,li,td,.cta,.row,h2')].filter(e=>{const r=e.getBoundingClientRect();return r.right>1050||r.left<20||r.bottom>B.offsetHeight-20||e.scrollWidth>e.clientWidth+2}).map(e=>e.textContent.slice(0,30)).concat(B.scrollHeight>B.offsetHeight?['OVERFLOW '+B.scrollHeight]:[])});
if(o.length)console.log(k,s,o);
await g.screenshot({path:p.resolve(__dirname,'../maketter-2',`${k}_${N[k]}_${s?'9x16':'4x5'}.png`)});await g.close()}await b.close()})()
