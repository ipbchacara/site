// Gera as artes da reunião do Ministério de Música (16/01/2027):
//   projecao-1920x1080.png (telão) e whatsapp-1080x1350.png (grupo e redes).
// Uso: node _comunicacao/reuniao-musica-2027/gerar.js   (precisa do Playwright e de internet para as fontes)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const img = path.join(__dirname, '../../assets/img');
const simbolo = fs.readFileSync(path.join(img, 'simbolo-branca.svg'), 'utf8');
const [cacho, uvas] = [...simbolo.matchAll(/ d="([^"]*)"/g)].map(m => m[1]);
const logo = fs.readFileSync(path.join(img, 'logo-horizontal-colorida.svg'), 'utf8')
  .replace(/<\?xml[^>]*>/, '').replace(/fill="#[0-9a-fA-F]{6}"/g, 'fill="#FFFFFF"').replace(/ width="[\d.]+" height="[\d.]+"/, '');

// Centros das uvas no símbolo; quatro delas recebem uma forma de servir.
const centros = [...uvas.matchAll(/M([\d.]+) ([\d.]+)A69\.391 69\.391 0 1 0 ([\d.]+)/g)]
  .map(m => [(+m[1] + +m[3]) / 2, +m[2]]).sort((a, b) => Math.round((a[1] - b[1]) / 30) || a[0] - b[0]);
const servir = [
  ['Cantar', '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3M8 22h8"/>'],
  ['Tocar', '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>'],
  ['Som', '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>'],
  ['Mídia', '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>'],
];
const lugares = [0, 1, 5, 6];
const marcas = servir.map(([nome, icone], i) => {
  const [x, y] = centros[lugares[i]];
  return `<circle cx="${x}" cy="${y}" r="69.6" fill="#BE1E2D"/>
  <g transform="translate(${x - 25} ${y - 45}) scale(2.08)" fill="none" stroke="#FFF6E6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${icone}</g>
  <text x="${x}" y="${y + 38}" text-anchor="middle" font-family="Open Sans" font-weight="700" font-size="27" fill="#FFF6E6">${nome}</text>`;
}).join('');
const arteCacho = `<svg class="cacho" viewBox="263 175 550 994"><g fill="#F6E9D0" fill-rule="evenodd"><path d="${cacho}"/><path d="${uvas}"/></g>${marcas}</svg>`;

const html = (f) => `<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Gloock&family=Open+Sans:wght@400;600;700&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box} body{width:${f.w}px;height:${f.h}px;overflow:hidden;position:relative;background:#1B3318;color:#F6E9D0;font-family:'Open Sans',sans-serif}
body>*{position:absolute} .trama{inset:0;width:100%;height:100%;mix-blend-mode:soft-light}
.logo svg{height:100%;display:block} h1{font-family:Gloock,serif;font-weight:400;line-height:1.02;letter-spacing:-.01em}
.sobre{font-weight:600} .quando b{display:block;font-family:Gloock,serif;font-weight:400;line-height:1.05;color:#fff}
.quando{border-left:6px solid #BE1E2D}
${f.css}</style><body>
<svg class="trama"><filter id="t1"><feTurbulence type="fractalNoise" baseFrequency=".004 .55" numOctaves="2" seed="3"/><feColorMatrix type="saturate" values="0"/></filter><filter id="t2"><feTurbulence type="fractalNoise" baseFrequency=".55 .004" numOctaves="2" seed="8"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#t1)" opacity=".55"/><rect width="100%" height="100%" filter="url(#t2)" opacity=".45"/></svg>
${arteCacho}
<div class="logo">${logo}</div>
<p class="sobre">Reunião do Ministério de Música</p>
<h1>${f.titulo}</h1>
<p class="texto">Se você deseja servir cantando, tocando, no som ou na mídia, venha conversar com a gente.</p>
<div class="quando"><b>16 de janeiro, 15h</b><span>Sábado, na igreja</span></div>
</body></html>`;

const formatos = [
  { nome: 'projecao-1920x1080', w: 1920, h: 1080, titulo: 'Há um lugar<br>para você<br>servir', css: `
    .logo{left:110px;top:84px;height:84px} .cacho{height:1560px;left:1000px;top:-540px}
    .sobre{left:114px;top:262px;font-size:34px} h1{left:108px;top:316px;font-size:138px}
    .texto{left:114px;top:766px;width:800px;font-size:33px;line-height:1.4}
    .quando{left:114px;top:884px;padding-left:28px;font-size:34px} .quando b{font-size:70px;margin-bottom:6px}` },
  { nome: 'whatsapp-1080x1350', w: 1080, h: 1350, titulo: 'Há um lugar<br>para você<br>servir', css: `
    .logo{left:72px;top:64px;height:76px} .cacho{height:1080px;left:478px;top:236px}
    .sobre{left:76px;top:206px;font-size:32px} h1{left:70px;top:256px;font-size:104px}
    .texto{left:76px;top:640px;width:370px;font-size:32px;line-height:1.4}
    .quando{left:76px;top:1080px;padding-left:24px;font-size:34px} .quando b{font-size:56px;margin-bottom:8px}` },
];
(async () => {
  const b = await chromium.launch();
  for (const f of formatos) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    console.log(f.nome, await p.evaluate(() => [...document.fonts].filter(x => x.status === 'loaded').map(x => x.family + x.weight).join()));
    await p.screenshot({ path: path.join(__dirname, f.nome + '.png') });
  }
  await b.close();
})();
