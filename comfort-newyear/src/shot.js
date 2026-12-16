const { chromium } = require('playwright');
(async () => {
  const [,, file, w, h, out, dsf] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(dsf || 1) });
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  await p.screenshot({ path: out, omitBackground: true });
  await b.close();
})();
