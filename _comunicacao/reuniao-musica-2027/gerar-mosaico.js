// Arte da reunião do Ministério de Música, 16/01/2027: mosaico com as quatro áreas.
// Uso: node _comunicacao/reuniao-musica-2027/gerar-mosaico.js   (precisa do Playwright e de internet para as fontes)
// Fotos: Unsplash (licença gratuita), IDs 1516280440614, 1510915361894, 1598488035139 e 1535016120720.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const logo = fs.readFileSync(path.join(__dirname, '../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '').replace(/fill="#[0-9a-fA-F]{6}"/g, 'fill="#FFFFFF"');
const foto = (n) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(__dirname, 'fotos', n + '.jpg')).toString('base64');
const quadro = (n, rotulo, [x, y, w, h], pos) => `<figure style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background-image:linear-gradient(180deg,transparent 62%,rgba(9,18,8,.78)),url(${foto(n)});background-position:center,${pos}"><figcaption>${rotulo}</figcaption></figure>`;
const html = (f) => `<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@500;600;700&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:${f.w}px;height:${f.h}px;overflow:hidden;position:relative;background:#15240F;color:#FBF0DC;font-family:Manrope,sans-serif}
body>*{position:absolute}.logo svg{height:100%;display:block}
figure{background-size:cover}figcaption{position:absolute;left:26px;bottom:20px;font-weight:600;font-size:${f.rot}px;color:#fff}
h1{font-family:'Instrument Serif',serif;font-weight:400;line-height:.92;letter-spacing:-.02em}
.data{font-weight:700;letter-spacing:-.02em;line-height:1.1}.sub{font-weight:500;line-height:1.4;color:#D9D3BC}
${f.css}</style><body>
${quadro('cantar', 'Cantar', f.q[0], f.pos[0])}${quadro('tocar', 'Tocar', f.q[1], f.pos[1])}${quadro('som', 'Operar o som', f.q[2], f.pos[2])}${quadro('projecao', 'Cuidar da projeção', f.q[3], f.pos[3])}
<div class="logo">${logo}</div><h1>${f.titulo}</h1>
<p class="data">Sábado, 16 de janeiro, 15h</p><p class="sub">Reunião do Ministério de Música, na igreja</p></body></html>`;
const artes = [
  { nome: 'mosaico-projecao', w: 1920, h: 1080, rot: 30, titulo: 'Venha<br>servir com<br>a gente',
    q: [[860, 0, 526, 620], [1394, 0, 526, 452], [860, 628, 526, 452], [1394, 460, 526, 620]], pos: ['30% 50%', '55% 50%', '40% 50%', '72% 50%'], css: `
    .logo{left:96px;top:88px;height:80px}h1{left:90px;top:290px;font-size:186px}.data{left:96px;top:862px;font-size:50px}.sub{left:96px;top:930px;font-size:31px}` },
  { nome: 'mosaico-whatsapp', w: 1080, h: 1350, rot: 28, titulo: 'Venha servir<br>com a gente',
    q: [[0, 0, 536, 470], [544, 0, 536, 350], [0, 478, 536, 350], [544, 358, 536, 470]], pos: ['30% 50%', '55% 50%', '40% 50%', '72% 50%'], css: `
    h1{left:66px;top:880px;font-size:152px}.data{left:72px;top:1192px;font-size:44px}.sub{left:72px;top:1252px;font-size:28px}.logo{right:64px;top:1206px;height:76px}` },
];
(async () => {
  const b = await chromium.launch();
  for (const f of artes) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(__dirname, f.nome + '.png') });
  }
  await b.close();
})();
