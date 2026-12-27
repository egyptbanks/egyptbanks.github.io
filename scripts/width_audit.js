// Horizontal-overflow audit: every page handed in PAGES_FILE is opened at a phone width and refused if it
// is wider than the screen. 22 Dec 2026 (Mohamed, via main): the English category pages shipped at
// 481-587px on a 390px phone because the tier lines inside the mobile cards could not wrap, and nothing
// measured the rendered width. width_gate.py decides which pages still need measuring.
const fs = require('fs');
const puppeteer = require('/tmp/gh/node_modules/puppeteer-core');

const PORT = process.env.PORT || '8213';
const WIDTH = parseInt(process.env.WIDTH || '390', 10);
const WORKERS = parseInt(process.env.WORKERS || '12', 10);
const PAGES_FILE = process.env.PAGES_FILE;
const pages = fs.readFileSync(PAGES_FILE, 'utf8').split('\n').map(s => s.trim()).filter(Boolean);

(async () => {
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/google-chrome',
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  });
  const bad = [];
  let next = 0;
  const base = `http://127.0.0.1:${PORT}`;
  const t0 = Date.now();

  async function worker() {
    const page = await browser.newPage();
    await page.setViewport({ width: WIDTH, height: 900 });
    await page.setRequestInterception(true);
    page.on('request', req => {
      const t = req.resourceType();
      if (t === 'image' || t === 'media' || t === 'font') return req.abort();
      return req.continue();
    });
    for (;;) {
      const i = next++;
      if (i >= pages.length) break;
      const p = pages[i];
      const lang = p.indexOf('/en/') === 0 ? 'en' : 'ar';
      try {
        await page.evaluateOnNewDocument(l => { try { localStorage.setItem('eb_lang', l); } catch (e) {} }, lang);
        // 27 Dec 2026: a navigation timeout under load failed the whole publish on 2-5 random pages per run
        // (a different set each time, all of which pass when measured alone). A timeout is not a width
        // finding, so the page is measured once more with a longer budget before it counts as a failure.
        for (let _try = 1; ; _try++) {
          try {
            await page.goto(base + p, { waitUntil: 'domcontentloaded', timeout: _try === 1 ? 20000 : 45000 });
            break;
          } catch (e) {
            if (!/Timeout|net::ERR_ABORTED/.test(String(e)) || _try >= 2) throw e;
            await new Promise(r => setTimeout(r, 800));
          }
        }
        const r = await page.evaluate(() => {
          const cw = document.documentElement.clientWidth;
          const sw = document.documentElement.scrollWidth;
          let detail = null;
          if (sw > cw + 1) {
            detail = [...document.querySelectorAll('body *')]
              .filter(el => el.getBoundingClientRect().right > cw + 2)
              .slice(0, 3)
              .map(el => ({ tag: el.tagName, cls: String(el.className || '').slice(0, 40), text: (el.innerText || '').slice(0, 40) }));
          }
          return { cw, sw, detail };
        });
        if (r.sw > r.cw + 1) bad.push({ page: p, client: r.cw, scroll: r.sw, widest: r.detail });
      } catch (e) {
        const msg = String(e);
        // a page that navigates while we measure is a redirect page: not a layout problem
        if (!/Execution context was destroyed|ERR_ABORTED/.test(msg)) bad.push({ page: p, error: msg.slice(0, 140) });
      }
    }
    await page.close();
  }

  await Promise.all(Array.from({ length: Math.min(WORKERS, pages.length) }, worker));
  await browser.close();
  const secs = ((Date.now() - t0) / 1000).toFixed(1);
  if (bad.length) {
    console.log(`width gate FAILED: ${bad.length} of ${pages.length} pages are wider than ${WIDTH}px (${secs}s)`);
    for (const b of bad.slice(0, 25)) {
      console.log(' -', b.page, b.scroll ? `scrollWidth ${b.scroll} > ${b.client}` : b.error, b.widest ? JSON.stringify(b.widest[0]) : '');
    }
    process.exit(1);
  }
  console.log(`width gate OK: ${pages.length} pages fit ${WIDTH}px (${secs}s)`);
})();
