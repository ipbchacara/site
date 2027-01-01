// Gera antes-do-amem.mp4 (1920×1080, 30 qps, 60 s) e antes-do-amem.png a partir de antes-do-amem.html.
// Uso: node _comunicacao/projecao/exportar-antes-do-amem.js   (precisa do Playwright e do ffmpeg)
// Só quadros avulsos: node exportar-antes-do-amem.js --quadros 5,20,30 pasta/
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const QPS = 30, DURACAO = 60, ABAS = 4, CAPA = 6;
(async () => {
  const arq = n => path.join(__dirname, n);
  const browser = await chromium.launch();
  const abre = async () => { const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => { console.error(e); process.exit(1); }); await p.goto('file://' + arq('antes-do-amem.html') + '?exportar'); await p.evaluate(() => window.pronto); return p; };
  const tira = async (p, t, tipo = 'image/jpeg') => Buffer.from(await p.evaluate(([t, tipo]) => { quadro(t); return document.getElementById('c').toDataURL(tipo, .96).split(',')[1]; }, [t, tipo]), 'base64');
  const i = process.argv.indexOf('--quadros');
  if (i > 0) {
    const p = await abre(), pasta = process.argv[i + 2];
    for (const t of process.argv[i + 1].split(',')) fs.writeFileSync(path.join(pasta, `q-${t}.jpg`), await tira(p, +t));
    return browser.close();
  }
  const abas = await Promise.all(Array.from({ length: ABAS }, abre));
  fs.writeFileSync(arq('antes-do-amem.png'), await tira(abas[0], CAPA, 'image/png'));
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', QPS, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '10M', '-bufsize', '20M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', arq('antes-do-amem.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = new Promise(r => ff.on('close', r));
  for (let q = 0; q < QPS * DURACAO; q += ABAS) {
    const lote = await Promise.all(abas.map((p, k) => q + k < QPS * DURACAO ? tira(p, (q + k) / QPS) : null));
    for (const b of lote) if (b && !ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r));
    if (q % 300 === 0) console.log(q);
  }
  ff.stdin.end(); await fim; await browser.close();
})();
