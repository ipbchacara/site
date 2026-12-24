// Gera os PDFs e a prévia do cartão: node exportar.js
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), url = 'file://' + path.join(__dirname, 'cartao.html');
  const p = await b.newPage({ viewport: { width: 900, height: 700 }, deviceScaleFactor: 4 });
  const abrir = async u => {
    await p.goto(u, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const n = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').length);
    if (!n) throw new Error('Fontes da marca não carregaram');
  };
  const pdf = (f, width, height) => p.pdf({ path: path.join(__dirname, f), width, height, printBackground: true });
  await abrir(url);
  console.log(await p.evaluate(() => [...document.querySelectorAll('.area')].map(a => [a.scrollHeight, a.clientHeight, a.scrollWidth, a.clientWidth])));
  await pdf('cartao-grafica-50x90mm.pdf', '56mm', '96mm');
  await abrir(url + '?folha=1');
  await pdf('cartao-folha-a4-9-por-pagina.pdf', '210mm', '297mm');
  await abrir(url);
  // Prévia: cartões já cortados, com o furo sugerido
  await p.addStyleTag({ content: `body{display:flex;gap:10mm;padding:9mm;background:#DDD4C0;width:max-content}
    .face{clip-path:inset(3mm round 1.5mm)}.face::after{content:'';position:absolute;left:26mm;top:7mm;width:4mm;height:4mm;border-radius:50%;background:#DDD4C0}` });
  await p.locator('body').screenshot({ path: path.join(__dirname, 'previa.png') });
  await b.close();
})();
