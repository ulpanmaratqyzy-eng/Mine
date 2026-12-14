const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const jobs=[['postA',1350,2],['postB',1350,2],['story',1920,2],['s1',1920,1],['s2',1920,1],['s3',1920,1],['s4',1920,1],['s5',1920,1]];
for(const [v,h,dpr] of jobs){const p=await b.newPage({viewport:{width:1080,height:h},deviceScaleFactor:dpr});
await p.goto('file://'+__dirname+'/c.html?v='+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:'out/'+v+'.png',omitBackground:true});await p.close();}
await b.close();})();
