// ui_test.mjs — 19 Dec 2026 (Mohamed, via main): the widget now has one engine, the bot Worker.
// The 87 old-engine tests measured a parser and a ranker that no longer exist, so they are gone with it.
// What is left to test is the client: what it sends, what it shows, and what it shows when the Worker
// cannot answer. Every case runs against a mocked fetch - no network, no Worker.
//   node scripts/qa/ui_test.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const ROOT = process.env.QA_ROOT || "/tmp/gh/repo";

const AR_DOWN = "المساعد غير متاح حالياً. يُرجى المحاولة مرة أخرى بعد قليل.";
const AR_CALC = "ويمكنك في الوقت نفسه استخدام الحاسبة للحصول على النتائج.";
const EN_DOWN = "The assistant is not available at the moment. Please try again shortly.";
const EN_CALC = "In the meantime, you can use the calculator to get the results.";

let fails = 0, runs = 0;
const ok = (cond, name, extra) => {
  runs++;
  if (cond) { console.log("PASS", name); return; }
  fails++;
  console.log("FAIL", name, extra === undefined ? "" : "-> " + JSON.stringify(extra));
};

// --- environment the client reads: a page, and a fetch we control -------------------------------
globalThis.location = { pathname: "/banks/nbe/", search: "" };
globalThis.document = { documentElement: { getAttribute: () => "ar" }, readyState: "complete" };
globalThis.localStorage = { getItem: () => null };
let calls = [];
let nextReply = null;
globalThis.fetch = (url, opts) => {
  calls.push({ url, opts, body: JSON.parse(opts.body) });
  return nextReply();
};
const reply = (status, obj) => () => Promise.resolve({
  ok: status >= 200 && status < 300,
  status,
  json: () => (obj === undefined ? Promise.reject(new Error("no json")) : Promise.resolve(obj))
});
const ask = (q) => new Promise((r) => require(ROOT + "/assets/qa.js").answer(q, r));
const QA = require(ROOT + "/assets/qa.js");
const text = (html) => String(html).replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&#39;/g, "'")
  .replace(/&quot;/g, '"').replace(/\s+/g, " ").trim();

// --- 1. what goes to the Worker ----------------------------------------------------------------
calls = []; nextReply = reply(200, { answer: "أعلى عائد 22.00% سنويًا.\nثلاثة منتجات متساوية.", suggestions: ["حد أدنى؟", "قارن مع بنك مصر"] });
let r = await ask("  أعلى عائد شهادة 3 سنين  ");
ok(calls.length === 1, "one call per question", calls.length);
ok(calls[0] && calls[0].url.endsWith("/ask"), "posts to /ask", calls[0] && calls[0].url);
ok(calls[0] && calls[0].opts.method === "POST", "uses POST");
ok(calls[0] && calls[0].body.q === "أعلى عائد شهادة 3 سنين", "sends the trimmed question", calls[0] && calls[0].body);
ok(calls[0] && calls[0].body.page === "/banks/nbe/", "sends the page path", calls[0] && calls[0].body);
ok(calls[0] && calls[0].body.lang === "ar", "sends lang ar on an Arabic page", calls[0] && calls[0].body);

// --- 2. what comes back -------------------------------------------------------------------------
ok(/22\.00%/.test(text(r.html)), "shows the answer text", r.html);
ok(/<br>/.test(r.html), "keeps the answer's line breaks");
ok(Array.isArray(r.suggestions) && r.suggestions.length === 2, "passes suggestions through", r.suggestions);

// a link in the answer becomes a clickable link, and nothing in the text can inject markup
nextReply = reply(200, { answer: "المصدر الرسمي: https://www.nbe.com.eg/x?a=1&b=2\n<script>alert(1)</script>" });
r = await ask("مصدر؟");
ok(/<a href="https:\/\/www\.nbe\.com\.eg\/x\?a=1&amp;b=2" target="_blank" rel="noopener noreferrer">/.test(r.html), "linkifies the source URL", r.html);
ok(!/<script>/.test(r.html), "escapes markup in the answer", r.html);

// --- 3. a 200 with error:timeout is still the Worker's own answer ------------------------------
nextReply = reply(200, { answer: "المساعد مشغول الآن، وهذه أقرب البيانات.", error: "timeout", mode: "retrieval-only" });
r = await ask("أسعار؟");
ok(/المساعد مشغول/.test(text(r.html)), "displays a 200 answer that carries error:timeout", r.html);
ok(r.kind === "retrieval-only", "keeps the Worker's mode", r.kind);

// --- 4. every real failure shows one honest line and nothing else ------------------------------
nextReply = reply(503, { error: "quota" });
r = await ask("أسعار؟");
ok(text(r.html) === AR_DOWN + " " + AR_CALC, "503 shows the honest line and the calculator line", text(r.html));
ok(/<a href="\/#cb-section" title="احسب العائد المتوقع على مبلغك في الموقع"/.test(r.html), "the calculator word is a link to the site's calculator", r.html);
ok(r.suggestions.length === 0, "no suggestions on failure", r.suggestions);

nextReply = reply(200, { sources: [] });
r = await ask("أسعار؟");
ok(text(r.html) === AR_DOWN + " " + AR_CALC, "a 200 with no answer shows the same two lines", text(r.html));

nextReply = () => Promise.reject(new TypeError("Failed to fetch"));
r = await ask("أسعار؟");
ok(text(r.html) === AR_DOWN + " " + AR_CALC, "a network failure shows the same two lines", text(r.html));

// no reply within 25 seconds: the abort fires and the same line appears
const realTimeout = globalThis.setTimeout;
globalThis.setTimeout = (fn) => realTimeout(fn, 0);
globalThis.fetch = (url, opts) => new Promise((res, rej) => {
  if (opts.signal) opts.signal.addEventListener("abort", () => rej(new Error("aborted")));
});
r = await ask("أسعار؟");
globalThis.setTimeout = realTimeout;
ok(text(r.html) === AR_DOWN + " " + AR_CALC, "no reply in 25s shows the same two lines", text(r.html));

// --- 5. an empty question never reaches the Worker ---------------------------------------------
calls = [];
globalThis.fetch = (url, opts) => { calls.push(opts); return reply(200, { answer: "x" })(); };
r = await ask("   ");
ok(calls.length === 0, "an empty question sends nothing", calls.length);
ok(/يُرجى كتابة سؤالك/.test(text(r.html)), "an empty question asks for one, formally", text(r.html));

// --- 6. the same widget on an English page ------------------------------------------------------
globalThis.location = { pathname: "/en/banks/nbe/", search: "" };
globalThis.document = { documentElement: { getAttribute: () => "en" }, readyState: "complete" };
calls = [];
globalThis.fetch = (url, opts) => { calls.push(JSON.parse(opts.body)); return reply(503, {})(); };
r = await ask("highest 3-year rate?");
ok(calls[0] && calls[0].lang === "en", "sends lang en on an English page", calls[0]);
ok(text(r.html) === EN_DOWN + " " + EN_CALC, "English page gets both English lines", text(r.html));
ok(/<a href="\/\?lang=en#cb-section"/.test(r.html), "English page links to the English calculator", r.html);

// --- 7. no local answer path exists -------------------------------------------------------------
const src = (await import("node:fs")).readFileSync(ROOT + "/assets/qa.js", "utf8");
for (const name of ["answerWith", "matchProducts", "rankAnswer", "parse(", "KNOWLEDGE_BASE", "/data/", "chipsFor", "remember("]) {
  ok(!src.includes(name), "the old engine is gone: " + name);
}
ok(typeof QA.setWorker === "function", "the client exposes no engine, only the Worker switch");

console.log("\n" + (fails ? "FAILED" : "OK") + ": " + (runs - fails) + "/" + runs + " checks passed");
process.exit(fails ? 1 : 0);
