// Renders presentation/endsem/index.html to slides/NN.png (1920x1080) and EndSem_Presentation.pdf.
// Run from the repo root: node presentation/endsem/export.js
const { chromium } = require(process.env.ENDSEM_PLAYWRIGHT || 'playwright');
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');

(async () => {
  const dir = __dirname;
  const url = pathToFileURL(path.join(dir, 'index.html')).href;
  const out = path.join(dir, 'slides');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({
    executablePath: process.env.ENDSEM_CHROMIUM,
    args: process.env.ENDSEM_SINGLE_PROCESS ? ["--single-process", "--disable-gpu"] : [],
  });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto(url);
  await page.evaluate(() => document.body.classList.add('export'));
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(img => img.decode()));
  });
  const n = await page.evaluate(() => document.querySelectorAll('.slide').length);
  for (let i = 0; i < n; i++) {
    await page.evaluate(k => show(k), i);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(out, String(i + 1).padStart(2, '0') + '.png') });
  }
  const notes = await page.evaluate(() => [...document.querySelectorAll('.slide')].map(s => {
    const h = s.querySelector('h1, h2, .ttl');
    return { title: h ? h.textContent.replace(/\s+/g, ' ').trim() : '', notes: s.querySelector('.notes').textContent.trim().split('\n').map(line => line.trim()).join('\n') };
  }));
  fs.writeFileSync(path.join(out, 'notes.json'), JSON.stringify(notes, null, 1));
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: path.join(dir, 'EndSem_Presentation.pdf'), width: '1920px', height: '1080px',
                   printBackground: true, preferCSSPageSize: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await browser.close();
  console.log(`rendered ${n} slides`);
})().catch(error => {
  console.error(error);
  process.exit(1);
});
