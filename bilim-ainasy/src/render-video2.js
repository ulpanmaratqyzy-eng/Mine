// node render-video.js <1|2> <outdir> [t1,t2,...]
const {chromium}=require('playwright');const p=require('path');const [,,v,out,ts]=process.argv;
(async()=>{const b=await chromium.launch();const W=ts?1:2,N=Math.round({3:20.4,4:18.8}[v]*30);
await Promise.all([...Array(W)].map(async(_,w)=>{const g=await b.newPage({viewport:{width:1080,height:1920}});g.on('pageerror',e=>console.log(e.message));await g.goto('file://'+p.resolve(__dirname,'video2.html')+'?v='+v);await g.evaluate(()=>document.fonts.ready);
await g.evaluate(()=>window.seek(0));await g.waitForTimeout(300);
const L=ts?ts.split(',').map(x=>Math.round(x*30)):[...Array(N).keys()].filter(i=>i%W==w);
for(const i of L){await g.evaluate(t=>window.seek(t),i/30);await g.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}}));await b.close()})()
