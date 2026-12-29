// Aplica o texto sobre a cena do conceito 2. Uso: node conceito2/texto.js PASTA_DA_CENA PASTA_DE_SAIDA PREFIXO_DA_CENA
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [ent, sai, pre] = process.argv.slice(2);
const logo = fs.readFileSync(path.join(__dirname, '../../../assets/img/logo-horizontal-colorida.svg'), 'utf8').replace(/<\?xml[^>]*>/, '').replace(/ width="[\d.]+" height="[\d.]+"/, '').replace(/fill="#[0-9a-fA-F]{6}"/g, 'fill="#FFFFFF"');
const artes = [
  { n: 'projecao', w: 1920, h: 1080, css: `.bloco{left:478px;top:520px;width:950px}.v{font-size:98px}.d{font-size:58px;margin-top:30px}.s{font-size:31px;margin-top:10px}.logo{height:62px;left:478px;top:838px}` },
  { n: 'whatsapp', w: 1080, h: 1350, css: `.bloco{left:72px;top:648px;width:900px}.v{font-size:88px}.d{font-size:64px;margin-top:34px}.s{font-size:32px;margin-top:12px}.logo{height:64px;left:72px;top:1000px}` }];
(async () => {
  const b = await chromium.launch();
  for (const f of artes) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h } });
    const img = fs.readFileSync(path.join(ent, `${pre}${f.n}.png`)).toString('base64');
    await p.setContent(`<meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital@0;1&family=Manrope:wght@600;800&display=block" rel="stylesheet">
    <style>*{margin:0}body{width:${f.w}px;height:${f.h}px;position:relative;overflow:hidden;color:#FFF5E0;font-family:Manrope}img{width:100%;height:100%}.bloco,.logo{position:absolute}.logo svg{height:100%}
    .v{font-family:'Libre Caslon Text';letter-spacing:-.03em;line-height:1.05;white-space:nowrap;text-shadow:0 3px 10px rgba(10,30,5,.35)}.v small{font-family:Manrope;font-weight:600;font-size:.27em;letter-spacing:0;margin-left:.6em}.d{font-weight:800;letter-spacing:-.035em;line-height:1.1;color:#FFD488}.s{font-weight:600;line-height:1.4}${f.css}</style>
    <img src="data:image/png;base64,${img}"><div class="bloco"><p class="v">ao Senhor com alegria</p><p class="d">16 de janeiro, sábado, 15h</p><p class="s">Reunião do Ministério de Música, na igreja.<br>Na voz, nos instrumentos, no som${f.w < 1200 ? '<br>' : ' '}ou na projeção: venha servir!</p></div><div class="logo">${logo}</div>`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(sai, `conceito2-${f.n}.png`) });
  }
  await b.close();
})();
