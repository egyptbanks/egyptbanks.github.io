# English calculator — plan and state (branch `feature/en-calculator`)

Goal (Mohamed, via main, 28 Dec 2026): the English home must carry the same calculator the Arabic home has,
built from ONE shared module, not a second copy. Preview before publish, with 390 px and 1280 px screenshots
showing a typed amount and a chosen bank.

## What is already in place on this branch
- `scripts/plan_section_en.html` — the Arabic `#plan-section` markup extracted from `scripts/base_index.html`
  with its static labels translated (heading, steps 2/3, hints, placeholders, Days/Months/Years, Clear term).
  Still Arabic inside: the option lists and the product-type / rate-type buttons (51 strings), because those
  are rebuilt by the module at runtime, not by the markup.

## The real blocker (measured, not guessed)
`app-lazy.js` writes Arabic text into the DOM while it renders: ~29 distinct strings in the planner area alone
(«جميع البنوك», «سنوياً», «جارٍ تحميل بيانات كل البنوك», «لا توجد منتجات مطابقة للفلاتر الحالية…», «المصدر:»,
«شرح من عندنا:», «غير مؤرخ», «قارن», «في المقارنة», «السنة الثانية», «المنتجات الإسلامية فقط», …).
Copying the markup alone would put Arabic on an English page — exactly what the English gate forbids.

## Steps for the next full run
1. Add a language table to `app-lazy.js`: `const T = {ar:{...}, en:{...}}` covering every string the planner
   renders, and `const LANG = document.documentElement.lang === "en" ? "en" : "ar"`. Replace the literals with
   `T[LANG].key`. Arabic output must stay byte-identical (diff the built AR home before/after).
2. Same for the number/date formatters (Arabic month names, «ج.م» unit, thousands separator) — one function,
   two languages.
3. English home (`en_home()` in `scripts/mk_pages.py`): include `tw.css`, `app-lazy.min.js` and the translated
   `#plan-section` (from `scripts/plan_section_en.html`), keeping the same ids so the module finds them.
4. Build the preview tree only (`mk_pages.py --all`), open `preview/en/` with puppeteer at 390 and 1280:
   type an amount, pick a bank, confirm results render and no Arabic appears in the visible text.
5. Report the logic differences that matter: default currency (EGP), excluded products (funds vs deposits),
   the tier-average ranking rule, and anything the Arabic panel does that the English one cannot.

## Rules that still apply
- Nothing publishes from this branch until main sees the screenshots.
- The Arabic page is the reference; the English one must match it, not the other way round.

## Four defects main saw in the 1280/390 preview (28 Dec, 16:31) — fix these in the next run
1. The unit after the amount box reads «م.ج» — on the English page it must read `EGP`.
2. The heading renders «Your investment details Instant filter» — two labels run together; give it one clear heading.
3. «4. Product type الادخاري / الاستثماري» — Arabic left inside an English label.
4. Numbering starts at «2. Amount to save or invest» — there is no 1. Match the Arabic numbering exactly.

And the preview must show a real result: amount typed, bank chosen, products listed with figures — not the
«جارٍ تحميل المنتجات الموثقة…» line.
