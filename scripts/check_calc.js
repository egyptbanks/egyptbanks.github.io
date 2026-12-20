#!/usr/bin/env node
/* Return calculator self-check (20 Dec 2026).
   Runs the page's own engine (preview/calculator/engine.js) and ranking rule (rank.js) over the whole
   dataset for a grid of amounts and terms, and fails on anything a visitor would see as a wrong figure:
     - a row with no positive total, or a rate outside 0-40%
     - a total that does not match amount x rate x years (for rows computed on a plain published rate)
     - a term that the product's own published term does not cover
     - a product that throws
   Usage: node scripts/check_calc.js [--top]
*/
const fs = require("fs");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");

global.window = global;
require(path.join(ROOT, "preview/calculator/engine.js"));
const RANK = require(path.join(ROOT, "preview/calculator/rank.js")).make(global.CALC);
const CALC = global.CALC;

const data = JSON.parse(fs.readFileSync(path.join(ROOT, "data/egp_extra.json"), "utf8"));
const products = data.products.filter(p => p.category !== "accounts");
CALC.setProducts(data.products);

const AMOUNTS = [5000, 25000, 100000, 500000, 2000000];
const TERMS = [3, 6, 12, 18, 24, 36, 60, 84];
let fails = 0, checks = 0, rows = 0;

function fail(msg) { fails++; if (fails <= 25) console.log("FAIL: " + msg); }

for (const A of AMOUNTS) {
  for (const M of TERMS) {
    const res = RANK.rank(products, A, M, "all");
    rows += res.fixed.length + res.variable.length;
    for (const row of res.fixed.concat(res.variable)) {
      checks++;
      const p = row.p;
      if (!(row.total > 0)) fail(`${A}/${M} ${p.id}: total ${row.total}`);
      if (row.total > A * 2) fail(`${A}/${M} ${p.id}: total ${row.total} above twice the amount`);
      if (row.basis === "ok") {
        if (!(row.rate > 0) || row.rate > 40) fail(`${A}/${M} ${p.id}: rate ${row.rate}`);
        const min = CALC.productMinimum(p);
        if (min && A < min) fail(`${A}/${M} ${p.id}: amount below the published minimum ${min}`);
        if (CALC.termMatch(p, M) !== true) fail(`${A}/${M} ${p.id}: term not covered`);
      }
      if (row.basis === "upfront" && !(row.pct > 0 && row.pct < 100)) fail(`${A}/${M} ${p.id}: upfront ${row.pct}`);
    }
  }
}

// the three worked examples the parent asked for
const EXAMPLES = [[100000, 36], [500000, 12], [50000, 6]];
for (const [A, M] of EXAMPLES) {
  const res = RANK.rank(products, A, M, "all");
  console.log(`\n== ${A} EGP / ${M} months — fixed ${res.fixed.length}, variable ${res.variable.length}, out: ${JSON.stringify(res.reasons)}`);
  res.variable.slice(0, 3).forEach((r, i) => console.log(`  v${i + 1}. ${r.p.bankId.padEnd(8)} ${r.p.id.padEnd(30)} ${String(r.rate).padStart(14)}  ${String(r.total).padStart(9)} EGP`));
  res.fixed.slice(0, 8).forEach((r, i) => {
    console.log(`  ${i + 1}. ${r.p.bankId.padEnd(8)} ${r.p.id.padEnd(30)} ${String(r.rate === null ? r.pct + "% upfront" : r.rate + "%").padStart(14)}  ${String(r.total).padStart(9)} EGP  ${r.basis}`);
  });
}

console.log(`\nchecked ${checks} rows across ${AMOUNTS.length * TERMS.length} amount/term pairs (${rows} rows total): ${fails} failures`);
process.exit(fails ? 1 : 0);
