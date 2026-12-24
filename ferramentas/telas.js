// Mede e fotografa as telas de um capítulo já gerado. Uso: node telas.js <raiz> <slug> <saida>
const { chromium } = require('playwright');
(async () => {
  const [, , raiz, slug, saida] = process.argv;
  const b = await chromium.launch({ channel: 'msedge' });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  const erros = [];
  p.on('pageerror', e => erros.push('script: ' + e.message));
  const base = 'file:///' + raiz + '/docs/';
  await p.goto(base + 'apresentacao/capitulos/' + slug + '.html');
  await p.waitForFunction(() => window.Reveal && Reveal.isReady());
  await p.evaluate(() => Reveal.configure({ transition: 'none', fragments: false }));
  const n = await p.evaluate(() => Reveal.getTotalSlides());
  for (let i = 0; i < n; i++) {
    await p.evaluate(i => { const s = Reveal.getSlides()[i], x = Reveal.getIndices(s); Reveal.slide(x.h, x.v); }, i);
    await p.waitForTimeout(1100);
    const r = await p.evaluate(() => {
      const s = Reveal.getCurrentSlide();
      let h = 0, w = 0;
      // caixa real de cada filho (SVG não tem offsetTop), convertida para a escala do slide
      const topo = s.getBoundingClientRect().top, escala = Reveal.getScale();
      for (const c of s.children) {
        const r = c.getBoundingClientRect();
        if (r.height) h = Math.max(h, Math.round((r.bottom - topo) / escala));
        w = Math.max(w, c.scrollWidth || 0);
      }
      const quebradas = [...s.querySelectorAll('img')].filter(i => !i.naturalWidth).map(i => i.getAttribute('src') || i.dataset.src);
      return { t: (s.querySelector('h1,h2') || {}).textContent, h, w, quebradas };
    });
    const ruim = r.h > 690 || r.w > 1290;
    console.log(i + 1, ruim ? 'ESTOURA' : 'ok', r.h, r.t, r.quebradas.length ? 'IMAGEM QUEBRADA ' + r.quebradas : '');
    await p.screenshot({ path: `${saida}/s${String(i + 1).padStart(2, '0')}.png` });
  }
  await p.setViewportSize({ width: 1280, height: 900 });
  await p.goto(base + 'capitulos/' + slug + '.html');
  await p.waitForTimeout(900);
  await p.screenshot({ path: `${saida}/livro.png`, fullPage: true });
  await p.setViewportSize({ width: 390, height: 800 });
  await p.waitForTimeout(400);
  console.log('celular, largura da página:', await p.evaluate(() => document.documentElement.scrollWidth), '(esperado 390)');
  console.log('erros:', erros.length ? erros : 'nenhum');
  await b.close();
})();
