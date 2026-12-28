const {chromium}=require('playwright');const p=require('path');
const N={1:'5-bagyt_synyp-jurnaly',2:'maqala_dapterden-jurnalga',3:'maqala_23-47',4:'5-bagyt_papka',5:'tandau_1-ne-5',6:'maqala_test'};
(async()=>{const b=await chromium.launch();for(const s of['','1'])for(const k in N){const h=s?1920:1350;
const g=await b.newPage({viewport:{width:1080,height:h}});await g.goto('file://'+p.resolve(__dirname,'banners.html')+`?b=${k}&s=${s}`);await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(150);
const o=await g.evaluate(()=>{const B=document.querySelector('.b');return [...B.querySelectorAll('h1,p,li,td,.cta,.row,h2')].filter(e=>{const r=e.getBoundingClientRect();return r.right>1050||r.left<20||r.bottom>B.offsetHeight-20||e.scrollWidth>e.clientWidth+2}).map(e=>e.textContent.slice(0,30)).concat(B.scrollHeight>B.offsetHeight?['OVERFLOW '+B.scrollHeight]:[])});
if(o.length)console.log(k,s,o);
await g.screenshot({path:p.resolve(__dirname,'../maketter',`${k}_${N[k]}_${s?'9x16':'4x5'}.png`)});await g.close()}await b.close()})()
