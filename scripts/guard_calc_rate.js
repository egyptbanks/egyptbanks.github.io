#!/usr/bin/env node
/* Headline-rate guard (1 Jan 2027, Mohamed via main).

   «احنا كنا ظبطنا دي قبل كده ورجعت تاني»: on 28 Dec the card badge was made to follow the payout frequency
   the visitor picks, but the pick only repainted the expected-return box, so «العائد على مبلغك» kept the
   default frequency's rate while the money moved (شهادة القمة: 18.75% in the badge, 18,850 EGP on the
   quarterly pick). This gate fails the build when

     1. the rate the card prints for a payout frequency differs from the rate the calculator uses for it,
     2. a product's calculator rate changes with the frequency while the card publishes one fixed rate,
     3. the two pieces that make the badge follow the pick disappear: payPick's card repaint, and the badge
        reading the frequency the visitor chose.

   It runs the site's own engine (preview/calculator/engine.js), so the figures here are the figures the page
   computes. Usage: node scripts/guard_calc_rate.js [--verbose]                                   */
const fs = require("fs");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");
const VERBOSE = process.argv.includes("--verbose");

global.window = global;
require(path.join(ROOT, "preview/calculator/engine.js"));
const CALC = global.CALC;

// data/products.json is a projection: it carries the published fields but not the calculator-only ones
// (payTable, calcMax, excessRef, tierMin, pickPayout). The page reads the full rows, so the gate reads them too -
// otherwise a product whose rates live in payTable would be checked on an empty table and pass for the wrong reason.
const products = JSON.parse(fs.readFileSync(path.join(ROOT, "data/products.json"), "utf8")).products;
const FULL = {};
for (const f of ["knowledge_base", "egp_extra", "usd", "fx"]) {
  const fp = path.join(ROOT, "data", f + ".json");
  if (!fs.existsSync(fp)) continue;
  for (const row of (JSON.parse(fs.readFileSync(fp, "utf8")).products || [])) {
    if (!row || !row.id) continue;
    if (!FULL[row.id]) FULL[row.id] = row;
  }
}
for (const p of products) {
  const full = FULL[p.id];
  if (!full) continue;
  for (const k of ["payTable", "calcMax", "excessRef", "tierMin", "pickPayout", "calcNA", "atMaturity", "segmentPick", "yearTiers"])
    if (full[k] !== undefined && p[k] === undefined) p[k] = full[k];
}
CALC.setProducts(products);

const PAY_CODE = CALC.PAY_CODE;
const EPS = 0.005;

function firstNumber(s) {
  const m = String(s == null ? "" : s).match(/\d+(?:\.\d+)?/);
  return m ? parseFloat(m[0]) : null;
}
// the same map the engine builds: a rate per payout code, from tiers and payTable
function rateMap(item) {
  const out = {};
  (item.tiers || []).forEach(t => {
    const rs = CALC.tierRates(t);
    if (!rs) return;
    rs.forEach(x => {
      const c = PAY_CODE[x.k];
      if (c && (out[c] === undefined || x.r > out[c])) out[c] = x.r;
    });
  });
  (item.payTable || []).forEach(r => Object.keys(r.rates || {}).forEach(c => {
    const v = Number(r.rates[c]);
    if (Number.isFinite(v) && (out[c] === undefined || v > out[c])) out[c] = v;
  }));
  return out;
}

const fails = [];
let checked = 0, products_checked = 0;

let skippedNA = 0;
for (const p of products) {
  // a product whose calculator is switched off (معدل استرشادي / أساس غير منشور) promises no figure, so there is
  // no printed-rate/calculated-rate pair to compare. The card keeps «غير متاح في المصدر».
  if (p.calcNA) { skippedNA++; continue; }
  const o = CALC.payOptions(p);
  if (!o.list.length || o.list.length < 2) continue;
  products_checked++;
  const map = rateMap(p);
  const rows = [];
  for (const x of o.list) {
    let row = null;
    for (const A of [1000000, 100000]) {
      CALC.clearSel();
      CALC.setAmount(A);
      CALC.setPay(p.id, x.code);
      if (o.mode === "rows") CALC.setTier(p.id, x.i);
      let est = null;
      try { est = CALC.expectedReturn(p, A); } catch (e) { est = null; }
      const used = (est && est.rate !== null && est.rate !== undefined && Number.isFinite(Number(est.rate))) ? Number(est.rate) : null;
      if (used === null) continue;             // the card declines to apply a rate at this amount
      checked++;
      let shown;
      if (o.mode === "rows") shown = firstNumber(p.tiers[x.i].rate);
      else if (o.mode === "rates") shown = (map[x.code] === undefined ? null : map[x.code]);
      else shown = (Number.isFinite(Number(p.headlineRate)) ? Number(p.headlineRate) : null);
      // one amount per frequency: the band-tiered accounts move the rate with the amount, not the frequency
      row = { code: x.code, used, shown };
      break;
    }
    if (row) rows.push(row);
  }
  // the badge prints a published figure: a payout row's own rate, or the card's one headline rate. A rate map
  // built out of balance bands is not a printed per-frequency rate, so only the payout-row case is compared.
  const payoutRows = (p.tiers || []).filter(t => CALC.tierKind(t) === "payout");
  for (const r of rows) {
    const comparable = (o.mode === "rows") || (o.mode === "rates" && payoutRows.length > 0);
    if (!comparable || r.shown === null) continue;
    if (Math.abs(r.used - r.shown) > EPS) {
      fails.push(`${p.bankId}/${p.id} ${r.code}: card prints ${r.shown}% but the calculator uses ${r.used}%`);
    }
  }
  const usedSet = [...new Set(rows.map(r => r.used.toFixed(4)))];
  const shownSet = [...new Set(rows.map(r => (r.shown === null ? "null" : Number(r.shown).toFixed(4))))];
  // a card that publishes ONE rate (no per-frequency cell anywhere) must not have a calculator that quietly
  // uses a different rate per frequency: that is the «18.75% in the badge, 18,850 on the quarterly pick» shape.
  const hasPerFreqCell = Object.keys(rateMap(p)).length > 0;
  if (o.mode === "same" && !hasPerFreqCell && usedSet.length > 1 && shownSet.length === 1) {
    fails.push(`${p.bankId}/${p.id}: the rate changes with the frequency (${usedSet.join(" / ")}) but the card prints one fixed rate (${shownSet[0]})`);
  }
  if (VERBOSE && rows.length) {
    console.log(`${p.bankId.padEnd(8)} ${p.id.padEnd(28)} ${o.mode.padEnd(6)} ` +
      rows.map(r => `${r.code}: shown ${r.shown}% / used ${r.used}%`).join("  |  "));
  }
}

// 2b. a capped account prints two rates on the badge (first part + the excess on the savings tiers), so both
// parts have to resolve for every payout frequency the base publishes. «لا عائد على هذا المبلغ» above a box that
// pays a return is the shape this stops.
const capped = products.filter(p => p.calcMax && p.excessRef);
for (const p of capped) {
  const o = CALC.payOptions(p);
  for (const x of (o.list.length ? o.list : [{ code: CALC.payDefault(p) }])) {
    CALC.clearSel();
    CALC.setAmount(200000);
    CALC.setPay(p.id, x.code);
    let est = null;
    try { est = CALC.expectedReturn(p, 200000); } catch (e) { est = null; }
    const st = est && est.state;
    if (st === "ok" && !est.excess) {
      fails.push(`${p.bankId}/${p.id} ${x.code}: the amount is capped at ${p.calcMax} but the excess (${p.excessRef}) resolved no rate`);
    } else if (st !== "ok" && st !== "freqna") {
      fails.push(`${p.bankId}/${p.id} ${x.code}: a capped account returned ${st} instead of a split figure`);
    }
  }
}
if (VERBOSE) console.log(`capped accounts checked: ${capped.map(p => p.id).join(", ") || "none"}`);

// 3. the two pieces that keep the badge in step with the pick
const app = fs.readFileSync(path.join(ROOT, "app.js"), "utf8");
const lazy = fs.readFileSync(path.join(ROOT, "app-lazy.js"), "utf8");
const pickBody = (app.match(/function payPick\s*\([^)]*\)\s*\{[\s\S]*?\n\s{8}\}/) || [""])[0];
if (!/repaintCard\s*\(/.test(pickBody)) {
  fails.push("app.js payPick no longer repaints the card: the badge would keep the previous frequency's rate");
}
if (!/pay-sel-\s*"?\s*\+\s*item\.id/.test(lazy)) {
  fails.push("app-lazy.js badge no longer reads the chosen payout frequency (pay-sel-<id>)");
}
// 1 Jan 2027: a const used before its own line is a TDZ error at runtime, and it shipped twice tonight - the badge
// block read _ex before the const _ex line and the home grid painted nothing. The order is checked here.
for (const [a, b, why] of [["const _ex = (", "const _lab", "the badge label reads _ex before it is declared"],
                           ["const _exHtml = _ex", "const head =", "the head reads _exHtml before it is declared"]]) {
  const i = lazy.indexOf(a), j = lazy.indexOf(b);
  if (i < 0 || j < 0 || i > j) fails.push(`app-lazy.js: ${why} (${a} must come before ${b})`);
}

if (fails.length) {
  console.log("CALC-RATE GATE FAILED: the printed rate and the calculated rate disagree.");
  [...new Set(fails)].slice(0, 30).forEach(f => console.log("  " + f));
  if (fails.length > 30) console.log(`  ... and ${fails.length - 30} more`);
  process.exit(1);
}
console.log(`calc-rate gate OK: ${products_checked} products with a payout choice, ${checked} rate checks, printed rate = calculated rate (${skippedNA} switched-off calculators skipped)`);
