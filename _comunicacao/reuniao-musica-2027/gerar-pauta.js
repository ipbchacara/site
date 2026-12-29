// Opção 2 (pauta musical) da arte da reunião do Ministério de Música, 16/01/2027.
// Uso: node _comunicacao/reuniao-musica-2027/gerar-pauta.js   (precisa do Playwright e de internet para as fontes)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const logoSvg = fs.readFileSync(path.join(__dirname, '../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '');
const icones = {
  Cantar: '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3M8 22h8"/>',
  Tocar: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
  Som: '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>',
  Mídia: '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
};
const base = (f) => `*{margin:0;box-sizing:border-box}body{width:${f.w}px;height:${f.h}px;overflow:hidden;position:relative}body>*{position:absolute}.logo svg{height:100%;display:block}`;

function pauta(f) {
  const { x0, passo, y0, vao, r } = f.pauta;
  const onda = (y) => `M-20 ${y} C ${f.w * .3} ${y - f.onda}, ${f.w * .65} ${y + f.onda}, ${f.w + 20} ${y - f.onda * .6}`;
  const linhas = [0, 1, 2, 3, 4].map(i => `<path d="${onda(y0 + i * vao)}" fill="none" stroke="#253D1B" stroke-width="4"/>`).join('');
  const nomes = Object.keys(icones);
  const notas = f.pauta.alturas.map((a, i) => {
    const x = x0 + i * passo, y = y0 + a * vao, vazia = i === 4, sobe = a >= 2;
    const hx = sobe ? x + r - 5 : x - r + 5, k = r / 21;
    const haste = `<path d="M${hx} ${y}V${sobe ? y - r * 2.9 : y + r * 2.9}" stroke="${vazia ? '#BE1E2D' : '#253D1B'}" stroke-width="9" stroke-linecap="round" ${vazia ? 'stroke-dasharray="2 19"' : ''}/>`;
    return haste + (vazia
      ? `<circle cx="${x}" cy="${y}" r="${r}" fill="#F7F3EA" stroke="#BE1E2D" stroke-width="7" stroke-dasharray="2 17" stroke-linecap="round"/><text x="${x}" y="${y + r * .16}" text-anchor="middle" font-size="${r * .56}" fill="#BE1E2D">Você</text>`
      : `<circle cx="${x}" cy="${y}" r="${r}" fill="${i % 2 ? '#3F6005' : '#BE1E2D'}"/><g transform="translate(${x - 12 * k} ${y - 16.5 * k}) scale(${k})" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${icones[nomes[i]]}</g><text x="${x}" y="${y + r * .66}" text-anchor="middle" font-size="${r * .38}" fill="#fff">${nomes[i]}</text>`);
  }).join('');
  return `<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..700;1,9..144,400..700&family=Open+Sans:wght@400;600;700&display=block" rel="stylesheet">
<style>${base(f)}body{background:#F7F3EA;color:#253D1B;font-family:'Open Sans',sans-serif}
h1{font-family:Fraunces,serif;font-weight:600;line-height:.98;letter-spacing:-.025em}h1 em{color:#BE1E2D}
.data{font-family:Fraunces,serif;font-weight:600;line-height:1}svg.p{left:0;top:0}svg.p text{font-family:'Open Sans';font-weight:700}
${f.css}</style><body><svg class="p" width="${f.w}" height="${f.h}">${linhas}${notas}</svg>
<div class="logo">${logoSvg}</div><h1>${f.titulo}</h1>
<p class="data">16 de janeiro, 15h</p><p class="sub"><b>Reunião do Ministério de Música</b><br>Sábado, na igreja</p>
<p class="texto">${f.texto}</p></body></html>`;
}
const texto = 'Quer servir cantando, tocando, no som ou na mídia? Venha para a reunião.';
const artes = [
  { nome: 'pauta-projecao', fn: pauta, w: 1920, h: 1080, onda: 50, titulo: 'Falta você<br><em>nesta pauta.</em>', texto,
   pauta: { x0: 270, passo: 345, y0: 520, vao: 62, r: 88, alturas: [3, 1.5, 2.5, 1, 2] }, css: `
   .logo{right:110px;top:84px;height:88px}h1{left:104px;top:74px;font-size:150px}
   .data{left:110px;top:926px;font-size:76px}.sub{left:850px;top:914px;font-size:36px;line-height:1.4}.texto{display:none}` },
  { nome: 'pauta-whatsapp', fn: pauta, w: 1080, h: 1350, onda: 40, titulo: 'Falta você<br><em>nesta pauta.</em>', texto,
   pauta: { x0: 158, passo: 192, y0: 590, vao: 62, r: 82, alturas: [3.2, 1.2, 3, .9, 2.4] }, css: `
   .logo{left:72px;top:64px;height:84px}h1{left:68px;top:196px;font-size:138px}
   .texto{left:74px;top:1016px;width:860px;font-size:32px;line-height:1.4}.data{left:74px;top:1138px;font-size:82px}.sub{left:74px;top:1236px;font-size:30px;line-height:1.35}` },
];
(async () => {
  const b = await chromium.launch();
  for (const f of artes) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    await p.setContent(f.fn(f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(__dirname, f.nome + '.png') });
  }
  await b.close();
})();
