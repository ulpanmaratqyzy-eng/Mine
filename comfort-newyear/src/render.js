const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [,, outDir, ffDir, ...times] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.addInitScript(d => { window.FF_DIR = d; }, 'file://' + path.resolve(ffDir));
  await p.goto('file://' + path.resolve('video.html'));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const list = times.length ? times.map(Number) : Array.from({ length: 32 * 25 }, (_, i) => i / 25);
  for (let i = 0; i < list.length; i++) {
    await p.evaluate(t => window.renderAt(t), list[i]);
    await p.screenshot({ path: `${outDir}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close();
})();
