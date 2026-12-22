// Runtime English check: the pages the build writes are covered by en_gate, but the cards and the bank list
// are built in the browser by app.js. This opens the staged home in English, types an amount, filters the
// variable-rate products and walks four banks, and fails if any Arabic reaches the screen.
// 21 Dec 2026 (review team, via main): the gate covered generated pages only, so a card string missing from
// the translation map shipped Arabic onto an English page unnoticed.
const puppeteer = require('/tmp/gh/node_modules/puppeteer-core');
const PORT = process.env.PORT || '8211';
const BANKS = (process.env.BANKS || 'SCB,BM,HDB,FAB').split(',');

const AR = /[\u0600-\u06FF]/;

(async () => {
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/google-chrome',
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 1000 });
  await page.evaluateOnNewDocument(() => { try { localStorage.setItem('eb_lang', 'en'); } catch (e) {} });
  await page.goto(`http://127.0.0.1:${PORT}/preview/index.html`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await new Promise(r => setTimeout(r, 3500));

  const problems = [];

  const opts = await page.evaluate(() => {
    const s = document.querySelector('#bank-select');
    if (!s) return [];
    return [...s.options].filter(o => /[\u0600-\u06FF]/.test(o.textContent)).map(o => o.textContent.trim());
  });
  opts.forEach(o => problems.push('bank list: ' + o));

  await page.evaluate(() => {
    const i = document.querySelector('#amount-input');
    if (i) { i.focus(); i.value = '100000'; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); i.blur(); }
  });
  await new Promise(r => setTimeout(r, 1200));
  await page.evaluate(() => { const b = document.querySelector('.filter-rate-btn[data-rate="variable"]'); if (b) b.click(); });
  await new Promise(r => setTimeout(r, 1500));

  for (const bank of BANKS) {
    await page.evaluate((bk) => {
      const s = document.querySelector('#bank-select');
      if (s) { s.value = bk; s.dispatchEvent(new Event('change', { bubbles: true })); if (window.__bankPick) window.__bankPick(bk); }
    }, bank);
    await new Promise(r => setTimeout(r, 1800));
    for (let k = 0; k < 10; k++) {
      await page.evaluate(() => { const m = document.querySelector('.cb-more'); if (m) m.click(); });
      await new Promise(r => setTimeout(r, 250));
    }
    const hits = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll('#products-grid article[id^="card-"]').forEach(a => {
        const t = a.innerText || '';
        const m = t.match(/[\u0600-\u06FF][^\n]{0,80}/g) || [];
        if (m.length) out.push(a.id + ': ' + m.slice(0, 2).join(' | '));
      });
      return out;
    });
    hits.forEach(h => problems.push(bank + ' ' + h));
  }

  // 22 Dec 2026 (Mohamed, via main): the explainer carries no caption track and no sentence about sound. The
  // box is the video alone; anything visible added to it has to be asked for. A fresh page, because the bank
  // walk above typed an amount, which hands the explainer's slot to the cards.
  const page3 = await browser.newPage();
  await page3.setViewport({ width: 1280, height: 1000 });
  await page3.evaluateOnNewDocument(() => { try { localStorage.setItem('eb_lang', 'en'); } catch (e) {} });
  await page3.goto(`http://127.0.0.1:${PORT}/preview/index.html`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await new Promise(r => setTimeout(r, 3500));
  const explainerProblems = await page3.evaluate(() => {
    const out = [];
    const pe = document.getElementById('products-empty');
    const v = pe && pe.querySelector('video');
    if (!v) { out.push('explainer: no video box on a fresh English page'); return out; }
    if (v.querySelector('track')) out.push('explainer: a <track> is attached to the video');
    if (/no sound|بدون صوت/i.test(v.getAttribute('aria-label') || '')) out.push('explainer: the video label talks about sound');
    if (pe.querySelector('.pe-note, .pe-caption')) out.push('explainer: an extra note element is on the box');
    if (/no sound|بدون صوت/i.test(pe.innerText || '')) out.push('explainer: the box prints a sentence about sound');
    return out;
  });
  await page3.close();
  explainerProblems.forEach(p => problems.push(p));

  await browser.close();
  if (problems.length) {
    console.log('EN RUNTIME GATE STOP: Arabic on the English page in ' + problems.length + ' place(s)');
    problems.slice(0, 15).forEach(p => console.log('   ' + p));
    process.exit(1);
  }
  console.log('en runtime gate OK: no Arabic in the bank list or the cards (' + BANKS.join(', ') + ')');
})().catch(e => { console.error('EN RUNTIME GATE ERROR', e.message); process.exit(2); });
