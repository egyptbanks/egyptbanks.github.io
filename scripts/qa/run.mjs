// run.mjs — يشغّل أسئلة الزوار على المحرك القديم والجديد ويطبع نسبة الإجابة.
// التشغيل: node scripts/qa/run.mjs [--full]
// كل سؤال مستقل يبدأ بسياق فارغ؛ الأسئلة المتتابعة (turns) تحتفظ بالسياق بين أدوارها.
import fs from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const ROOT = process.env.QA_ROOT || "/tmp/gh";

const kb = JSON.parse(fs.readFileSync(ROOT + "/data/knowledge_base.json", "utf8"));
const ex = JSON.parse(fs.readFileSync(ROOT + "/data/egp_extra.json", "utf8"));
const prods = new Map(kb.products.map(p => [p.id, p]));
for (const p of ex.products || []) prods.set(p.id, p);
for (const [id, ov] of Object.entries(ex.overrides || {})) if (prods.has(id)) Object.assign(prods.get(id), ov);
const banks = { ...(kb.banks || {}) };
for (const [id, b] of Object.entries(ex.banks || {})) banks[id] = { ...(banks[id] || {}), ...b };
globalThis.KNOWLEDGE_BASE = { ...kb, banks, products: [...prods.values()], funds: [...(kb.funds || []), ...(ex.funds || [])] };

globalThis.rankRate = p => {
  if (p.headlineRate === null || p.headlineRate === undefined) return -1;
  const a = Number(p.termAvgRate);
  return (p.termAvgRate !== null && p.termAvgRate !== undefined && isFinite(a)) ? a : Number(p.headlineRate);
};
globalThis.rankBasisText = () => "";
globalThis.fetch = async (url) => {
  const f = String(url).replace(/^\/data\//, "");
  return { ok: true, json: async () => JSON.parse(fs.readFileSync(ROOT + "/data/" + f, "utf8")) };
};

const QA = require(ROOT + "/assets/qa.js");
const oldAnswer = require(ROOT + "/scripts/qa/old_engine.js")({});

const questions = JSON.parse(fs.readFileSync(ROOT + "/scripts/qa/questions.json", "utf8"));
const strip = h => String(h || "").replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/\s+/g, " ").trim();
const ask = q => new Promise(r => QA.answer(q, r));

// بنوك ظهرت في روابط المنتجات داخل الجواب
function banksIn(html) {
  const out = new Set();
  for (const m of String(html).matchAll(/href="\/banks\/([a-z0-9]+)\//g)) out.add(m[1]);
  return [...out];
}

function verdict(expect, res) {
  const text = strip(res.html);
  const unanswered = res.kind === "unanswered" || /^غير متاح في المصدر/.test(text);
  const hasLinks = /href="\/banks\//.test(res.html) || /href="https?:/.test(res.html);
  let ok = true; const why = [];
  if (expect.answered === true && unanswered) { ok = false; why.push("لم يجب رغم وجود البيانات"); }
  if (expect.answered === false && !unanswered) { ok = false; why.push("أجاب بلا بيانات"); }
  if (expect.links && !hasLinks) { ok = false; why.push("بلا روابط"); }
  if (expect.must) for (const s of expect.must) if (!text.includes(s)) { ok = false; why.push("لا يذكر: " + s); }
  if (expect.mustNot) for (const s of expect.mustNot) if (text.includes(s)) { ok = false; why.push("يذكر ما لا يجب: " + s); }
  if (expect.onlyBank) {
    const seen = banksIn(res.html);
    const bad = seen.filter(b => b !== expect.onlyBank);
    if (bad.length) { ok = false; why.push("بنوك أخرى: " + bad.join(",")); }
  }
  if (expect.kind) {
    const kinds = Array.isArray(expect.kind) ? expect.kind : [expect.kind];
    if (!kinds.includes(res.kind)) { ok = false; why.push("نوع غير متوقع: " + res.kind); }
  }
  if (expect.chips && !(res.chips || []).length) { ok = false; why.push("بلا اقتراحات"); }
  if (expect.chipLinks && !(res.chips || []).some(function (c) { return c && c.href; })) { ok = false; why.push("بلا رابط فلترة"); }
  return { pass: ok, why: why.join(" · ") };
}

function oldPasses(item, oldHtml) {
  const e = item.expect || {};
  const oldText = strip(oldHtml);
  const oldUnanswered = /^غير متاح في المصدر/.test(oldText) && !/href="banks\//.test(oldHtml);
  if (e.answered === false) return oldUnanswered;
  if (oldUnanswered) return false;
  if (e.must && !e.must.every(s => oldText.includes(s))) return false;
  if (e.onlyBank) {
    const seen = banksIn(oldHtml).filter(b => b !== e.onlyBank);
    if (seen.length) return false;
  }
  return true;
}

let nNew = 0, pNew = 0, nOld = 0, pOld = 0;
const rows = [];

for (const item of questions) {
  if (item.turns) {
    // محادثة متعددة الأدوار: السياق يبقى بين الأدوار
    if (QA.setLang) QA.setLang(item.lang === "en" ? "en" : "ar");
    QA.reset();
    let allOk = true; const whys = []; const lines = [];
    for (const t of item.turns) {
      const res = await ask(t.q);
      const v = verdict(t.expect || {}, res);
      if (!v.pass) { allOk = false; whys.push(t.q + " → " + v.why); }
      lines.push(t.q + "  ⇢  " + strip(res.html).slice(0, 240));
    }
    nNew++; if (allOk) pNew++;
    nOld++; // المحرك القديم لا يحتفظ بسياق، فالسؤال الثاني لا يُحسب له
    rows.push({ id: item.id, q: item.turns.map(t => t.q).join(" ⇢ "), kind: "turns", pass: allOk, why: whys.join(" · "), oldPass: false, newText: lines.join("\n"), oldText: "" });
    continue;
  }
  if (QA.setLang) QA.setLang(item.lang === "en" ? "en" : "ar");
  QA.reset();
  const res = await ask(item.q);
  const oldHtml = oldAnswer(item.q);
  const v = verdict(item.expect || {}, res);
  const op = oldPasses(item, oldHtml);
  if (item.expect) { nNew++; if (v.pass) pNew++; nOld++; if (op) pOld++; }
  rows.push({ id: item.id, q: item.q, kind: res.kind, pass: v.pass, why: v.why, oldPass: op, newText: strip(res.html), oldText: strip(oldHtml) });
}

for (const r of rows) {
  const flag = r.pass === null ? "—" : r.pass ? "PASS" : "FAIL";
  console.log(`\n[${r.id}] ${flag}  (kind=${r.kind}, old=${r.oldPass === null ? "—" : r.oldPass ? "PASS" : "FAIL"})  ${r.q}`);
  if (r.why) console.log("   ⚠ " + r.why);
  console.log("   NEW: " + r.newText.slice(0, 420));
  if (r.oldText) console.log("   OLD: " + r.oldText.slice(0, 200));
}
console.log(`\n==== الجديد: ${pNew}/${nNew} · القديم: ${pOld}/${nOld} ====`);
fs.writeFileSync(ROOT + "/scripts/qa/last_run.json", JSON.stringify(rows, null, 1));
