const { chromium } = require('playwright');
const A = 'Ele é exaltado\nO Rei é exaltado nos céus\nEu O louvarei';
const B = 'Ele é exaltado\nPra sempre exaltado\nO Seu nome louvarei';
const C = 'Ele é o Senhor\nSua verdade vai sempre reinar\nTerra e céus\nGlorificam Seu Santo nome';
const T = 'Ele é exaltado\nO Rei é exaltado nos céus';
const ordem = [['titulo', 'Ele é Exaltado'], A, B, C, T, A, B, C, T, C, T];
const out = '/home/user/site/_comunicacao/holyrics/ele-e-exaltado';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file:///home/user/site/_comunicacao/holyrics/fundo-dizimo-oferta.html#parado');
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  await p.evaluate(() => {
    const d = document.createElement('div'); d.id = 'letra';
    d.style.cssText = 'position:absolute;z-index:1;left:80px;right:600px;top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.55)';
    document.body.appendChild(d);
  });
  for (let i = 0; i < ordem.length; i++) {
    const s = ordem[i];
    await p.evaluate(s => {
      const d = document.getElementById('letra');
      if (Array.isArray(s)) d.innerHTML = `<div style="font:700 22px 'Open Sans';letter-spacing:.3em;color:#C9A24A;margin-bottom:22px">MOMENTO DE DÍZIMOS E OFERTAS</div><div style="font:600 104px/1.05 Fraunces">${s[1]}</div>`;
      else d.innerHTML = `<div style="font:700 74px/1.32 'Open Sans'">${s.split('\n').join('<br>')}</div>`;
    }, s);
    await p.screenshot({ path: `${out}/${String(i).padStart(2, '0')}.png` });
  }
  await b.close();
})();
