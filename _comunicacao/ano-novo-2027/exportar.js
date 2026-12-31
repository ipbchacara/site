// Gera os PNGs a partir de arte.html. Uso: node _comunicacao/ano-novo-2027/exportar.js (precisa do Playwright)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  for (const [q, h, nome] of [['', 1350, 'grupo'], ['?status', 1920, 'status']]) {
    const page = await browser.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: 2 });
    await page.goto('file://' + path.join(__dirname, 'arte.html') + q, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    console.log(nome, 'manhãs:', await page.locator('.m').count(), 'fontes:',
      await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join()));
    await page.locator('#arte').screenshot({ path: path.join(__dirname, `ano-novo-2027-${nome}.png`) });
  }
  await browser.close();
})();
