// smoke.mjs — أسئلة حدّية: التأكد أن المحرك لا يرمي استثناءً ولا يخترع رقمًا
import fs from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const ROOT = "/tmp/gh";
const kb = JSON.parse(fs.readFileSync(ROOT + "/data/knowledge_base.json", "utf8"));
const ex = JSON.parse(fs.readFileSync(ROOT + "/data/egp_extra.json", "utf8"));
const prods = new Map(kb.products.map(p => [p.id, p]));
for (const p of ex.products) prods.set(p.id, p);
globalThis.KNOWLEDGE_BASE = { ...kb, banks: { ...kb.banks, ...(ex.banks || {}) }, products: [...prods.values()], funds: [...(kb.funds || []), ...(ex.funds || [])] };
globalThis.fetch = async (url) => {
  const f = String(url).replace(/^\/data\//, "");
  return { ok: true, json: async () => JSON.parse(fs.readFileSync(ROOT + "/data/" + f, "utf8")) };
};
const QA = require(ROOT + "/assets/qa.js");

const qs = ["", "؟؟؟", "بنك", "شهادة", "مرحبا", "١٠٠٠٠ جنيه شهادة", "شهادة ٣ سنين", "اعلي عايد شهاده ٣٠ شهر",
  "الشهادة", "وديعة باليورو ٣ شهور", "قارن", "كم", "بنك مصر", "شهادات", "صناديق بنك مصر",
  "شهادة بعملة الجنيه الإسترليني", "أعلى عائد شهادة 5 سنين في بنك مصر", "الحد الأدنى لحساب التوفير في بنك القاهرة",
  "شروط استرداد الوديعة في البنك الأهلي", "عايز حساب بالدولار بعائد شهري"];

let bad = 0;
for (const q of qs) {
  try {
    const res = await new Promise(r => QA.answer(q, r));
    const txt = String(res.html).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    const empty = !txt || txt.length < 5;
    if (empty) { bad++; console.log("EMPTY:", JSON.stringify(q), res.kind); }
    console.log(`[${res.kind}] ${JSON.stringify(q)} -> ${txt.slice(0, 150)}`);
  } catch (e) {
    bad++;
    console.log("THROW:", JSON.stringify(q), e.message);
  }
}
console.log("\nfailures:", bad);
