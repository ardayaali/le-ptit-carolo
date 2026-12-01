// Recrée assets/logo_profil_tiktok.png et assets/logo_bandeau_video.png depuis assets/logo_source.html
// Usage : node scripts/logos.js
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const assets = path.join(__dirname, '..', 'assets');
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(assets, 'logo_source.html')); await p.waitForTimeout(300);
  await (await p.$('#avatar')).screenshot({ path: path.join(assets, 'logo_profil_tiktok.png') });
  await (await p.$('#pill')).screenshot({ path: path.join(assets, 'logo_bandeau_video.png'), omitBackground: true });
  await b.close(); console.log('logos OK');
})();
