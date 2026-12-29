// Arte final "Falta você": aplica o texto sobre a cena 3D feita por cena.py.
// Uso: node gerar-servir.js   (precisa do Playwright e de internet para as fontes)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const logo = fs.readFileSync(path.join(__dirname, '../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '').replace(/fill="#[0-9a-fA-F]{6}"/g, 'fill="#FFFFFF"');
const cena = (n) => 'data:image/png;base64,' + fs.readFileSync(process.env.CENAS ? path.join(process.env.CENAS, `t-${n}.png`) : path.join(__dirname, `cena-${n}.png`)).toString('base64');
const html = (f) => `<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Manrope:wght@500;600;700;800&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:${f.w}px;height:${f.h}px;overflow:hidden;position:relative;background:#080d07;color:#FFF3DF;font-family:Manrope,sans-serif}
body>*{position:absolute}.logo svg{height:100%;display:block}
.cena,.brilho{inset:0;width:100%;height:100%;object-fit:cover}.brilho{filter:blur(26px) brightness(1.25) contrast(1.5);mix-blend-mode:screen;opacity:.38}
.veu{inset:0;background:radial-gradient(ellipse 85% 80% at 58% 52%,transparent 55%,rgba(4,8,3,.6)),linear-gradient(180deg,rgba(4,8,3,.35),transparent 30%,transparent 72%,rgba(4,8,3,.72))}
h1{font-weight:800;letter-spacing:-.045em;line-height:.95;text-shadow:0 6px 40px rgba(0,0,0,.5)}
.data{font-weight:800;letter-spacing:-.03em;line-height:1.05;color:#FFC46B}.sub{font-weight:600;line-height:1.4}.areas{font-weight:600;line-height:1.35}
${f.css}</style><body>
<img class="cena" src="${cena(f.cena)}"><img class="brilho" src="${cena(f.cena)}"><div class="veu"></div>
<div class="logo">${logo}</div><h1>Falta você.</h1>
<p class="areas">Para cantar, tocar, operar<br>o som ou cuidar da mídia.</p>
<p class="data">16 de janeiro, 15h</p><p class="sub">Reunião do Ministério de Música<br>Sábado, na igreja</p></body></html>`;
const artes = [
  { cena: 'projecao', w: 1920, h: 1080, css: `
    .logo{right:84px;top:76px;height:76px}h1{left:100px;top:64px;font-size:150px}.areas{left:108px;top:228px;font-size:36px}
    .data{left:108px;top:926px;font-size:84px}.sub{left:950px;top:924px;font-size:34px}` },
  { cena: 'whatsapp', w: 1080, h: 1350, css: `
    .logo{left:64px;top:60px;height:72px}h1{left:58px;top:186px;font-size:120px}.areas{left:64px;top:320px;font-size:34px}
    .data{left:66px;top:1086px;font-size:98px}.sub{left:68px;top:1204px;font-size:34px}` },
];
(async () => {
  const b = await chromium.launch();
  for (const f of artes) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(process.env.CENAS || __dirname, `falta-voce-${f.cena}.png`) });
  }
  await b.close();
})();
