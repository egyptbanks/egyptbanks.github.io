// misses.mjs — يحوّل تصدير GoatCounter إلى خريطة تغطية: أي بنك/نوع ناقصه أسئلة.
// التشغيل: node scripts/qa/misses.mjs <export.json|export.csv> [--out docs/qa-misses.md]
//
// المسار اللي بيسجله البوت لكل سؤال مالوش جواب:
//   qa/miss/<bank|any>/<kind>/<cat|x>/<term|x>   والعنوان = نص السؤال
// (kind: unanswered = مفيش نتائج، nodata = البيانات نفسها مش منشورة، disambiguate = أكتر من منتج)
import fs from "node:fs";

const args = process.argv.slice(2);
const file = args[0];
const outIdx = args.indexOf("--out");
const OUT = outIdx > -1 ? args[outIdx + 1] : "docs/qa-misses.md";
if (!file) { console.error("usage: node scripts/qa/misses.mjs <export.json|export.csv> [--out FILE]"); process.exit(2); }

const raw = fs.readFileSync(file, "utf8");
let rows = [];
if (/^\s*\[/.test(raw)) {
  rows = JSON.parse(raw).map(r => ({ path: r.path || r.Path || "", title: r.title || r.Title || "", count: Number(r.count ?? r.Count ?? 0) }));
} else {
  const lines = raw.split(/\r?\n/).filter(Boolean);
  const head = lines.shift().split(",").map(s => s.replace(/^"|"$/g, "").trim().toLowerCase());
  const ip = head.indexOf("path"), it = head.indexOf("title"), ic = head.indexOf("count");
  rows = lines.map(l => {
    const cells = l.match(/("([^"]|"")*"|[^,]*)(,|$)/g).map(c => c.replace(/,$/, "").replace(/^"|"$/g, "").replace(/""/g, '"'));
    return { path: cells[ip] || "", title: cells[it] || "", count: Number(cells[ic] || 0) };
  });
}

const misses = rows.filter(r => /^qa\/miss\//.test(r.path));
const total = misses.reduce((a, r) => a + (r.count || 0), 0);
const byBank = {}, byKind = {}, byCat = {}, questions = {};
for (const r of misses) {
  const [, , bank = "any", kind = "?", cat = "x", term = "x"] = r.path.split("/");
  byBank[bank] = (byBank[bank] || 0) + r.count;
  byKind[kind] = (byKind[kind] || 0) + r.count;
  byCat[cat] = (byCat[cat] || 0) + r.count;
  const key = (r.title || "(بدون نص)").slice(0, 140);
  questions[key] = questions[key] || { n: 0, bank, kind, cat, term };
  questions[key].n += r.count;
}
const sortedQ = Object.entries(questions).sort((a, b) => b[1].n - a[1].n);
const KIND_AR = { unanswered: "مفيش نتائج مطابقة", nodata: "البيانات نفسها مش منشورة", disambiguate: "أكتر من منتج بنفس الاسم" };

const md = [];
md.push("# خريطة تغطية بوت «اسأل الموقع»");
md.push("");
md.push("مبنية من سجل GoatCounter لأسئلة مالهاش جواب. اتولّدت في " + new Date().toISOString().slice(0, 10) + ".");
md.push("");
md.push("إجمالي الأسئلة اللي مالقيتش جواب: **" + total + "** · أسئلة مختلفة: **" + sortedQ.length + "**");
md.push("");
md.push("## حسب البنك");
md.push("");
md.push("| البنك | عدد الأسئلة |");
md.push("|---|---|");
for (const [b, n] of Object.entries(byBank).sort((a, b) => b[1] - a[1])) md.push("| " + (b === "any" ? "بدون بنك محدد" : b) + " | " + n + " |");
md.push("");
md.push("## حسب السبب");
md.push("");
for (const [k, n] of Object.entries(byKind).sort((a, b) => b[1] - a[1])) md.push("- " + (KIND_AR[k] || k) + " (`" + k + "`): " + n);
md.push("");
md.push("## حسب النوع");
md.push("");
for (const [c, n] of Object.entries(byCat).sort((a, b) => b[1] - a[1])) md.push("- " + (c === "x" ? "غير محدد" : c) + ": " + n);
md.push("");
md.push("## أكتر الأسئلة اللي مالقيتش جواب");
md.push("");
md.push("| السؤال | العدد | السبب | البنك |");
md.push("|---|---|---|---|");
for (const [q, info] of sortedQ.slice(0, 60)) md.push("| " + q.replace(/\|/g, "\\|") + " | " + info.n + " | " + (KIND_AR[info.kind] || info.kind) + " | " + (info.bank === "any" ? "—" : info.bank) + " |");
md.push("");
fs.writeFileSync(OUT, md.join("\n"));
console.log("wrote " + OUT + " · misses " + total + " · unique " + sortedQ.length);
