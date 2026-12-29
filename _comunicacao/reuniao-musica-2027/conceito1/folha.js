// Conceito 1, "A mesma canção, quatro jeitos de servir": gera a folha de ensaio e a fita (texturas usadas por cena.py).
// Uso: node conceito1/folha.js PASTA_DE_SAIDA
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const out = process.argv[2] || __dirname;
const logo = fs.readFileSync(path.join(__dirname, '../../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '');
const n = (c, x, y, t, r = 0, s = 1) => `<i class="n ${c}" style="left:${x}em;top:${y}em;transform:rotate(${r}deg);font-size:${s}em">${t}</i>`;
const svg = (c, x, y, w, h, vb, d) => `<svg class="r ${c}" style="left:${x}em;top:${y}em;width:${w}em;height:${h}em" viewBox="${vb}" preserveAspectRatio="none">${d.map(p => `<path d="${p}" vector-effect="non-scaling-stroke"/>`).join('')}</svg>`;
const w = (t, ...a) => `<span class="w">${t}${a.join('')}</span>`;
const circulo = 'M22 12 C 50 -2 92 6 97 48 C 101 88 60 100 34 95 C 6 90 -3 55 8 28 C 14 14 30 6 52 4';
const P = {
  servi: w('Servi', n('toca', .1, -.62, 'G', -4, .5)),
  senhor: w('Senhor', n('toca', .9, -.64, 'D/F#', -3, .5)),
  alegria: w('alegria,', n('toca', .15, -.6, 'Em', -5, .5), svg('voz', -.12, 1.10, 3.1, .22, '0 0 100 20', ['M2 10 C 30 7 60 3 98 1', 'M2 10 C 30 13 60 17 98 19'])),
  apres: w('apresentai-vos', n('toca', .1, -.6, 'C', -4, .5)),
  dele: w('dele', svg('proj', -.16, .02, 2.1, 1.25, '0 0 100 100', [circulo])),
  cantico: w('cântico.', n('toca', 1.2, -.62, 'G', -4, .5)),
};
const folhas = {
  whatsapp: { W: 1600, H: 2000, fs: 190, corpo: `
    <p style="top:300px">${P.servi} ao ${P.senhor}</p>
    <p style="top:575px">com ${P.alegria}</p>
    <p style="top:850px">${P.apres}</p>
    <p style="top:1125px">diante ${P.dele}</p>
    <p style="top:1400px">com ${P.cantico}</p>`,
    notas: `<b class="voz" style="left:1160px;top:655px;transform:rotate(-5deg)">voz: crescer<br>juntos aqui</b>
    <b class="proj" style="left:1105px;top:1130px;transform:rotate(-3deg)">projeção:<br>próximo slide</b>
    <b class="som" style="left:1215px;top:1395px;font-size:76px;transform:rotate(-4deg)">som: abrir<br>mic do coral</b>` },
  projecao: { W: 2600, H: 1462, fs: 182, corpo: `
    <p style="top:225px">${P.servi} ao ${P.senhor}</p>
    <p style="top:505px">com ${P.alegria} ${P.apres}</p>
    <p style="top:800px">diante ${P.dele} com ${P.cantico}</p>`,
    notas: `<b class="toca" style="left:1500px;top:262px;font-size:80px;transform:rotate(-3deg)">violão: capo na 2ª casa</b>
    <b class="voz" style="left:870px;top:716px;font-size:80px;transform:rotate(-2deg)">voz: crescer juntos aqui</b>
    <b class="proj" style="left:560px;top:1030px;font-size:86px;transform:rotate(-2deg)">projeção: próximo slide</b>
    <b class="som" style="left:2145px;top:800px;font-size:76px;transform:rotate(-4deg)">som: abrir<br>mic do coral</b>` },
};
const css = `*{margin:0;box-sizing:border-box}body{position:relative;overflow:hidden;background:#F4ECDA;color:#1d1a16}
p{position:absolute;left:120px;white-space:nowrap;font-family:'Libre Caslon Text',serif;letter-spacing:-.025em;line-height:1.2}
.w{position:relative;display:inline-block}.n,b{position:absolute;font-style:normal;white-space:nowrap;line-height:1.02}.r{position:absolute;fill:none;stroke-width:8;stroke-linecap:round;stroke-linejoin:round;overflow:visible}
.toca{color:#1F47A8;stroke:#1F47A8;font-family:Kalam;font-weight:700}.n.toca{line-height:1;font-size:1em}
.voz{color:#C2202E;stroke:#C2202E;font-family:Caveat;font-weight:700}.proj{color:#7A3E9A;stroke:#7A3E9A;font-family:'Covered By Your Grace';font-weight:400}.som{color:#1E7A3C;stroke:#1E7A3C;font-family:'Gochi Hand';font-weight:400}
b{font-size:82px}
.cab{position:absolute;left:124px;top:104px;font:italic 46px 'Libre Caslon Text'}.logo{position:absolute;right:110px;top:84px;height:96px}.logo svg{height:100%}`;
const fontes = '<link href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital@0;1&family=Kalam:wght@700&family=Caveat:wght@700&family=Covered+By+Your+Grace&family=Gochi+Hand&family=Manrope:wght@600;800&display=block" rel="stylesheet">';
(async () => {
  const b = await chromium.launch();
  for (const [k, f] of Object.entries(folhas)) {
    const p = await b.newPage({ viewport: { width: f.W, height: f.H }, deviceScaleFactor: 1.5 });
    await p.setContent(`<meta charset="utf-8">${fontes}<style>${css}p{font-size:${f.fs}px}</style><div class="cab">Salmo 100.2</div><div class="logo">${logo}</div>${f.corpo}${f.notas}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, `folha-${k}.png`) });
  }
  const p = await b.newPage({ viewport: { width: 1500, height: 330 }, deviceScaleFactor: 1.5 });
  await p.setContent(`<meta charset="utf-8">${fontes}<style>*{margin:0}body{background:#1F3A17;color:#FFF3DC;font-family:Manrope;padding:30px 64px;overflow:hidden}h1{font-size:104px;font-weight:800;letter-spacing:-.045em;line-height:1.05}h2{font-size:46px;font-weight:600;letter-spacing:-.01em;margin-top:8px;white-space:nowrap}</style><h1>16 de janeiro, sábado, 15h</h1><h2>Reunião do Ministério de Música, na igreja</h2><h2>Na voz, nos instrumentos, no som ou na projeção: venha servir!</h2>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'faixa.png') });
  await b.close();
})();
