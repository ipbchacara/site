// Arte "Servi ao Senhor com alegria" (Salmo 100.2): aplica as informações sobre a cena de cena-servi.py.
// Uso: node gerar-servi.js   (precisa do Playwright e de internet para as fontes)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const pasta = process.env.CENAS || __dirname;
const logoCor = fs.readFileSync(path.join(__dirname, '../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '');
const cena = (n) => { const a = ['.jpg', '.png'].map(e => path.join(pasta, `servi-cena-${n}${e}`)).find(fs.existsSync); return `data:image/${a.endsWith('g') && a.includes('.jpg') ? 'jpeg' : 'png'};base64,` + fs.readFileSync(a).toString('base64'); };
const html = (f) => `<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:${f.w}px;height:${f.h}px;overflow:hidden;position:relative;font-family:Manrope,sans-serif}
body>*{position:absolute}.logo svg{height:100%;display:block}.cena{inset:0;width:100%;height:100%;object-fit:cover}.veu{inset:0}
.data{font-weight:800;letter-spacing:-.045em;line-height:.95}.ref{font-weight:700}.oque{font-weight:800;letter-spacing:-.02em;line-height:1.2}.sub{font-weight:600;line-height:1.4}
${f.css}</style><body><img class="cena" src="${cena(f.cena)}"><div class="veu"></div><div class="logo">${logoCor}</div><p class="ref">Salmo 100.2</p>
<p class="oque">Reunião do Ministério de Música</p><p class="data">${f.data}</p><p class="sub">${f.sub}</p></body></html>`;
const artes = [
  { cena: 'projecao', w: 1920, h: 1080, data: '16 de<br>janeiro, 15h', sub: 'Sábado, na igreja.<br><br>Para quem deseja servir cantando,<br>tocando, no som ou na<br>multimídia (projeção).', css: `
    body{color:#1B2E14}.veu{background:linear-gradient(90deg,rgba(255,240,214,.30),transparent 42%)}
    .logo{left:92px;top:84px;height:88px}.oque{left:96px;top:262px;font-size:38px}.data{left:92px;top:322px;font-size:112px;color:#8E1420}.sub{left:96px;top:566px;font-size:33px}.ref{right:92px;bottom:64px;font-size:30px;color:#FFF3DF}` },
  { cena: 'whatsapp', w: 1080, h: 1350, data: '16 de janeiro, 15h', sub: 'Sábado, na igreja. Para quem deseja servir cantando,<br>tocando, no som ou na multimídia (projeção).', css: `
    body{color:#FFF6E6}.veu{background:linear-gradient(180deg,transparent 68%,rgba(38,17,6,.80) 84%,rgba(30,13,4,.90))}
    .logo{left:64px;top:62px;height:84px}.ref{right:66px;top:84px;font-size:30px;color:#1B2E14}.oque{left:66px;top:1056px;font-size:36px}.data{left:62px;top:1112px;font-size:106px;color:#FFD08A}.sub{left:66px;top:1232px;font-size:31px}` },
];
(async () => {
  const b = await chromium.launch();
  for (const f of artes) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(pasta, `servi-${f.cena}.png`) });
  }
  await b.close();
})();
