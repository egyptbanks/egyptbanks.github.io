/*! qa.js — «اسأل الموقع»: محرك أسئلة يقرأ بيانات الموقع ويجيب منها فقط.
 *
 *  18 ديسمبر 2026: إعادة بناء المحرك (كان مطابقًا لكلمات مفتاحية في الصفحة).
 *  المحرك يفهم الطلب: نوع الوعاء (شهادة/وديعة/حساب/صندوق)، المدة، البنك، المبلغ، العملة،
 *  دورية الصرف، والخاصية المطلوبة (عائد، حد أدنى، دورية صرف، شروط استرداد)، ثم يرشّح
 *  سجلات الموقع ويحسب الجواب منها. لا يُكتب أي رقم من خارج بيانات الموقع: ما لا يوجد في
 *  المصدر يُذكر بعبارة «غير متاح في المصدر».
 *
 *  القواعد المحلية هنا تحاكي دوال الصفحة نفسها (rankRate / termMatch / termHitRate /
 *  productMinimum في index.html) لأن البطاقات والحاسبة تُبنى من نفس السجلات، فالجواب
 *  يطابق ما يراه الزائر على البطاقة.
 *
 *  كل جواب يحمل رابط صفحة المنتج ورابط المصدر الرسمي، وكل سؤال يُسجَّل في عدّاد الموقع
 *  (GoatCounter) مع بيان هل تمت الإجابة عليه، بلا أي خادم جديد.
 */
(function (root) {
  "use strict";

  var VERSION = "2.0.0";

  /* ================= 1. نصوص وأرقام ================= */

  var AR_D = /[\u0660-\u0669]/g, FA_D = /[\u06F0-\u06F9]/g;

  function digits(s) {
    return String(s == null ? "" : s)
      .replace(AR_D, function (d) { return String.fromCharCode(d.charCodeAt(0) - 0x0660 + 48); })
      .replace(FA_D, function (d) { return String.fromCharCode(d.charCodeAt(0) - 0x06F0 + 48); });
  }

  // توحيد الكتابة: تشكيل وتطويل، همزات، ى/ي، ة/ه، أرقام عربية-هندية، وعلامات الترقيم.
  function norm(s) {
    return digits(s)
      .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
      .replace(/[أإآٱ]/g, "ا")
      .replace(/ى/g, "ي").replace(/ؤ/g, "و").replace(/ئ/g, "ي").replace(/ة/g, "ه")
      .replace(/[^\u0621-\u064Aa-zA-Z0-9%.,\s]/g, " ")
      .replace(/\s+/g, " ").trim().toLowerCase();
  }

  function toks(s) { return norm(s).split(" ").filter(Boolean); }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function has(t, re) { return re.test(t); }

  var NA = "<span class='qa-na'>غير متاح في المصدر</span>";

  /* ================= 2. الوصول إلى بيانات الموقع ================= */

  var VIEW = null;   // عرض مؤقت لعملة أخرى (دولار/يورو...) بنفس المُجيب

  function KB() {
    try {
      if (typeof KNOWLEDGE_BASE !== "undefined" && KNOWLEDGE_BASE && KNOWLEDGE_BASE.products) return KNOWLEDGE_BASE;
    } catch (e) {}
    return root.KNOWLEDGE_BASE && root.KNOWLEDGE_BASE.products ? root.KNOWLEDGE_BASE : null;
  }
  function banks() { var k = KB(); return (k && k.banks) || {}; }
  function products() { if (VIEW) return VIEW; var k = KB(); return (k && k.products) || []; }
  function funds() { var k = KB(); return (k && k.funds) || []; }
  function bankName(id) {
    var b = banks()[id];
    return (b && (b.nameAr || b.nameEn)) || id || "";
  }
  function bankSlug(id) { return String(id || "").toLowerCase(); }

  // روابط الموقع تُكتب من جذر الموقع حتى تعمل في النسخة الرئيسية وفي /preview/.
  function prodUrl(p) {
    if (p && p.page) return p.page;
    return "/banks/" + bankSlug(p && p.bankId) + "/" + (p && p.id) + "/";
  }
  function bankUrl(id) { return "/banks/" + bankSlug(id) + "/"; }
  var CAT_PAGE = { certificates: "/certificates/", deposits: "/deposits/", accounts: "/accounts/", funds: "/funds/" };
  var CAT_PAGE_LABEL = { certificates: "كل الشهادات", deposits: "كل الودائع", accounts: "كل الحسابات", funds: "كل الصناديق" };
  var CAT_AR = { certificates: "شهادات", deposits: "ودائع", accounts: "حسابات", funds: "صناديق" };
  var CAT_ONE = { certificates: "شهادة", deposits: "وديعة", accounts: "حساب", funds: "صندوق" };

  function currentCurrency() {
    try {
      var b = document.querySelector('.cur-btn[aria-selected="true"]');
      if (b && b.dataset && b.dataset.cur) return b.dataset.cur;
    } catch (e) {}
    return "egp";
  }

  var CUR_LABEL = { egp: "الجنيه المصري", usd: "الدولار الأمريكي", eur: "اليورو", gbp: "الجنيه الإسترليني",
    aud: "الدولار الأسترالي", aed: "الدرهم الإماراتي", sar: "الريال السعودي", qar: "الريال القطري" };

  // بيانات العملات الأخرى تُجلب مرة واحدة عند أول سؤال عنها (نفس ملفات الموقع).
  var CUR_CACHE = {};
  function currencyProducts(code, done) {
    code = String(code || "egp").toLowerCase();
    if (code === "egp") { done(products(), null); return; }
    if (CUR_CACHE[code]) { done(CUR_CACHE[code], null); return; }
    if (typeof fetch !== "function") { done(null, "nodata"); return; }
    fetch("/data/" + (code === "usd" ? "usd.json" : "fx.json"), { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (x) {
        if (!x) { done(null, "nodata"); return; }
        if (code === "usd") { CUR_CACHE.usd = (x.products || []); }
        else {
          var by = {};
          (x.products || []).forEach(function (p) {
            var c = String(p.currency || "").toLowerCase();
            if (!c) return;
            (by[c] = by[c] || []).push(p);
          });
          Object.keys(by).forEach(function (c) { CUR_CACHE[c] = by[c]; });
        }
        done(CUR_CACHE[code] || null, CUR_CACHE[code] ? null : "nodata");
      })
      .catch(function () { done(null, "nodata"); });
  }

  /* ================= 3. المدة ================= */

  var WORD_NUM = [["احد عشر", 11], ["اثنا عشر", 12], ["اثني عشر", 12], ["اثنى عشر", 12], ["اثني عشر", 12],
    ["واحده", 1], ["واحد", 1], ["اثنين", 2], ["اثنان", 2], ["اثنتين", 2], ["اثنتان", 2], ["ثلاثه", 3], ["ثلاث", 3],
    ["اربعه", 4], ["اربع", 4], ["خمسه", 5], ["خمس", 5], ["سته", 6], ["ست", 6], ["سبعه", 7], ["سبع", 7],
    ["ثمانيه", 8], ["ثمان", 8], ["تسعه", 9], ["تسع", 9], ["عشره", 10], ["عشر", 10]];

  function wordsToDigits(s) {
    var out = " " + s + " ";
    WORD_NUM.forEach(function (w) { out = out.split(w[0]).join(" " + w[1] + " "); });
    return out.replace(/\s+/g, " ").trim();
  }

  function unitMonths(unit) {
    if (/^(سنتين|سنتان)$/.test(unit)) return 24;
    if (/^(سنوات|سنين|سنه|عام|عاما|اعوام)$/.test(unit)) return 12;
    if (/^(شهرين)$/.test(unit)) return 2;
    if (/^(اشهر|شهور|شهر|شهرا)$/.test(unit)) return 1;
    if (/^(اسابيع|اسبوع)$/.test(unit)) return 7 / 30.44;
    if (/^(ايام|يوما|يوم)$/.test(unit)) return 1 / 30.44;
    return null;
  }

  // يقرأ مدة من نص حر (سؤال الزائر) ويعيد عدد الشهور.
  function termFromText(t) {
    var s = wordsToDigits(norm(t))
      .replace(/كل\s+(شهر|سنه|عام|شهرين|3 شهور|6 شهور|تلات شهور|ست شهور)/g, " ")
      .replace(/(شهري|شهريا|يومي|يوميا|سنوي|سنويا|ربع سنوي|نصف سنوي)/g, " ");
    if (/نص سنه|نصف سنه|سته شهور|6 شهور/.test(s) && !/\d/.test(s)) return { months: 6, raw: "6 شهور" };
    if (/سنه ونص|سنه و نصف|عام ونص/.test(s)) return { months: 18, raw: "18 شهرًا" };
    if (/سنتين ونص/.test(s)) return { months: 30, raw: "30 شهرًا" };
    var re = /(\d+(?:\.\d+)?)\s*(سنوات|سنين|سنتين|سنتان|سنه|عاما|عام|اعوام|اشهر|شهور|شهرين|شهرا|شهر|اسابيع|اسبوع|ايام|يوما|يوم)/g, m, found = [];
    while ((m = re.exec(s))) {
      var mult = unitMonths(m[2]);
      if (mult == null) continue;
      var n = /^(سنتين|سنتان|شهرين)$/.test(m[2]) ? 1 : parseFloat(m[1]);
      found.push({ months: n * mult, raw: (m[1] + " " + m[2]).trim() });
    }
    if (found.length) {
      var f = found[0];
      return { months: Math.round(f.months * 100) / 100, raw: f.raw };
    }
    if (/(^|\s)(ب)?اسبوعين(\s|$)/.test(s)) return { months: 14 / 30.44, raw: "أسبوعين" };
    if (/(^|\s)(ب)?اسبوع(\s|$)/.test(s)) return { months: 7 / 30.44, raw: "أسبوع" };
    if (/(^|\s)(ب)?شهرين(\s|$)/.test(s)) return { months: 2, raw: "شهرين" };
    if (/(^|\s)(ب)?سنتين(\s|$)/.test(s)) return { months: 24, raw: "سنتين" };
    if (/(^|\s)(ب)?شهر(\s|$)/.test(s)) return { months: 1, raw: "شهر" };
    if (/(^|\s)(نص|نصف) سنه(\s|$)/.test(s)) return { months: 6, raw: "6 شهور" };
    if (/(^|\s)سنه(\s|$)/.test(s)) return { months: 12, raw: "سنة" };
    return null;
  }

  // يقرأ خانة «المدة» كما كتبها البنك (نفس منطق termParse في الصفحة).
  function durationSpec(str) {
    var s = wordsToDigits(norm(str));
    if (!s) return null;
    if (/مدد مختلفه|مدد متعده|مدد متنوعه/.test(s)) return { any: true };
    if (/مفتوح|مرن/.test(s)) return { open: true };
    // «سنة واحدة» و«شهر واحد»: الرقم بعد الوحدة
    s = s.replace(/(سنه|شهر|عام|اسبوع)\s+(\d+)/g, "$2 $1");
    // «3 أو 5 سنوات» و«من 3 إلى 10 سنوات»
    s = s.replace(/(\d+)\s*(?:او|أو)\s*(\d+)\s*(سنوات|سنه|شهور|شهر|اعوام)/g, "$1 $3 $2 $3");
    s = s.replace(/(\d+)\s*(?:الي|إلى|حتي|حتى)\s*(\d+)\s*(سنوات|سنه|شهور|شهر|اعوام)/g, "$1 $3 $2 $3");
    // وحدة بلا رقم
    if (!/\d/.test(s)) {
      if (/سنتان|سنتين/.test(s)) return { set: [24] };
      if (/شهرين/.test(s)) return { set: [2] };
      if (/اسبوعين/.test(s)) return { set: [14 / 30.44] };
      if (/(^|\s)(سنه|عام)(\s|$)/.test(s)) return { set: [12] };
      if (/(^|\s)شهر(\s|$)/.test(s)) return { set: [1] };
      if (/(^|\s)اسبوع(\s|$)/.test(s)) return { set: [7 / 30.44] };
    }
    var re = /(\d+(?:\.\d+)?)\s*(سنوات|سنتين|سنتان|سنه|عاما|عام|اشهر|شهور|شهرين|شهرا|شهر|اسابيع|اسبوع|ايام|يوما|يوم)/g, m, vals = [];
    while ((m = re.exec(s))) {
      var mult = unitMonths(m[2]);
      if (mult == null) continue;
      var n = /^(سنتين|سنتان|شهرين)$/.test(m[2]) ? 1 : parseFloat(m[1]);
      vals.push(n * mult);
    }
    if (!vals.length) return null;
    var inf = /فاكثر|فأكثر/.test(s);
    if (vals.length >= 2 && /(الي|حتي)/.test(s)) return { lo: vals[0], hi: inf ? Infinity : vals[vals.length - 1] };
    return { set: vals.map(function (v) { return Math.round(v * 100) / 100; }) };
  }

  function specHit(sp, M) {
    if (!sp) return null;
    if (sp.any || sp.open) return true;
    var min = M >= 84;
    if (sp.set) return sp.set.some(function (v) { return min ? v >= M - 0.01 : Math.abs(v - M) < 0.01; });
    if (min) return sp.hi >= M;
    return M >= sp.lo - 0.01 && (sp.hi === Infinity || M <= sp.hi + 0.01);
  }

  function termLabel(m) {
    m = Math.round(m);
    if (m === 1) return "شهر";
    if (m === 2) return "شهرين";
    if (m < 12) return m + " شهور";
    if (m % 12 === 0) { var y = m / 12; return y === 1 ? "سنة" : y === 2 ? "سنتين" : y + " سنوات"; }
    return m + " شهرًا";
  }

  /* ================= 4. شرائح المنتج والعائد ================= */

  function tierKind(t) {
    var l = norm((t && t.label) || "");
    if (/السنه (الاولي|الثانيه|الثالثه|الرابعه|الخامسه)/.test(l)) return "year";
    if (/^(صرف )?(يومي|شهري|ربع سنوي|نصف سنوي|سنوي|عند الاستحقاق)$/.test(l)) return "payout";
    if (/^(صرف |عائد )(يومي|شهري|ربع سنوي|نصف سنوي|سنوي)(\s*\([^)]*\))?$/.test(l)) return "payout";
    if (/(جم|جنيه|دولار|الف|الاف|مليون|ملايين)/.test(l) || /\d{4,}/.test(l)) return "band";
    if (/(شهر|سنه|سنوات|عام|اسبوع|يوم)/.test(l)) return "tenor";
    return "other";
  }

  // عائد «عن كامل المدة» يُحوَّل إلى سنوي كما في flatOverTerm بالصفحة.
  function flatAnnual(tier, M) {
    if (!tier) return null;
    var txt = String(tier.rate || "");
    if (!/كامل مده/.test(norm(txt))) return null;
    var pm = txt.match(/\d+(?:\.\d+)?/);
    if (!pm) return null;
    var pct = parseFloat(pm[0]);
    var months = 0, lab = norm(tier.label);
    var m1 = lab.match(/(\d+)\s*(شهر|اشهر|شهور)/); if (m1) months = parseInt(m1[1], 10);
    if (!months) { var y1 = lab.match(/(\d+)\s*(سنه|سنوات|عام)/); if (y1) months = parseInt(y1[1], 10) * 12; }
    if (!months && M) months = M;
    if (!months || !isFinite(pct)) return null;
    return Math.round(pct * 12 / months * 100) / 100;
  }

  function tenorHit(item, M) {
    if (!M || item.category === "accounts") return null;
    var ts = (item.tiers || []).filter(function (t) { return tierKind(t) === "tenor"; })
      .map(function (t) { return { t: t, sp: durationSpec(t.label) }; })
      .filter(function (x) { return x.sp; });
    for (var i = 0; i < ts.length; i++) if (specHit(ts[i].sp, M)) return ts[i];
    return null;
  }

  // نفس termHitRate في الصفحة لكن بمدة السؤال لا بمدة الفلتر.
  function rateForTerm(item, M) {
    var h = tenorHit(item, M);
    if (!h) return null;
    var flat = flatAnnual(h.t, M);
    if (flat != null) return flat;
    var m = String(h.t.rate || "").match(/\d+(?:\.\d+)?/);
    return m ? parseFloat(m[0]) : null;
  }

  // نفس rankRate في الصفحة: عائد المدة المختارة، ثم متوسط العائد، ثم النسبة المعلنة.
  function rankRateFor(item, M) {
    var a = Number(item.termAvgRate);
    if (item.termAvgRate !== null && item.termAvgRate !== undefined && isFinite(a)) return a;
    var h = rateForTerm(item, M);
    if (h !== null && isFinite(h)) return h;
    var hr = Number(item.headlineRate);
    if (item.headlineRate === null || item.headlineRate === undefined || !isFinite(hr)) return -1;
    return hr;
  }

  function matchesTerm(item, M) {
    if (!M) return true;
    if (item.category === "accounts") return true;
    var sp = durationSpec(item.duration);
    if (sp) return specHit(sp, M) === true;
    var ts = (item.tiers || []).filter(function (t) { return tierKind(t) === "tenor"; })
      .map(function (t) { return durationSpec(t.label); }).filter(Boolean);
    if (ts.length) return ts.some(function (x) { return specHit(x, M) === true; });
    return null; // المدة غير منشورة في المصدر
  }

  /* ================= 5. الحد الأدنى ================= */

  var MIN_WORDS = [["مليون", 1000000], ["الف", 1000], ["ميت", 100], ["مئه", 100], ["نص", 0.5]];

  function minimumOf(item) {
    var nv = item.minValue;
    if (nv !== null && nv !== undefined && nv !== "" && isFinite(Number(nv))) return Number(nv);
    var s = norm(item.minAmount);
    var m = s.match(/\d[\d,]{2,}/);
    if (m) { var n = Number(m[0].replace(/,/g, "")); if (isFinite(n)) return n; }
    var mm = s.match(/(\d+(?:\.\d+)?)?\s*(مليون|الف|ميت|مئه)/);
    if (mm) {
      var base = mm[1] ? parseFloat(mm[1]) : 1;
      var mult = mm[2] === "مليون" ? 1000000 : mm[2] === "الف" ? 1000 : 100;
      return base * mult;
    }
    return null;
  }

  function nProducts(n) {
    if (n === 1) return "منتج واحد";
    if (n === 2) return "منتجان";
    if (n <= 10) return n + " منتجات";
    return n + " منتجًا";
  }

  function fmtNum(n) {
    if (n === null || n === undefined || !isFinite(n)) return "";
    return Number(n).toLocaleString("en-US");
  }

  /* ================= 6. مطابقة الأسماء ================= */

  // أسماء بديلة شائعة لا تظهر في اسم البنك الرسمي (الاسم الرسمي يبقى المصدر الأول).
  var ALIAS = {
    NBE: ["الاهلي المصري", "الاهلي", "nbe", "national bank of egypt"],
    ABK: ["الاهلي الكويتي", "abk"],
    BM: ["banque misr", "misr"],
    CIB: ["التجاري الدولي", "cib", "commercial international"],
    QNB: ["قطر الوطني", "qnb"],
    ALEX: ["الاسكندريه", "alexbank", "alex"],
    BDC: ["بنك القاهره", "banque du caire", "bdc"],
    SCB: ["قناه السويس", "suez canal", "scb"],
    AAIB: ["العربي الافريقي", "aaib", "arab african"],
    HDB: ["التعمير والاسكان", "hdb", "housing"],
    ENBD: ["الامارات دبي الوطني", "emirates nbd", "enbd"],
    CA: ["كريدي اجريكول", "credit agricole"],
    ADIB: ["ابوظبي الاسلامي", "adib", "abu dhabi islamic"],
    KFH: ["بيت التمويل الكويتي", "kfh", "kuwait finance"],
    MASHREQ: ["مشرق", "mashreq"],
    UB: ["المصرف المتحد", "united bank"],
    AWB: ["التجاري وفا", "attijariwafa"],
    AIB: ["المصرف العربي الدولي", "arab international"],
    ADCB: ["ابوظبي التجاري", "adcb"],
    FAB: ["ابوظبي الاول", "fab", "first abu dhabi"],
    NBK: ["الكويت الوطني", "nbk", "national bank of kuwait"],
    FAISAL: ["فيصل", "faisal"],
    EGBANK: ["المصري الخليجي", "egbank"],
    EBANK: ["تنميه الصادرات", "ebank", "export development"],
    IDB: ["التنميه الصناعيه", "idb", "industrial development"],
    ALBARAKA: ["البركه", "albaraka"],
    AREB: ["العقاري المصري", "areb"],
    ABE: ["الزراعي المصري", "abe", "agricultural"],
    NXT: ["نكست", "nxt"],
    NSB: ["ناصر الاجتماعي", "nsb", "nasser"],
    EGPOST: ["البريد المصري", "egpost", "egypt post"],
    MIDBANK: ["ميد بنك", "midbank"],
    ARAB: ["البنك العربي"],
    CITI: ["سيتي بنك", "citi", "citibank"]
  };

  var BANK_PHRASES = null;
  function buildBankPhrases() {
    var out = [], seen = {};
    function add(ph, id) {
      ph = norm(ph);
      if (!ph || ph.length < 3) return;
      if (/^(بنك|البنك|مصر|العربي|الاول|الوطني|المتحد|الخليجي)$/.test(ph)) return;
      var key = ph + "|" + id;
      if (seen[key]) return;
      seen[key] = 1;
      out.push([ph, id]);
    }
    Object.keys(banks()).forEach(function (id) {
      var b = banks()[id] || {};
      add(b.nameAr, id); add(b.nameEn, id); add(id, id);
      if (b.nameAr) add(String(b.nameAr).replace(/^بنك\s+/, ""), id);
      if (b.nameAr) add(String(b.nameAr).replace(/^(البنك|بنك)\s+/, ""), id);
      (ALIAS[id] || []).forEach(function (a) { add(a, id); });
    });
    out.sort(function (a, b) { return b[0].length - a[0].length; });
    BANK_PHRASES = out;
    return out;
  }

  function banksInText(t) {
    var list = BANK_PHRASES || buildBankPhrases();
    var hits = [], seen = {};
    for (var i = 0; i < list.length; i++) {
      var ph = list[i][0], id = list[i][1];
      if (seen[id]) continue;
      if (t.indexOf(ph) < 0) continue;
      if (ph === "الاهلي" && /الكويتي/.test(t)) continue;
      if (ph === "مصر" && !/(^|\s)بنك مصر/.test(t)) continue;
      seen[id] = 1;
      hits.push({ id: id, pos: t.indexOf(ph), len: ph.length });
    }
    hits.sort(function (a, b) { return a.pos - b.pos || b.len - a.len; });
    return hits.map(function (h) { return h.id; });
  }

  function bankOf(t) {
    var bs = banksInText(t);
    return bs.length ? bs[0] : null;
  }

  function catOf(t) {
    if (/صندوق|صناديق|\bfund/.test(t)) return "funds";
    if (/شهاد|شهايد/.test(t)) return "certificates";
    if (/وديع|ودايع|\bdeposit/.test(t)) return "deposits";
    if (/حساب|حسابات|\baccount/.test(t)) return "accounts";
    return null;
  }

  function payoutOf(t) {
    if (/ربع سنوي|كل 3 شهور|كل تلات شهور/.test(t)) return "quarterly";
    if (/نصف سنوي|كل 6 شهور|كل سنه مرتين/.test(t)) return "semiannual";
    if (/شهري|كل شهر|بالشهر/.test(t)) return "monthly";
    if (/يومي|كل يوم/.test(t)) return "daily";
    if (/عند الاستحقاق|نهايه المده|اخر المده/.test(t)) return "maturity";
    if (/سنوي|كل سنه|بالسنه/.test(t)) return "annual";
    return null;
  }

  var PAYOUT_TEST = {
    monthly: /شهري|شهر/, quarterly: /ربع سنوي/, semiannual: /نصف سنوي/,
    annual: /سنوي/, daily: /يومي/, maturity: /استحقاق|نهايه المده|اخر المده/
  };

  function attrOf(t) {
    if (/استرداد|استرده|اسحب|سحب|كسر|قبل الميعاد|قبل نهايه المده|قبل موعد/.test(t)) return "redemption";
    if (/حد\s*(ال)?ادني|اقل\s*(ال)?مبلغ|اقل حاجه|اقل ايداع|اقل رصيد|بكام افتح|بكام ابدا|اقل بدايه/.test(t)) return "min";
    if (/دوريه|بيصرف|تصرف|صرف العائد|بتتصرف/.test(t)) return "payout";
    if (/مصاريف|عموله|رسوم/.test(t)) return "fees";
    if (/تجديد|بيتجدد|يتجدد/.test(t)) return "renewal";
    if (/متغير|بيتغير|يتغير|بتتغير/.test(t)) return "variable";
    if (/عائد|فايده|فائده|نسبه|بكام|كام في الميه|الفايده/.test(t)) return "rate";
    return null;
  }

  function currencyOf(t) {
    if (/دولار امريكي|دولار|\busd\b|\$/.test(t)) return "usd";
    if (/يورو|\beur\b|€/.test(t)) return "eur";
    if (/استرليني|جنيه انجليزي|\bgbp\b|£/.test(t)) return "gbp";
    if (/ريال سعودي|\bsar\b/.test(t)) return "sar";
    if (/درهم|\baed\b/.test(t)) return "aed";
    if (/دولار استرالي|\baud\b/.test(t)) return "aud";
    if (/ريال قطري|\bqar\b/.test(t)) return "qar";
    if (/جنيه مصري|بالجنيه|الجنيه المصري|\begp\b/.test(t)) return "egp";
    return null;
  }

  function amountOf(t) {
    // «معايا 500 ألف» / «عندي 500» — المبلغ بعد كلمة تدل عليه يُؤخذ كما هو.
    var cue = t.match(/(?:معايا|معايه|عندي|مبلغ|بمبلغ|هحط|حاطط|هودع|افتح ب|أفتح ب|ابدا ب|أبدأ ب)\s*(\d[\d,\.]*)\s*(الف|الاف|مليون|ملايين|مليار)?/);
    if (cue) {
      var n0 = parseFloat(cue[1].replace(/,/g, ""));
      if (isFinite(n0) && n0 > 0) {
        var u0 = cue[2] || "";
        if (/الف|الاف/.test(u0)) n0 *= 1000;
        else if (/مليون|ملايين/.test(u0)) n0 *= 1000000;
        else if (/مليار/.test(u0)) n0 *= 1000000000;
        if (n0 >= 100) return n0;
      }
    }
    // مبلغ: رقم متبوع بوحدة مبلغ، أو رقم من أربع خانات وأكثر
    var m = t.match(/(\d[\d,\.]*)\s*(الف|الاف|مليون|ملايين|مليار|ك)?\s*(جنيه|جم|ج\.م|دولار|يورو|درهم|ريال)?/g);
    var best = null;
    (m || []).forEach(function (s) {
      var mm = s.match(/(\d[\d,\.]*)\s*(الف|الاف|مليون|ملايين|مليار|ك)?/);
      if (!mm) return;
      var raw = mm[1].replace(/,/g, "");
      var n = parseFloat(raw);
      if (!isFinite(n)) return;
      var unit = mm[2] || "";
      if (/الف|الاف|ك$/.test(unit)) n *= 1000;
      else if (/مليون|ملايين/.test(unit)) n *= 1000000;
      else if (/مليار/.test(unit)) n *= 1000000000;
      else if (n < 1000) return;         // رقم صغير بلا وحدة ليس مبلغًا
      if (n < 100) return;
      if (!best || n > best) best = n;
    });
    if (best) return best;
    var w = t.match(/(ميت|مئه|نص)\s*(الف|مليون)/);
    if (w) {
      var base = w[1] === "نص" ? 0.5 : 100;
      return base * (w[2] === "مليون" ? 1000000 : 1000);
    }
    return null;
  }

  /* ================= 7. مطابقة المنتجات ================= */

  // كلمات لا تدل على منتج بعينه: تُستبعد من مطابقة الأسماء (بصيغتها الموحَّدة نفسها).
  var STOP = {};
  ("بنك البنك شهاده شهادات شهايد وديعه ودائع حساب حسابات صندوق صناديق عائد عايد فايده فائده نسبه كام بكافه " +
   "ايه اي في علي من عن هل عايز عاوز ممكن اعرف ابغي ابي قولي قولى بيانات تفاصيل معلومات الحد الادني اقل مبلغ " +
   "دوريه الصرف شرط شروط استرداد مده سنه سنين سنوات شهر شهور سعر اسعار الفايده اعلي افضل احسن اقوي اكبر " +
   "مين انهي انهى بين الفرق و او مع عند عندي لدي فيه هو هي دي ده دا اللي الذي التي عشان علشان ازاي ازاى " +
   "امتي امتى قد منتجات منتج بيتصرف بتتصرف كل فين ياريت لو ينفع ممكن حضرتك محتاج محتاجه محتاجين توفير " +
   "اسلامي اسلاميه حلال شرعي ذهب فضه بورصه تحويل عمله اسهم استثمار دولار يورو استرليني ريال درهم جنيه " +
   "بيدي بيديني يعني معناها اعمل بيهم احطهم عارف محتار افضلهم شهري يومي ربع نصف سنوي استحقاق مقدم " +
   "نهايه اسحب سحب قبل بعد حاليا دلوقتي النهارده تاني جديد نفسه كده بردو عنده عندها واحده واحد كتير " +
   "سنتين سنتان شهرين اسبوعين عامين اعوام شهور شهرا " +
   "بتاع بتاعت حضرتك تبع تابع").split(" ")
    .forEach(function (w) { var n = norm(w); if (n) STOP[n] = 1; });

  // كلمات أسماء البنوك لا تُستخدم لمطابقة أسماء المنتجات (وإلا صار «مصر» منتجًا).
  var BANK_TOKEN = null;
  function bankTokens() {
    if (BANK_TOKEN) return BANK_TOKEN;
    var s2 = {};
    Object.keys(banks()).forEach(function (id) {
      var b = banks()[id] || {};
      [b.nameAr, b.nameEn, id].forEach(function (v) {
        toks(v).forEach(function (w) { if (w.length >= 2) s2[w] = 1; });
      });
      (ALIAS[id] || []).forEach(function (a2) { toks(a2).forEach(function (w) { if (w.length >= 2) s2[w] = 1; }); });
    });
    BANK_TOKEN = s2;
    return s2;
  }

  // كلمات عامة في السوق لا تعني منتجًا بعينه.
  var GENERIC = { "ذهب": 1, "فضه": 1, "اسعار": 1, "بورصه": 1, "تحويل": 1, "عمله": 1, "اسهم": 1, "توفير": 1 };

  function edit1(a, b) {
    if (Math.abs(a.length - b.length) > 1) return false;
    if (a === b) return true;
    var i = 0, j = 0, diff = 0;
    while (i < a.length && j < b.length) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++diff > 1) return false;
      if (a.length > b.length) i++;
      else if (b.length > a.length) j++;
      else { i++; j++; }
    }
    return true;
  }

  function contentTokens(t) {
    var bt = bankTokens();
    return toks(t).filter(function (w) {
      if (w.length < 3) return false;
      var bare = w.replace(/^(ال|لل|بال|ل|ب)/, "");
      if (STOP[w] || STOP[bare]) return false;
      if (bt[w] || bt[bare]) return false;
      if (GENERIC[w] || GENERIC[bare]) return false;
      return true;
    });
  }

  function scoreName(qTokens, name) {
    var nt = toks(name), ns = nt.join(" "), score = 0, hits = 0, longest = 0, ltok = "";
    qTokens.forEach(function (t) {
      if (ns.indexOf(t) >= 0) { score += (nt.indexOf(t) >= 0 ? 3 : 2); hits++; if (t.length > longest) { longest = t.length; ltok = t; } return; }
      if (t.length >= 4 && nt.some(function (w) { return w.length >= 3 && (w.indexOf(t) === 0 || t.indexOf(w) === 0 || edit1(w, t)); })) { score += 1.5; hits++; if (t.length > longest) { longest = t.length; ltok = t; } }
    });
    return { score: score, hits: hits, longest: longest, ltok: ltok };
  }

  // يرجع أفضل المنتجات المطابقة لاسم مذكور في السؤال.
  // القاعدة: كلمتان معبّرتان أو أكثر، أو كلمة واحدة طويلة (5 أحرف فأكثر) تطابق كلمة كاملة في الاسم.
  function tokenFrequency(w, all) {
    var c = 0;
    for (var i = 0; i < all.length; i++) if (norm(all[i].name).indexOf(w) >= 0) c++;
    return c;
  }

  function matchProducts(t, bankId, limit) {
    var all = products();
    var pool = bankId ? all.filter(function (p) { return p.bankId === bankId; }) : all;
    // داخل بنك معيّن، الكلمة الشائعة على مستوى الموقع قد تكون مميِّزة (مثل «الثلاثية»)
    var qt = contentTokens(t).filter(function (w) {
      return tokenFrequency(w, all) <= 12 || (bankId && tokenFrequency(w, pool) <= 3);
    });
    var freqOf = {};
    qt.forEach(function (w) { freqOf[w] = tokenFrequency(w, all); });
    var out = [];
    if (!qt.length) return [];
    products().forEach(function (p) {
      if (p.discontinued) return;
      if (bankId && p.bankId !== bankId) return;
      var sc = scoreName(qt, p.name);
      sc.freq = sc.ltok && freqOf[sc.ltok] !== undefined ? freqOf[sc.ltok] : 99;
      // كلمات الاسم التي لم تُذكر في السؤال: الأقل هو الأقرب لاسم المنتج المطلوب
      var extra = Math.max(0, toks(p.name).length - sc.hits);
      if (sc.hits >= 2 && sc.score >= 4) out.push({ p: p, score: sc.score + sc.hits, extra: extra });
      else if (sc.hits === 1 && sc.score >= 3 && (sc.longest >= 5 || sc.freq <= 3)) out.push({ p: p, score: sc.score + sc.hits, extra: extra });
    });
    out.sort(function (x, y) { return y.score - x.score || x.extra - y.extra; });
    return out.slice(0, limit || 3).map(function (x) { return x.p; });
  }

  /* ================= 8. نص الجواب ================= */

  function unitOf(cur) { return cur === "usd" ? "دولار" : cur === "egp" || !cur ? "جم" : (CUR_LABEL[cur] || ""); }

  function basisText(p, M) {
    if (p.rankNote) return p.rankNote;
    if (p.basisUnknown) return "أساس الترتيب: النسبة المعلنة كما وردت في المصدر";
    if (p.termAvgRate !== undefined && p.termAvgRate !== null)
      return "أساس الترتيب: متوسط العائد على مدة الشهادة = " + Number(p.termAvgRate).toFixed(2) + "%";
    if (p.rateType === "variable" && p.category === "certificates") return "أساس الترتيب: العائد الحالي (متغير)";
    if (p.tiers && p.tiers.length > 1) return "أساس الترتيب: أعلى معدل معلن (يختلف حسب الشريحة أو المدة)";
    if (p.rateType === "variable") return "أساس الترتيب: أعلى معدل معلن (متغير)";
    return "أساس الترتيب: عائد ثابت طوال المدة";
  }

  function rateText(p) {
    if (p.rateDisplay) return p.rateDisplay;
    if (p.headlineRate !== null && p.headlineRate !== undefined) return Number(p.headlineRate).toFixed(2) + "%";
    return null;
  }

  function links(p) {
    var out = "<a href=\"" + esc(prodUrl(p)) + "\">صفحة المنتج</a>";
    if (p.sourceUrl) out += " · <a href=\"" + esc(p.sourceUrl) + "\" target=\"_blank\" rel=\"noopener\">المصدر الرسمي</a>";
    return out;
  }

  // أساس الترتيب بكلمات قليلة، ولا يُذكر أصلًا عندما يكون عائدًا ثابتًا واضحًا.
  function basisShort(p, M) {
    if (p.rankNote) return "الأساس: العائد السنوي التقريبي";
    if (p.basisUnknown) return "الأساس: النسبة كما وردت في المصدر";
    if (p.termAvgRate !== undefined && p.termAvgRate !== null) return "الأساس: متوسط العائد على المدة " + Number(p.termAvgRate).toFixed(2) + "%";
    if (p.rateType === "variable") return "الأساس: العائد الحالي (متغير)";
    if (p.tiers && p.tiers.length > 1) return "الأساس: أعلى معدل معلن";
    return "";
  }

  function productLine(p, M, opts) {
    opts = opts || {};
    var rate = EN ? (enRate(p) || rateText(p)) : rateText(p);
    var s = "• <b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n";
    s += "   العائد: " + (rate ? esc(rate) : NA) + "\n";
    if (opts.annual != null) s += "   العائد السنوي التقديري ≈ " + fmtNum(opts.annual) + " " + unitOf(opts.cur) + " في السنة (إجمالي قبل الضرائب)\n";
    var rt = M ? rankRateFor(p, M) : null;
    var head = p.headlineRate !== null && p.headlineRate !== undefined ? Number(p.headlineRate) : null;
    if (rt !== null && isFinite(rt) && rt > 0 && M && p.category !== "accounts" && (head === null || Math.abs(rt - head) > 0.01))
      s += "   السنوي المعتمد لمدة " + esc(termLabel(M)) + ": " + rt.toFixed(2) + "%\n";
    if (!opts.brief) {
      var bs = basisShort(p, M);
      if (bs) s += "   " + esc(bs) + "\n";
      if (p.minAmount && (opts.showMin || opts.amount)) s += "   الحد الأدنى: " + esc(EN ? (enMin(p) || p.minAmount) : p.minAmount) + "\n";
    }
    s += "   " + links(p);
    return s;
  }

  function safeAnnual(p, amount, M) {
    if (!amount) return null;
    if (p.calcNA || p.basisUnknown) return null;
    var min = minimumOf(p);
    if (min && amount < min) return null;
    var r = rateForTerm(p, M);
    var rate = (r !== null && isFinite(r)) ? r : (p.headlineRate != null ? Number(p.headlineRate) : null);
    if (rate == null || !isFinite(rate) || rate <= 0) return null;
    var plain = false;
    if (p.rateType === "fixed") {
      var uniq = {};
      (p.tiers || []).forEach(function (t) { var m = String(t.rate || "").match(/\d+(?:\.\d+)?/); if (m) uniq[m[0]] = 1; });
      plain = Object.keys(uniq).length <= 1;
    } else if (r !== null) {
      var h = tenorHit(p, M);
      plain = !!(h && /سنو/.test(norm(String(h.t.rate || ""))));
    }
    if (!plain) return null;
    return Math.round(amount * rate / 100);
  }

  // شروط الاسترداد: خانة الاسترداد، ثم شرط الكسر، ثم ملاحظة منشورة تتحدث عن الاسترداد.
  function redemptionText(p) {
    if (p.redemption) return p.redemption;
    if (p.breakPenalty) return p.breakPenalty;
    var ns = (p.notes || []).filter(function (n) { return /استرداد/.test(String(n)); });
    return ns.length ? ns.join(" — ") : "";
  }

  function sortedByRate(list, M) {
    return list.slice().sort(function (a, b) { return rankRateFor(b, M) - rankRateFor(a, M); });
  }

  // الترتيب بالمبلغ المتوقع في السنة: المنتجات التي يمكن حساب مبلغها أولًا، ثم الباقي بالعائد.
  function sortedByAmount(list, amount, M) {
    if (!amount) return sortedByRate(list, M);
    return list.slice().sort(function (a, b) {
      var aa = safeAnnual(a, amount, M), bb = safeAnnual(b, amount, M);
      if (aa != null && bb == null) return -1;
      if (aa == null && bb != null) return 1;
      if (aa != null && bb != null && aa !== bb) return bb - aa;
      return rankRateFor(b, M) - rankRateFor(a, M);
    });
  }

  // سطر التقدير: إجمالي على النسبة المنشورة، بلا أي حساب ضرائب.
  var GROSS_NOTE = "التقدير = المبلغ × النسبة المنشورة، إجمالي قبل أي ضرائب (لا تتوفر معالجة ضريبية في بيانات الموقع)، وليس عرضًا من البنك.";

  function liveList() { return products().filter(function (p) { return !p.discontinued && !p.unverified; }); }


  /* ================= اللغة: إنجليزي على الصفحات الإنجليزية ================= */

  var EN = false, EN_MAP = null, EN_MAP_LOADING = false;
  function isENMode() {
    try {
      if (typeof document === "undefined") return false;
      if (/^\/en(\/|$)/.test(location.pathname)) return true;
      var q = new URLSearchParams(location.search).get("lang");
      if (q === "en") return true;
      if (q === "ar") return false;
      var l = document.documentElement && document.documentElement.getAttribute("lang");
      if (l && /^en/i.test(l)) return true;
      return localStorage.getItem("eb_lang") === "en";
    } catch (e) { return false; }
  }
  function loadENMap() {
    if (EN_MAP || EN_MAP_LOADING || typeof fetch !== "function") return;
    EN_MAP_LOADING = true;
    fetch("/data/en.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (x) { EN_MAP = x || {}; EN_MAP_LOADING = false; })
      .catch(function () { EN_MAP = {}; EN_MAP_LOADING = false; });
  }

  // أسماء المنتجات والبنوك بالإنجليزي من نفس ملف الترجمة اللي الصفحة بتستخدمه.
  function enName(p) {
    if (!EN || !p) return p && p.name;
    if (EN_MAP && EN_MAP[p.name]) return EN_MAP[p.name];
    return p.name;
  }
  function enBank(id) {
    var b = banks()[id];
    if (!EN) return bankName(id);
    return (b && b.nameEn) || bankName(id);
  }

  // عبارات المحرك الثابتة: تُترجم كوحدة واحدة حتى تبقى الجملة سليمة.
  var EN_PHRASES = [
    ["التقدير = المبلغ × النسبة المنشورة، إجمالي قبل أي ضرائب (لا تتوفر معالجة ضريبية في بيانات الموقع)، وليس عرضًا من البنك.",
      "Estimate = amount × the published rate, gross before any tax (the site data carries no tax treatment). It is not a bank quote."],
    ["العائد السنوي التقديري ≈ ", "Estimated annual return ≈ "],
    [" في السنة (إجمالي قبل الضرائب)", " per year (gross, before tax)"],
    ["السنوي المعتمد لمدة ", "Annual figure used for "],
    ["الأعلى بحسب أساس الترتيب: ", "Higher on the ranking basis: "],
    ["مقارنة جانبية (كما وردت في المصادر الرسمية):", "Side-by-side comparison (as published in the official sources):"],
    ["مقارنة جانبية — أعلى عائد منشور لدى كل بنك (كما ورد في المصادر الرسمية):", "Side-by-side — the highest published rate at each bank (as published in the official sources):"],
    ["أعلى منتج منشور", "Top published product"],
    ["العائد المنشور", "Published rate"],
    ["الاسترداد قبل الميعاد", "Early redemption"],
    ["بنكًا", "banks"], ["بنوك", "banks"], ["بنكين", "two banks"], ["بنك واحد", "one bank"],
    ["الحد الأدنى كما ورد في المصادر الرسمية:", "Minimums as published in the official sources:"],
    ["شروط الاسترداد كما وردت في المصادر الرسمية", "Redemption terms as published in the official sources"],
    ["ينشرها):", " publishing them):"],
    ["لم أجد في بيانات الموقع ما يطابق سؤالك.", "I could not find anything in the site data matching your question."],
    ["يمكن السؤال مثلًا: ", "You can ask, for example: "],
    ["الخميس", "Thursday"], ["الأحد", "Sunday"], ["الاثنين", "Monday"], ["الثلاثاء", "Tuesday"],
    ["الأربعاء", "Wednesday"], ["الجمعة", "Friday"], ["السبت", "Saturday"],
    ["يناير", "January"], ["فبراير", "February"], ["مارس", "March"], ["أبريل", "April"], ["ابريل", "April"],
    ["مايو", "May"], ["يونيو", "June"], ["يوليو", "July"], ["أغسطس", "August"], ["اغسطس", "August"],
    ["سبتمبر", "September"], ["أكتوبر", "October"], ["اكتوبر", "October"], ["نوفمبر", "November"], ["ديسمبر", "December"],
    ["العائد السنوي التقديري لمبلغ ", "Estimated annual return on "],
    ["المبلغ أقل من الحد الأدنى المنشور للمنتج.", "The amount is below the product's published minimum."],
    ["غير متاح في المصدر", "Not available in the source"],
    ["لا توجد في بيانات الموقع ", "No matching products in the site data for "],
    ["لا توجد في بيانات ", "No products in the data for "],
    ["لا يوجد في بيانات ", "No product in the data of "],
    [" منتج باسم يطابق «", " matching the name «"],
    ["أقرب ما في البيانات:", "Closest products in the data:"],
    ["أعلى عائد متوقع لمبلغ ", "Best expected return for "],
    ["أفضل عائد متوقع لمبلغ ", "Best expected return for "],
    ["أعلى عائد ", "Highest rate "],
    ["أفضل ", "Best "],
    [" من بيانات الموقع (", " — from the site data ("],
    [" مطابق):", " matching):"],
    [" مطابقًا:", " matching:"],
    [" منتجات", " products"],
    [" منتجًا", " products"],
    [" منتج", " product"],
    [" بحسب العائد:", " by rate:"],
    ["أعلى ", "Top "],
    [" للمبلغ ده", " for this amount"],
    [" في بيانات الموقع: ", " in the site data: "],
    [" في بيانات ", " in the data of "],
    ["القائمة الكاملة: ", "Full list: "],
    ["كل منتجات ", "All products of "],
    ["كل شهادات", "All certificates"],
    ["كل ودائع", "All deposits"],
    ["كل حسابات", "All accounts"],
    [" في الموقع", " on the site"],
    ["الحاسبة بمبلغ ", "Calculator for "],
    ["العائد: ", "Rate: "],
    ["المدة: ", "Term: "],
    ["دورية الصرف: ", "Payout: "],
    ["الحد الأدنى: ", "Minimum: "],
    ["المصاريف الدورية: ", "Periodic fees: "],
    ["التجديد: ", "Renewal: "],
    ["ملاحظة: ", "Note: "],
    ["الأساس: ", "Basis: "],
    ["صفحة المنتج", "Product page"],
    ["المصدر الرسمي", "Official source"],
    [" لمدة ", " for "],
    [" في ", " in "],
    [" بعملة ", " in "],
    [" بمبلغ ", " for "],
    [" بدورية صرف ", " paying "],
    [" (إسلامية)", " (Islamic)"],
    ["الأرقام كما وردت في صفحات البنوك الرسمية، ولكل منتج تاريخ مراجعة في صفحته.",
      "The figures are as published on the banks' official pages, and every product carries a review date."],
    ["للحساب التفصيلي حسب دورية الصرف: ", "For the payout-by-payout calculation: "],
    ["الحاسبة في الصفحة الرئيسية", "the calculator on the home page"],
    ["لو محتاج الفلوس بعد ", "If you need the money after "],
    ["، دي أوعية مدتها ", ", these products run for "],
    [" وتستحق في الميعاد ده:", " and mature then:"],
    ["الفلوس تكون متاحة عند الاستحقاق", "The money is available at maturity"],
    [" بعد ", " after "],
    [" من الأوعية المطابقة منشور لها شرط استرداد قبل الميعاد في صفحة المنتج",
      " of the matching products publish an early-redemption condition on the product page"],
    [" — مفيش شرط استرداد منشور في بياناتها", " — none of them publishes a redemption condition"],
    [" منشور لها شرط استرداد قبل الميعاد", " publish an early-redemption condition"],
    ["آخر تحديث للبيانات: ", "Data last updated: "],
    ["خلال آخر 7 أيام اتأكدنا من أرقام ", "In the last 7 days the figures of "],
    ["أكتر البنوك تحديثًا: ", "Most refreshed banks: "],
    ["أمثلة من اللي اتحدّث:", "Examples of what was refreshed:"],
    ["مفيش منتجات اتأكدنا من أرقامها خلال آخر 7 أيام؛ آخر تواريخ المراجعة المنشورة أقدم من كده.",
      "No product figures were re-verified in the last 7 days; the published review dates are older."],
    ["البنك المركزي: قرار ", "Central Bank: decision of "],
    ["ومن اللي اتشال من القوائم خلال آخر 7 أيام:", "Withdrawn from the listings in the last 7 days:"],
    ["مفيش منتجات شركات في بيانات الموقع", "No corporate products in the site data"],
    [" — كل المنتجات المنشورة في الموقع بشريحة أفراد، والمصادر اللي بنعتمد عليها (نشرات البنوك) بتنشر أسعار الأفراد فقط.",
      " — every published product is on the individual segment, and the bank bulletins we rely on publish individual rates only."],
    ["لو عندك منتج شركات بعينه منشور رسميًا، ابعته ونضيفه من مصدره.",
      "If you have a specific corporate product published officially, send it and we will add it from its source."],
    ["منتجات شريحة الشركات في بيانات الموقع: ", "Corporate-segment products in the site data: "],
    ["البنك المذكور («", "The bank you named («"],
    ["») غير موجود في بيانات الموقع.", "») is not in the site data."],
    ["الموقع يغطي ", "The site covers "],
    [" بنكًا؛ يمكن اختيار البنك من الصفحة الرئيسية.", " banks; you can pick the bank on the home page."],
    ["أنهي مدة تهمّك؟", "Which term matters to you?"],
    ["تحب نتكلم عن إيه؟", "What would you like to look at?"],
    ["أنهي بنك؟", "Which bank?"],
    ["قصدت أي منتج؟", "Which product did you mean?"],
    ["حدّد المنتجين أو التصنيفين المطلوب مقارنتها، مثال: «قارن شهادة ابن مصر وشهادة القمة».",
      "Name the two products or categories to compare, for example: «compare the three-year certificate with Al-Qimma»."],
    ["أهلًا بك. اسأل عن أي شهادة أو وديعة أو حساب أو صندوق من بيانات الموقع: العائد، المدة، الحد الأدنى، دورية الصرف، شروط الاسترداد، أو مقارنة منتجين.",
      "Welcome. Ask about any certificate, deposit, account or fund in the site data: rate, term, minimum, payout, redemption terms, or a comparison of two products."],
    ["اكتب سؤالك عن أي وعاء ادخاري في الموقع.", "Type your question about any savings product on the site."],
    ["لم تُحمَّل بيانات الموقع بعد. يرجى المحاولة بعد قليل.", "The site data has not loaded yet. Please try again in a moment."],
    ["والحد الأدنى؟", "What is the minimum?"],
    ["وشروط الاسترداد؟", "What are the redemption terms?"],
    ["ودورية الصرف؟", "How often does it pay out?"],
    ["وعلى 500 ألف؟", "And on 500,000?"],
    ["وعلى ", "And on "],
    ["أعلى عائد شهادة 3 سنوات", "Highest 3-year certificate rate"],
    ["أعلى عائد شهادة سنة", "Highest 1-year certificate rate"],
    ["أعلى عائد شهادة 5 سنوات", "Highest 5-year certificate rate"],
    ["أعلى عائد وديعة سنة", "Highest 1-year deposit rate"],
    ["أعلى عائد وديعة 3 سنوات", "Highest 3-year deposit rate"],
    ["أعلى عائد حساب توفير", "Highest savings-account rate"],
    ["شهادات بنك مصر", "Banque Misr certificates"],
    ["إيه أعلى عائد شهادة 3 سنوات؟", "What is the highest 3-year certificate rate?"],
    ["ودائع", "deposits"],
    ["شهادات", "certificates"],
    ["حسابات", "accounts"],
    ["صناديق", "funds"],
    ["شهادة", "certificate"],
    ["وديعة", "deposit"],
    ["حساب", "account"],
    ["صندوق", "fund"],
    ["الترتيب بحسب أعلى عائد منشور لكل بنك، وكل منتج بصفحته ومصدره.",
      "Ranked by the highest published rate at each bank; every product carries its page and source."],
    ["أعلى العوائد بحسب البنك — ", "Top rates by bank — "],
    ["شهادات وودائع", "certificates and deposits"],
    [" (منتج واحد في الموقع)", " (one product on the site)"],
    [" (منتجان في الموقع)", " (two products on the site)"],
    [" في الموقع)", " on the site)"],
    ["سنوات", "years"],
    ["سنتين", "two years"],
    ["سنة", "one year"],
    ["شهور", "months"],
    ["شهرين", "two months"],
    ["شهر", "month"],
    ["أيام", "days"],
    ["يوم", "day"],
    ["أسبوع", "week"],
    ["شهري", "monthly"],
    ["ربع سنوي", "quarterly"],
    ["نصف سنوي", "semi-annual"],
    ["سنوي", "annual"],
    ["يومي", "daily"],
    ["عند الاستحقاق", "at maturity"],
    ["غير متاح في نشرة المنتج", "Not available in the product bulletin"],
    ["الأساس: العائد الحالي (متغير)", "Basis: current rate (variable)"],
    ["الأساس: أعلى معدل معلن", "Basis: highest published rate"],
    ["الأساس: عائد ثابت طوال المدة", "Basis: fixed rate for the whole term"],
    ["إجمالي قبل الضرائب", "gross before tax"],
    ["مبلغ ", "Amount "],
    [" أقل من الحد الأدنى المنشور لأغلب الأوعية؛ الأرقام فوق على أساس النسبة المنشورة فقط، راجع الحد الأدنى لكل منتج.",
      " is below the published minimum of most products; the figures above are on the published rate only, so check each product's minimum."]
  ];

  var EN_SORTED = null;
  function enPhrases() {
    if (!EN_SORTED) EN_SORTED = EN_PHRASES.slice().sort(function (a, b) { return b[0].length - a[0].length; });
    return EN_SORTED;
  }

  function enText(txt) {
    if (!EN || !txt) return txt;
    var out = String(txt);
    // أسماء المنتجات والبنوك أولًا حتى لا تترجم كلمة بكلمة
    products().forEach(function (p) {
      if (!p || !p.name) return;
      var en = EN_MAP && EN_MAP[p.name];
      if (en && out.indexOf(p.name) >= 0) out = out.split(p.name).join(en);
    });
    Object.keys(banks()).forEach(function (id) {
      var b = banks()[id] || {};
      if (b.nameAr && b.nameEn && out.indexOf(b.nameAr) >= 0) out = out.split(b.nameAr).join(b.nameEn);
    });
    enPhrases().forEach(function (pair) {
      if (out.indexOf(pair[0]) >= 0) out = out.split(pair[0]).join(pair[1]);
    });
    return out.replace(/—\s*—/g, "—").replace(/\s+([,.])/g, "$1");
  }

  // يترجم النص داخل HTML مع ترك الوسوم كما هي.
  function enHtml(html) {
    if (!EN) return html;
    return String(html).split(/(<[^>]+>)/).map(function (part, i) {
      if (i % 2 === 1) return part;           // وسم أو سمة
      return enText(part);
    }).join("");
  }

  // نسبة مئوية بالإنجليزي من الرقم المنشور نفسه، بدل نص المصدر العربي.
  function enRate(p) {
    var r = p && p.headlineRate;
    if (r === null || r === undefined || !isFinite(Number(r))) return null;
    return Number(r).toFixed(2) + "% " + (p.rateType === "variable" ? "(variable)" : "(fixed)");
  }

  // الحد الأدنى: نترجم الأشكال الشائعة، وأي نص تاني يفضل زي ما المصدر كتبه.
  function enMin(p) {
    var m = String((p && p.minAmount) || "");
    if (!m) return null;
    if (/غير متاح/.test(m)) return null;
    var a = m.match(/^([\d,\.]+)\s*جم\s*ومضاعفات\s*([\d,\.]+)/);
    if (a) return a[1] + " EGP and multiples of " + a[2];
    a = m.match(/^([\d,\.]+)\s*جم\s*ومضاعفاتها/);
    if (a) return a[1] + " EGP and multiples";
    a = m.match(/^([\d,\.]+)\s*جم/);
    if (a) return a[1] + " EGP" + (m.length > a[0].length ? " — " + m.slice(a[0].length).trim() : "");
    return m;
  }

  function enDur(p) {
    var d = String((p && p.duration) || "");
    if (!d) return null;
    if (/مفتوح|مرن/.test(d)) return "open (flexible)";
    return enText(d);
  }

  // هل فيه نص عربي فاضل في الجواب؟ (بيانات المصدر بتفضل عربي)
  // أسئلة إنجليزي: نحوّلها لمصطلحات المحرك العربية، والجواب يترجم تلقائيًا بعد كده.
  var EN_WORDS = [
    [/\bwhat changed\b|\bwhat's new\b/gi, "ايه اللي اتغير"],
    [/\b(i )?(need|want) (the|my) money\b|\bneed it\b|\bi'll need\b/gi, "محتاج الفلوس"],
    [/\bafter\b/gi, "بعد"],
    [/\bone\b/gi, "1"], [/\btwo\b/gi, "2"], [/\bthree\b/gi, "3"], [/\bfour\b/gi, "4"], [/\bfive\b/gi, "5"],
    [/\bsix\b/gi, "6"], [/\bseven\b/gi, "7"], [/\beight\b/gi, "8"], [/\bnine\b/gi, "9"], [/\bten\b/gi, "10"],
    [/\bthousand\b/gi, "ألف"], [/\bmillion\b/gi, "مليون"],
    [/\b(certificates?|cds?)\b/gi, "شهادة"],
    [/\b(time )?deposits?\b/gi, "وديعة"],
    [/\b(accounts?|savings accounts?)\b/gi, "حساب"],
    [/\bfunds?\b/gi, "صندوق"],
    [/\bminimums?\b|\bmin\b/gi, "الحد الأدنى"],
    [/\b(rate|interest|yield)s?\b/gi, "عائد"],
    [/\bearly (redemption|withdrawal)\b|\bredemption\b/gi, "استرداد"],
    [/\bfees?\b/gi, "مصاريف"],
    [/\bislamic\b/gi, "اسلامي"],
    [/\bcompare\b|\bcomparison\b|\bvs\.?\b|\bversus\b/gi, "قارن"],
    [/\b(best|highest|top|maximum|max)\b/gi, "أعلى"],
    [/\b(years?|yrs?)\b/gi, "سنوات"],
    [/\bmonths?\b/gi, "شهور"],
    [/\bweeks?\b/gi, "أسابيع"],
    [/\bdays?\b/gi, "أيام"],
    [/\bmonthly\b/gi, "شهري"],
    [/\bquarterly\b/gi, "ربع سنوي"],
    [/\b(semi-?annual|half-?yearly)\b/gi, "نصف سنوي"],
    [/\b(annual(ly)?|yearly)\b/gi, "سنوي"],
    [/\bdaily\b/gi, "يومي"],
    [/\b(dollars?|usd)\b/gi, "دولار"],
    [/\b(euros?|eur)\b/gi, "يورو"],
    [/\b(pounds?|egp)\b/gi, "جنيه"],
    [/\bin banque misr\b|\bat banque misr\b/gi, "في بنك مصر"]
  ];
  function enToAr(q) {
    var t = " " + String(q || "") + " ";
    Object.keys(banks()).forEach(function (id) {
      var b = banks()[id] || {};
      if (b.nameEn && b.nameAr) {
        var re = new RegExp("\\b" + String(b.nameEn).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "gi");
        t = t.replace(re, b.nameAr);
      }
    });
    if (EN_MAP) {
      products().forEach(function (pr) {
        var en = pr && EN_MAP[pr.name];
        if (!en || String(en).length < 4) return;
        if (t.toLowerCase().indexOf(String(en).toLowerCase()) >= 0) {
          var re2 = new RegExp(String(en).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
          t = t.replace(re2, pr.name);
        }
      });
    }
    EN_WORDS.forEach(function (pair) { t = t.replace(pair[0], pair[1]); });
    return t.replace(/\s+/g, " ").trim();
  }

  function hasArabic(t) { return /[\u0600-\u06FF]/.test(String(t || "")); }
  var EN_SOURCE_NOTE = " Product details that the banks publish only in Arabic are shown as published.";

  function enChips(list) {
    if (!EN || !list) return list;
    return list.map(function (c) {
      if (typeof c === "string") return enText(c);
      if (c && c.label) return { label: enText(c.label), href: c.href };
      return c;
    });
  }

  /* ================= 9. تحليل السؤال ================= */

  function parse(q) {
    var t = norm(EN ? enToAr(q) : q);
    var P = { q: q, t: t, en: !!EN, cat: catOf(t), bank: bankOf(t), amount: amountOf(t), cur: currencyOf(t),
      payout: payoutOf(t), attr: attrOf(t), top: /اعلي|افضل|احسن|اقوي|اكبر|اعظم|اقصي|مين/.test(t),
      islamic: /اسلامي|اسلاميه|حلال|شرعي/.test(t),
      rateType: /متغير/.test(t) ? "variable" : /ثابت/.test(t) ? "fixed" : null,
      term: termFromText(t),
      segment: /(^|\s)(لشركات|للشركات|شركات|كوربوريت|corporate)/.test(t) ? "corporate"
        : /(^|\s)(لافراد|للافراد|افراد|الافراد|retail)/.test(t) ? "retail" : null,
      purpose: /محتاج|هحتاج|محتاجه|هسحب|هفك|افك|هصرف|هحتاجها|محتاجها|هستلم/.test(t),
      changes: /(ايه|اي|إيه|إيش)\s*(اللي|اللى)\s*اتغير|اخر\s*(تحديث|تحديثات|تغييرات)|الجديد في الموقع|تحديثات الموقع|what changed|what.s new/.test(t),
      compare: /الفرق بين|فرق بين|قارن|مقارنه|مقارنه بين/.test(t),
      bestBank: /احسن بنك|افضل بنك|انهي بنك|مين احسن|مين افضل|احسن بنوك|افضل بنوك/.test(t),
      explain: /يعني ايه|يعني اي|معناها|معني|ازاي بيتحسب|ليه/.test(t) };
    var bs = banksInText(t);
    if (bs.length >= 2 && /ولا|ام |أم |مقابل|افضل من|أفضل من|احسن من/.test(t)) P.compare = true;
    var nq = t.match(/اعلي\s*(\d+)|(\d+)\s*(شهادات|ودائع|حسابات|منتجات)/);
    if (nq) { var nn = parseInt(nq[1] || nq[2], 10); if (nn >= 2 && nn <= 10) P.n = nn; }
    if (P.attr === "rate" && P.payout && /دوريه|بتتصرف|بيصرف|تصرف/.test(t)) P.attr = "payout";
    var mb = t.match(/بنك\s+([^\s]+)/);
    if (mb && !P.bank && mb[1].length >= 4 && !/^ل/.test(mb[1]) &&
        !STOP[mb[1]] && !STOP[mb[1].replace(/^ال/, "")] && !bankTokens()[mb[1]] &&
        !/^(في|علي|عن|من|الي|اللي|ده|دي|دا|مصر)$/.test(mb[1])) P.unknownBank = mb[1];
    return P;
  }

  function filterBase(P, list) {
    var M = P.term && P.term.months;
    return (list || liveList()).filter(function (p) {
      if (P.cat && P.cat !== "funds" && p.category !== P.cat) return false;
      if (P.bank && p.bankId !== P.bank) return false;
      if (P.islamic && !p.islamic) return false;
      if (P.rateType && p.rateType !== P.rateType) return false;
      if (P.payout) {
        var pay = norm(p.payout || "");
        if (!PAYOUT_TEST[P.payout].test(pay) && !/حسب|مختاره/.test(pay)) return false;
      }
      if (M && p.category !== "accounts" && matchesTerm(p, M) !== true) return false;
      if (P.amount) { var min = minimumOf(p); if (min && P.amount < min) return false; }
      if (P.segment === "retail" && p.segment && p.segment !== "أفراد") return false;
      return true;
    });
  }

  function headLine(P, extra) {
    var s = P.top ? "أعلى عائد " : "";
    s += P.cat ? CAT_AR[P.cat] : "شهادات وودائع";
    if (P.term && P.term.months) s += " لمدة " + (P.term.months >= 1 ? termLabel(P.term.months) : (P.term.raw || "أقل من شهر"));
    if (P.bank) s += " في " + bankName(P.bank);
    if (P.islamic) s += " (إسلامية)";
    if (P.cur && P.cur !== "egp") s += " بعملة " + (CUR_LABEL[P.cur] || P.cur);
    if (P.amount) s += " بمبلغ " + fmtNum(P.amount) + " " + unitOf(P.cur || currentCurrency());
    return s + (extra || "");
  }

  function naText(msg) { return "<span class='qa-na'>غير متاح في المصدر</span> — " + msg; }

  // «لا توجد في بيانات بنك مصر شهادات لمدة 5 سنوات.» بدل صياغة عامة.
  function noneText(P) {
    var what = P.cat ? CAT_AR[P.cat] : "شهادات وودائع";
    if (P.term && P.term.months) what += " لمدة " + (P.term.months >= 1 ? termLabel(P.term.months) : (P.term.raw || "أقل من شهر"));
    if (P.islamic) what += " إسلامية";
    if (P.payout) what += " بدورية صرف " + payoutLabel(P.payout);
    if (P.cur && P.cur !== "egp") what += " بعملة " + (CUR_LABEL[P.cur] || P.cur);
    return P.bank ? ("لا توجد في بيانات " + esc(bankName(P.bank)) + " " + what + ".")
      : ("لا توجد في بيانات الموقع " + what + ".");
  }

  // وصف المجموعة المطلوبة بلا صيغة الترتيب (يُستخدم في رسائل «غير متاح»).
  function whatLabel(P) {
    var s = P.cat ? CAT_AR[P.cat] : "شهادات وودائع";
    if (P.term && P.term.months) s += " لمدة " + (P.term.months >= 1 ? termLabel(P.term.months) : (P.term.raw || "أقل من شهر"));
    if (P.bank) s += " في " + bankName(P.bank);
    if (P.islamic) s += " (إسلامية)";
    if (P.cur && P.cur !== "egp") s += " بعملة " + (CUR_LABEL[P.cur] || P.cur);
    if (P.payout) s += " بدورية صرف " + payoutLabel(P.payout);
    return s;
  }

  function closestLines(P, n) {
    var pool = liveList();
    if (P.cat) pool = pool.filter(function (p) { return p.category === P.cat; });
    if (P.bank) pool = pool.filter(function (p) { return p.bankId === P.bank; });
    if (!pool.length) {
      if (P.bank) return "";   // لا نعرض منتجات بنك آخر مكان البنك المطلوب
      pool = liveList().filter(function (p) { return p.category === "certificates"; });
    }
    var top = sortedByRate(pool, P.term && P.term.months).filter(function (p) { return rankRateFor(p, P.term && P.term.months) >= 0; }).slice(0, n || 3);
    if (!top.length) return "";
    return "\nأقرب ما في البيانات:\n" + top.map(function (p) { return productLine(p, P.term && P.term.months, { brief: true }); }).join("\n");
  }

  /* ================= 10. الأجوبة ================= */

  function rankAnswer(P) {
    var M = P.term && P.term.months;
    var list = filterBase(P).filter(function (p) { return rankRateFor(p, M) >= 0; });
    if (!P.cat) list = list.filter(function (p) { return p.category === "certificates" || p.category === "deposits"; });
    if (!list.length) {
      return { html: naText(noneText(P)) + closestLines(P), kind: "unanswered" };
    }
    var top = (P.amount ? sortedByAmount(list, P.amount, M) : sortedByRate(list, M)).slice(0, P.n || 3);
    var html = headLine(P) + " — من بيانات الموقع (" + nProducts(list.length) + " مطابق):\n";
    if (P.amount) html = (P.top ? "أعلى " : "أفضل ") + "عائد متوقع لمبلغ " + fmtNum(P.amount) + " " + unitOf(P.cur || currentCurrency()) +
      " في " + (P.cat ? CAT_AR[P.cat] : "شهادات وودائع") + (P.term && P.term.months ? " لمدة " + termLabel(P.term.months) : "") +
      (P.bank ? " في " + bankName(P.bank) : "") + " — " + nProducts(list.length) + " مطابقًا:\n";
    html += top.map(function (p) {
      var a = P.amount ? safeAnnual(p, P.amount, M) : null;
      return productLine(p, M, { amount: P.amount, annual: a, cur: P.cur || currentCurrency() });
    }).join("\n");
    html += "\nالأرقام كما وردت في صفحات البنوك الرسمية، ولكل منتج تاريخ مراجعة في صفحته.";
    if (P.amount) html += "\n" + GROSS_NOTE;
    if (P.amount && P.amount < 5000) html += "\nمبلغ " + fmtNum(P.amount) + " " + unitOf(P.cur || currentCurrency()) + " أقل من الحد الأدنى المنشور لأغلب الأوعية؛ الأرقام فوق على أساس النسبة المنشورة فقط، راجع الحد الأدنى لكل منتج.";
    if (P.amount) html += "\nللحساب التفصيلي حسب دورية الصرف: " + '<a href="/?amt=' + encodeURIComponent(P.amount) + (P.bank ? "&bank=" + encodeURIComponent(P.bank) : "") + '">الحاسبة في الصفحة الرئيسية</a>';
    return { html: html, kind: "rank", ids: top.map(function (p) { return p.id; }) };
  }

  function listAnswer(P) {
    var list = filterBase(P);
    if (!list.length) {
      return { html: naText("لا توجد في بيانات الموقع " + headLine(P) + ".") + closestLines(P), kind: "unanswered" };
    }
    var M = P.term && P.term.months;
    var head = headLine(P) + (P.payout ? " بدورية صرف " + payoutLabel(P.payout) : "") +
      " في بيانات الموقع: " + nProducts(list.length) + ".";
    var top = (P.amount ? sortedByAmount(list, P.amount, M) : sortedByRate(list, M)).slice(0, 3);
    var html = head + (list.length === 1 ? "\n" : "\n" + (P.amount ? "أعلى عائد متوقع" : "أعلى") + " " + Math.min(3, list.length) + (P.amount ? " للمبلغ ده" : " بحسب العائد") + ":\n") +
      top.map(function (p) {
        var a = P.amount ? safeAnnual(p, P.amount, M) : null;
        return productLine(p, M, { brief: true, amount: P.amount, annual: a, cur: P.cur || currentCurrency() });
      }).join("\n");
    if (P.amount) html += "\n" + GROSS_NOTE;
    var otherCur = (P.cur || currentCurrency()) !== "egp";
    var link = P.bank ? bankUrl(P.bank) : (otherCur ? null : CAT_PAGE[P.cat]);
    if (link) html += "\nالقائمة الكاملة: <a href=\"" + esc(link) + "\">" +
      (P.bank ? "كل منتجات " + bankName(P.bank) : (CAT_PAGE_LABEL[P.cat] || "كل المنتجات")) + "</a>";
    return { html: html, kind: "list", ids: top.map(function (p) { return p.id; }) };
  }

  function payoutLabel(k) {
    return { monthly: "شهري", quarterly: "ربع سنوي", semiannual: "نصف سنوي", annual: "سنوي", daily: "يومي", maturity: "عند الاستحقاق" }[k] || k;
  }

  function detailAnswer(P, p) {
    var M = P.term && P.term.months;
    var s = "<b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n";
    var rate = EN ? (enRate(p) || rateText(p)) : rateText(p);
    s += "العائد: " + (rate ? esc(rate) : NA) + (p.rateType === "variable" && !EN ? " (متغير)" : "") + "\n";
    s += "المدة: " + (p.duration ? esc(EN ? (enDur(p) || p.duration) : p.duration) : NA) + "\n";
    s += "دورية الصرف: " + (p.payout ? esc(p.payout) : NA) + "\n";
    s += "الحد الأدنى: " + (p.minAmount ? esc(EN ? (enMin(p) || p.minAmount) : p.minAmount) : NA) + "\n";
    var red = redemptionText(p);
    if (red) s += "الاسترداد قبل الميعاد: " + esc(red) + "\n";
    else if (P.attr === "redemption") s += "الاسترداد قبل الميعاد: " + NA + "\n";
    if (p.periodicFees && (P.attr === "fees" || !/غير متاح/.test(p.periodicFees))) s += "المصاريف الدورية: " + esc(p.periodicFees) + "\n";
    if (p.renewal && P.attr === "renewal") s += "التجديد: " + esc(p.renewal) + "\n";
    var note = (p.notes || []).filter(function (n) { return !/استرداد/.test(String(n)); })[0];
    if (note && String(note).length <= 150) s += "ملاحظة: " + esc(note) + "\n";
    if (P.amount) {
      var a = safeAnnual(p, P.amount, M);
      if (a != null) s += "العائد السنوي التقديري لمبلغ " + fmtNum(P.amount) + " " + unitOf(P.cur || currentCurrency()) + " ≈ " + fmtNum(a) + " " + unitOf(P.cur || currentCurrency()) + " في السنة (إجمالي قبل الضرائب)\n";
      else if (minimumOf(p) && P.amount < minimumOf(p)) s += "المبلغ أقل من الحد الأدنى المنشور للمنتج.\n";
    }
    s += links(p);
    return { html: s, kind: "product", ids: [p.id] };
  }

  function attrAnswer(P, list) {
    var M = P.term && P.term.months;
    var L = list || filterBase(P);
    if (!L.length) return { html: naText("لا توجد في بيانات الموقع " + headLine(P) + ".") + closestLines(P), kind: "unanswered" };

    if (P.attr === "redemption") {
      var withR = L.filter(function (p) { return !!redemptionText(p); });
      if (!withR.length) return { html: naText("البنك لا ينشر شروط الاسترداد لهذه المجموعة في المصادر المعتمدة.") + closestLines(P), kind: "unanswered" };
      var top = sortedByRate(withR, M).slice(0, 3);
      return { html: "شروط الاسترداد كما وردت في المصادر الرسمية (" + nProducts(withR.length) + " ينشرها):\n" +
        top.map(function (p) {
          return "• <b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n   " + esc(redemptionText(p)) + "\n   " + links(p);
        }).join("\n"), kind: "redemption" };
    }

    if (P.attr === "min") {
      var withMin = L.filter(function (p) { return p.minAmount && !/غير متاح/.test(p.minAmount); });
      var top2 = sortedByRate(withMin.length ? withMin : L, M).slice(0, 5);
      return { html: "الحد الأدنى كما ورد في المصادر الرسمية:\n" +
        top2.map(function (p) {
          return "• <b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n   الحد الأدنى: " + (p.minAmount ? esc(EN ? (enMin(p) || p.minAmount) : p.minAmount) : NA) + "\n   " + links(p);
        }).join("\n"), kind: "min" };
    }

    if (P.attr === "payout") {
      var counts = {}, order = [];
      L.forEach(function (p) {
        var v = String(p.payout || "").trim();
        if (!v || /غير متاح/.test(v)) return;
        if (!counts[v]) { counts[v] = 0; order.push(v); }
        counts[v]++;
      });
      if (!order.length) return { html: naText("لا ينشر المصدر دورية صرف لهذه المجموعة.") + closestLines(P), kind: "unanswered" };
      order.sort(function (a, b) { return counts[b] - counts[a]; });
      return { html: "دوريات الصرف المنشورة لـ" + headLine(P) + ":\n" +
        order.slice(0, 6).map(function (v) { return "• " + esc(v) + " — " + nProducts(counts[v]); }).join("\n") +
        "\nكل منتج يعرض دوريته في بطاقته وصفحته.", kind: "payout" };
    }

    if (P.attr === "fees") {
      var withF = L.filter(function (p) { return p.periodicFees && !/غير متاح/.test(p.periodicFees); });
      if (!withF.length) return { html: naText("المصادر لا تنشر مصاريف دورية لهذه المجموعة؛ المصاريف تُطلب من البنك.") + closestLines(P), kind: "unanswered" };
      return { html: "المصاريف الدورية كما وردت في المصادر (" + nProducts(withF.length) + "):\n" +
        withF.slice(0, 3).map(function (p) {
          return "• <b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n   " + esc(p.periodicFees) + "\n   " + links(p);
        }).join("\n"), kind: "fees" };
    }

    if (P.attr === "variable") {
      var v = L.filter(function (p) { return p.rateType === "variable"; });
      var topv = sortedByRate(v, M).slice(0, 3);
      return { html: "العائد المتغير في الموقع: النسبة ترتبط بسعر البنك المركزي أو بسعر اليوم، وتتغير مع قرار البنك — ولهذا تعرض البطاقة «بسعر اليوم».\n" +
        "المتغير في هذه المجموعة: " + v.length + " منتجًا.\n" +
        (topv.length ? "أعلاها حاليًا:\n" + topv.map(function (p) { return productLine(p, M, { brief: true }); }).join("\n") : ""), kind: "variable" };
    }

    return rankAnswer(P);
  }

  function cbeAnswer() {
    var k = KB(), n = (k && k.cbeNote) || null, r = (k && k.cbeRates) || null;
    if (!n && !r) return { html: naText("بيانات البنك المركزي غير محمّلة الآن."), kind: "unanswered" };
    var s = "أسعار البنك المركزي المصري";
    if (n && n.decisionDate) s += " (قرار " + n.decisionDate + ")";
    s += ":\n";
    if (n && n.depositRate) s += "• عائد الإيداع: " + n.depositRate + "\n• عائد الإقراض: " + n.lendingRate + "\n• العملية الرئيسية: " + n.mainOperationRate + "\n• معدل الخصم: " + n.discountRate + "\n";
    else if (r) s += "• عائد الإيداع: " + r.deposit + "%\n• عائد الإقراض: " + r.lending + "\n• العملية الرئيسية: " + r.mainOperation + "\n";
    if (n && n.changeSummary) s += esc(n.changeSummary) + "\n";
    var u = (n && n.sourceUrl) || (r && r.sourceUrl);
    if (u) s += "المصدر: <a href=\"" + esc(u) + "\" target=\"_blank\" rel=\"noopener\">بيان البنك المركزي</a>";
    return { html: s, kind: "cbe" };
  }

  function categoryDiff(P) {
    var accs = liveList().filter(function (p) { return p.category === "accounts"; });
    var certs = liveList().filter(function (p) { return p.category === "certificates"; });
    var deps = liveList().filter(function (p) { return p.category === "deposits"; });
    var topA = sortedByRate(accs, null).slice(0, 2), topC = sortedByRate(certs, null).slice(0, 2);
    var s = "التصنيف في الموقع:\n" +
      "• الحساب: يمكن السحب منه في أي وقت — " + accs.length + " حسابًا.\n" +
      "• الشهادة والوديعة: مرتبطة بمدة محددة — " + certs.length + " شهادة و" + deps.length + " وديعة.\n" +
      "ولهذا تُقارن الشهادات والودائع بالمدة، والحسابات تُقارن بالرصيد ودورية الصرف.\n";
    if (topA.length) s += "\nأعلى حساب حاليًا:\n" + topA.map(function (p) { return productLine(p, null, { brief: true }); }).join("\n");
    if (topC.length) s += "\nأعلى شهادة حاليًا:\n" + topC.map(function (p) { return productLine(p, null, { brief: true }); }).join("\n");
    s += "\n<a href=\"" + CAT_PAGE.accounts + "\">كل الحسابات</a> · <a href=\"" + CAT_PAGE.certificates + "\">كل الشهادات</a> · <a href=\"" + CAT_PAGE.deposits + "\">كل الودائع</a>";
    return { html: s, kind: "diff" };
  }

  // جدول مقارنة بعمودين: الصفوف صفات والعمودان المنتجان.
  function cmpTable(heads, rows) {
    var h = '<table class="qa-cmp"><thead><tr><th></th>';
    heads.forEach(function (x) { h += "<th>" + x + "</th>"; });
    h += "</tr></thead><tbody>";
    rows.forEach(function (r) {
      h += "<tr><th>" + esc(r[0]) + "</th>" + r.slice(1).map(function (v) { return "<td>" + (v || NA) + "</td>"; }).join("") + "</tr>";
    });
    return h + "</tbody></table>";
  }

  function compareProducts(P) {
    var p1 = P.p1, p2 = P.p2, M = P.term && P.term.months;
    if (!p1 || !p2) return null;
    var r1 = rankRateFor(p1, M), r2 = rankRateFor(p2, M);
    var rows = [
      ["العائد", rateText(p1) ? esc(EN ? (enRate(p1) || rateText(p1)) : rateText(p1)) : NA,
        rateText(p2) ? esc(EN ? (enRate(p2) || rateText(p2)) : rateText(p2)) : NA],
      ["المدة", p1.duration ? esc(p1.duration) : NA, p2.duration ? esc(p2.duration) : NA],
      ["دورية الصرف", p1.payout ? esc(p1.payout) : NA, p2.payout ? esc(p2.payout) : NA],
      ["الحد الأدنى", p1.minAmount ? esc(EN ? (enMin(p1) || p1.minAmount) : p1.minAmount) : NA,
        p2.minAmount ? esc(EN ? (enMin(p2) || p2.minAmount) : p2.minAmount) : NA]
    ];
    if (redemptionText(p1) || redemptionText(p2))
      rows.push(["الاسترداد قبل الميعاد", redemptionText(p1) ? esc(redemptionText(p1)) : NA, redemptionText(p2) ? esc(redemptionText(p2)) : NA]);
    if (P.amount) {
      var a1 = safeAnnual(p1, P.amount, M), a2 = safeAnnual(p2, P.amount, M);
      rows.push(["العائد السنوي التقديري لمبلغ " + fmtNum(P.amount) + " " + unitOf(P.cur || currentCurrency()),
        a1 != null ? "≈ " + fmtNum(a1) : NA, a2 != null ? "≈ " + fmtNum(a2) : NA]);
    }
    var heads = [
      "<b>" + esc(p1.name) + "</b><br><span class=\"qa-cmp-bank\">" + esc(bankName(p1.bankId)) + "</span>",
      "<b>" + esc(p2.name) + "</b><br><span class=\"qa-cmp-bank\">" + esc(bankName(p2.bankId)) + "</span>"
    ];
    var s = "مقارنة جانبية (كما وردت في المصادر الرسمية):\n" + cmpTable(heads, rows);
    if (r1 >= 0 && r2 >= 0) s += "\nالأعلى بحسب أساس الترتيب: " + esc(r1 >= r2 ? p1.name : p2.name) + " (" + Math.max(r1, r2).toFixed(2) + "%).";
    if (P.amount) s += "\n" + GROSS_NOTE;
    s += "\n" + esc(p1.name) + ": " + links(p1) + "\n" + esc(p2.name) + ": " + links(p2);
    return { html: s, kind: "compare", ids: [p1.id, p2.id] };
  }

  // يفصل السؤال إلى مرجعين عند «و» الملتصقة باسم نوع («... وشهادة القمة»).
  function twoRefs(t) {
    var w = t.split(/\s+/);
    for (var i = 1; i < w.length; i++) {
      if (/^و(?:ال)?(شهاد|وديع|حساب|صندوق|بنك)/.test(w[i]) || w[i] === "و" || w[i] === "او") {
        var left = w.slice(0, i).join(" ");
        var right = w.slice(i).join(" ").replace(/^(و|او)\s*/, "").replace(/^و/, "");
        if (left && right) return [left, right];
      }
    }
    return null;
  }

  function compareAnswer(P) {
    var two = twoRefs(P.t);
    if (two) {
      var a = matchProducts(two[0], P.bank, 2)[0], b = matchProducts(two[1], P.bank, 2)[0];
      if (a && b && a.id !== b.id) { var r0 = compareProducts({ p1: a, p2: b, term: P.term }); if (r0) return r0; }
    }
    // منتجان بالاسم
    var found = matchProducts(P.t, P.bank, 4);
    if (found.length >= 2) {
      var r = compareProducts({ p1: found[0], p2: found[1], term: P.term });
      if (r) return r;
    }
    // تصنيفان
    var hasAcc = /حساب/.test(P.t), hasCert = /شهاد/.test(P.t), hasDep = /وديع|ودايع/.test(P.t);
    if ((hasAcc && (hasCert || hasDep)) || (hasCert && hasDep)) return categoryDiff(P);
    // بنكان
    var banksIn = banksInText(P.t);
    if (banksIn.length >= 2) {
      var cids = [], rows = [];
      banksIn.slice(0, 3).forEach(function (id) {
        var list = filterBase({ cat: P.cat, term: P.term, payout: P.payout, cur: P.cur, islamic: P.islamic, amount: P.amount }).filter(function (p) { return p.bankId === id; });
        var top = sortedByRate(list, P.term && P.term.months)[0];
        if (top) cids.push(top.id);
        rows.push(["أعلى عائد منشور", top ? esc(top.name) + " — " + esc(rateText(top) || "غير متاح في المصدر") : NA,
          top ? links(top) : NA]);
        // صفوف إضافية: صف لكل بنك في عمود
      });
      var heads = banksIn.slice(0, 2).map(function (id) { return "<b>" + esc(bankName(id)) + "</b>"; });
      var rows2 = [["أعلى منتج منشور"], ["العائد المنشور"]];
      banksIn.slice(0, 2).forEach(function (id, i) {
        var list = filterBase({ cat: P.cat, term: P.term, payout: P.payout, cur: P.cur, islamic: P.islamic, amount: P.amount }).filter(function (p) { return p.bankId === id; });
        var top = sortedByRate(list, P.term && P.term.months)[0];
        rows2[0].push(top ? esc(top.name) : NA);
        rows2[1].push(top ? esc(rateText(top) || NA) : NA);
      });
      var out = "مقارنة جانبية — أعلى عائد منشور لدى كل بنك (كما ورد في المصادر الرسمية):\n" + cmpTable(heads, rows2);
      banksIn.slice(0, 2).forEach(function (id) {
        var list = filterBase({ cat: P.cat, term: P.term, payout: P.payout, cur: P.cur, islamic: P.islamic, amount: P.amount }).filter(function (p) { return p.bankId === id; });
        var top = sortedByRate(list, P.term && P.term.months)[0];
        if (top) out += "\n" + esc(bankName(id)) + ": " + links(top);
      });
      return { html: out, kind: "compare", ids: cids };
    }
    return { html: naText("حدّد المنتجين أو التصنيفين المطلوب مقارنتهما، مثال: «قارن شهادة ابن مصر وشهادة القمة».") + closestLines(P), kind: "unanswered" };
  }


  function fundsAnswer(P) {
    var fs = funds().filter(function (f) { return !P.bank || f.bankId === P.bank; });
    if (!fs.length) return { html: naText("لا توجد صناديق منشورة لهذا البنك في بيانات الموقع."), kind: "unanswered" };
    var s = (P.bank ? bankName(P.bank) + " — " : "") + "صناديق الاستثمار في بيانات الموقع: " + fs.length + ".\n";
    s += fs.slice(0, 4).map(function (f) {
      var line = "• <b>" + esc(f.officialName || f.name || "") + "</b> — " + esc(bankName(f.bankId)) + "\n";
      if (f.type) line += "   النوع: " + esc(f.type) + "\n";
      if (f.navPrice) line += "   سعر الوثيقة: " + esc(f.navPrice) + "\n";
      if (f.publishedPerformance) line += "   الأداء المنشور: " + esc(f.publishedPerformance) + "\n";
      if (f.reviewedDate) line += "   آخر مراجعة: " + esc(f.reviewedDate) + "\n";
      line += "   " + (f.sourceUrl ? "<a href=\"" + esc(f.sourceUrl) + "\" target=\"_blank\" rel=\"noopener\">المصدر الرسمي</a>" : NA);
      return line;
    }).join("\n");
    s += "\n<a href=\"" + CAT_PAGE.funds + "\">صفحة الصناديق</a>";
    return { html: s, kind: "funds" };
  }

  function fallbackAnswer(P) {
    var msg = "لم أجد في بيانات الموقع ما يطابق سؤالك.";
    var s = naText(msg) + closestLines(P, 3) +
      "\nيمكن السؤال مثلًا: «أعلى عائد شهادة 3 سنوات»، «الحد الأدنى لشهادة ابن مصر»، «شروط استرداد الودائع»، «أسعار البنك المركزي»، «قارن شهادة ابن مصر وشهادة القمة».";
    return { html: s, kind: "unanswered" };
  }

  /* ================= 11. سياق المحادثة ================= */

  // آخر ما جرى في المحادثة: بنك، نوع، مدة، مبلغ، عملة، وآخر منتج عرضناه.
  var SESSION = {};
  function resetSession() { SESSION = {}; }
  function byId(id) {
    if (!id) return null;
    var l = products();
    for (var i = 0; i < l.length; i++) if (l[i].id === id) return l[i];
    return null;
  }

  // سؤال متابعة: ربط صريح في أوله، أو سؤال قصير بلا موضوع جديد.
  function isFollowUp(t) {
    if (!t) return false;
    if (/^(طيب|وكمان|كمان|وبعدين|وامتي|وامتى|والحد|والاسترداد|والدوريه|والعائد|والفايده|والمده|وعلي|وايه كمان|و في|و برضه|و نفس)/.test(t)) return true;
    if (/^و\s/.test(t) || /^و\d/.test(t)) return true;
    var hasSubject = /شهاد|وديع|حساب|صندوق|بنك/.test(t) || /\d/.test(t);
    if (!hasSubject && t.split(" ").length <= 4 && /عائد|فايده|حد|استرداد|دوريه|مصاريف|تجديد|متغير/.test(t)) return true;
    return false;
  }

  function mergeSession(P) {
    var c = SESSION;
    if (!c.cat && !c.bank && !c.productId && !c.term) return P;
    if (!P.cat && c.cat) P.cat = c.cat;
    if (!P.bank && c.bank) P.bank = c.bank;
    if (!P.term && c.term) P.term = c.term;
    if (!P.amount && c.amount) P.amount = c.amount;
    if (!P.cur && c.cur) P.cur = c.cur;
    if (!P.payout && c.payout) P.payout = c.payout;
    P.follow = true;
    P.ctxProduct = c.productId || null;
    return P;
  }

  function remember(P, res) {
    if (!P) return;
    if (P.bank) SESSION.bank = P.bank;
    if (P.cat) SESSION.cat = P.cat;
    if (P.term) SESSION.term = P.term;
    if (P.amount) SESSION.amount = P.amount;
    if (P.cur) SESSION.cur = P.cur;
    if (P.payout) SESSION.payout = P.payout;
    if (res && res.ids && res.ids.length) { SESSION.productId = res.ids[0]; SESSION.shown = res.ids.slice(0, 4); }
    if (res && res.kind === "unanswered") SESSION.productId = SESSION.productId || null;
  }

  // جواب قصير عن خاصية منتج سبق ذكره («والحد الأدنى؟»).
  function shortName(p) {
    var n = String(p.name || "").replace(/\s+—\s+.*$/, "").trim();
    var w = n.split(/\s+/), out = "";
    for (var i = 0; i < w.length; i++) {
      var t = (out ? out + " " : "") + w[i];
      if (t.length > 20 && i > 0) return out + "…";
      out = t;
    }
    return out;
  }

  function attrLabel(attr) {
    return attr === "min" ? "الحد الأدنى" : attr === "redemption" ? "الاسترداد قبل الميعاد"
      : attr === "payout" ? "دورية الصرف" : attr === "fees" ? "المصاريف الدورية"
      : attr === "renewal" ? "التجديد" : "العائد";
  }

  // جواب قصير عن خاصية منتج: يذكر اسم المنتج والبنك في أول سطر، ويقول إنه أول القائمة
  // عندما كان الجواب السابق يعرض أكثر من منتج، مع اقتراحات للتبديل إلى منتج آخر من القائمة.
  function attrOfProduct(P, p) {
    var v = null, label = attrLabel(P.attr);
    if (P.attr === "min") v = EN ? (enMin(p) || p.minAmount) : p.minAmount;
    else if (P.attr === "redemption") v = redemptionText(p);
    else if (P.attr === "payout") v = p.payout;
    else if (P.attr === "fees") v = p.periodicFees;
    else if (P.attr === "renewal") v = p.renewal;
    else v = rateText(p);

    var shown = SESSION.shown || [];
    var multi = shown.length > 1;
    var isFirst = multi && shown[0] === p.id;
    var head = "<b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + (isFirst ? " (أول القائمة)" : "");
    var html = head + "\n" + label + ": " + (v ? esc(v) : NA) + "\n" + links(p);

    var chips = [];
    if (multi) {
      shown.forEach(function (id) {
        if (id === p.id) return;
        var other = byId(id);
        if (other && chips.length < 2) chips.push(label + " لـ" + shortName(other));
      });
    }
    chips = chips.concat(chipsFor(P, { kind: "attr", ids: [p.id] }));
    return { html: html, kind: "attr", ids: [p.id], chips: chips.slice(0, 5) };
  }

  // اقتراحات المتابعة (أزرار تُرسل السؤال مباشرة).
  function chipsFor(P, res) {
    var out = [];
    if (res && res.kind === "changes") {
      return ["إيه أعلى عائد شهادة 3 سنوات؟", "شهادات بنك مصر", "أعلى عائد وديعة سنة"];
    }
    var id = res && res.ids && res.ids[0];
    var used = (res && res.kind === "attr" && P && P.attr) || null;
    var catWord = P && P.cat === "accounts" ? "حساب" : P && P.cat === "deposits" ? "وديعة" : "شهادة";
    if (id) {
      if (used !== "min") out.push("والحد الأدنى؟");
      if (used !== "redemption") out.push("وشروط الاسترداد؟");
      if (used !== "payout" && !(P && P.cat === "accounts")) out.push("ودورية الصرف؟");
      out.push(P && P.amount ? ("وعلى " + fmtNum(P.amount * 2) + "؟") : "وعلى 500 ألف؟");
    } else if (P && P.cat) {
      out.push("أعلى عائد " + (P.cat === "accounts" ? "حساب" : P.cat === "deposits" ? "وديعة" : "شهادة") + " سنة");
      out.push("أعلى عائد " + (P.cat === "accounts" ? "حساب" : P.cat === "deposits" ? "وديعة" : "شهادة") + " 3 سنوات");
    } else {
      out.push("أعلى عائد شهادة 3 سنوات");
      out.push("أعلى عائد وديعة سنة");
      out.push("شهادات بنك مصر");
    }
    // روابط للصفحات المفلترة داخل الموقع نفسه (فلتر البنك، صفحة النوع، الحاسبة بالمبلغ)
    var nav = [];
    if (P && P.bank) nav.push({ label: "كل منتجات " + bankName(P.bank) + " في الموقع", href: "/?bank=" + encodeURIComponent(P.bank) });
    else if (P && P.cat && CAT_PAGE[P.cat]) nav.push({ label: "كل " + CAT_AR[P.cat] + " في الموقع", href: CAT_PAGE[P.cat] });
    if (P && P.amount) nav.push({ label: "الحاسبة بمبلغ " + fmtNum(P.amount), href: "/?amt=" + encodeURIComponent(P.amount) + (P.bank ? "&bank=" + encodeURIComponent(P.bank) : "") });
    if (nav.length) out = out.slice(0, 4).concat(nav.slice(0, 2));
    // تبديل المدة: نفس النوع لمدة أخرى (سنة / 3 سنوات / 5 سنوات)
    if (P && P.cat && P.term && P.term.months) {
      var alt = [12, 36, 60].filter(function (m) { return m !== P.term.months; });
      if (alt.length) {
        var near = alt.sort(function (x, y) {
          var dx = Math.abs(x - P.term.months), dy = Math.abs(y - P.term.months);
          return dx - dy || x - y;
        })[0];
        out.push("و" + catWord + " " + termLabel(near) + "؟");
      }
    }
    return out.slice(0, 5);
  }

  /* ================= 12. الموجّه ================= */

  function bestBankAnswer(P) {
    var M = P.term && P.term.months;
    var list = filterBase(P).filter(function (p) { return rankRateFor(p, M) >= 0; });
    if (!P.cat) list = list.filter(function (p) { return p.category === "certificates" || p.category === "deposits"; });
    if (!list.length) return { html: naText(noneText(P)) + closestLines(P), kind: "unanswered" };
    var by = {}, counts = {};
    list.forEach(function (p) {
      var r = rankRateFor(p, M);
      counts[p.bankId] = (counts[p.bankId] || 0) + 1;
      if (!by[p.bankId] || r > by[p.bankId].r) by[p.bankId] = { r: r, p: p };
    });
    var ids = Object.keys(by).sort(function (x, y) { return by[y].r - by[x].r; }).slice(0, 5);
    var s = "أعلى العوائد بحسب البنك — " + (P.cat ? CAT_AR[P.cat] : "شهادات وودائع") +
      (M ? " لمدة " + termLabel(M) : "") + ":\n";
    s += ids.map(function (id) {
      var x = by[id];
      return "• <b>" + esc(bankName(id)) + "</b> — أعلى عائد " + x.r.toFixed(2) + "%: " + esc(x.p.name) +
        " (" + nProducts(counts[id]) + " في الموقع)\n   " + links(x.p);
    }).join("\n");
    s += "\nالترتيب بحسب أعلى عائد منشور لكل بنك، وكل منتج بصفحته ومصدره.";
    return { html: s, kind: "bestbank", ids: ids.map(function (id) { return by[id].p.id; }) };
  }

  // «محتاج الفلوس بعد سنة»: نطابق الاستحقاق مع المدة المطلوبة، لا أعلى عائد فقط.
  function maturityAnswer(P) {
    var M = P.term && P.term.months;
    var list = filterBase(P).filter(function (p) { return p.category === "certificates" || p.category === "deposits"; });
    if (!list.length) return { html: naText(noneText(P)) + closestLines(P), kind: "unanswered" };
    var top = (P.amount ? sortedByAmount(list, P.amount, M) : sortedByRate(list, M)).slice(0, 3);
    var withRed = list.filter(function (p) { return redemptionText(p); }).length;
    var s = "لو محتاج الفلوس بعد " + termLabel(M) + (P.bank ? " من " + bankName(P.bank) : "") +
      "، دي أوعية مدتها " + termLabel(M) + " وتستحق في الميعاد ده:\n";
    s += top.map(function (p) {
      var a = P.amount ? safeAnnual(p, P.amount, M) : null;
      return productLine(p, M, { amount: P.amount, annual: a, cur: P.cur || currentCurrency() });
    }).join("\n");
    s += "\nالفلوس تكون متاحة عند الاستحقاق" + (M ? " بعد " + termLabel(M) : "") + ". و" + nProducts(withRed) +
      " من الأوعية المطابقة منشور لها شرط استرداد قبل الميعاد في صفحة المنتج" +
      (withRed ? "" : " — مفيش شرط استرداد منشور في بياناتها") + ".";
    if (P.amount) s += "\n" + GROSS_NOTE;
    return { html: s, kind: "maturity", ids: top.map(function (p) { return p.id; }) };
  }

  // شريحة الشركات: البيانات المنشورة أفراد فقط، فنقولها صريحة ولا نخمّن.
  function segmentAnswer(P) {
    var M = P.term && P.term.months;
    // أي منتج منشور للشركات أو للأفراد والشركات معًا
    var corpish = liveList().filter(function (p) { return p.segment && /شركات/.test(String(p.segment)); });
    var match = corpish.filter(function (p) {
      if (P.cat && p.category !== P.cat) return false;
      if (P.bank && p.bankId !== P.bank) return false;
      if (M && p.category !== "accounts" && matchesTerm(p, M) !== true) return false;
      if (P.amount) { var mn = minimumOf(p); if (mn && P.amount < mn) return false; }
      return true;
    });
    if (match.length) {
      var out = "منتجات منشورة تشمل شريحة الشركات في بيانات الموقع: " + nProducts(match.length) + ".\n" +
        sortedByRate(match, M).slice(0, 3).map(function (p) {
          var tag = /أفراد/.test(String(p.segment)) ? " (منشور للأفراد والشركات معًا)" : "";
          return productLine(p, M, { brief: true }) + (tag ? "\n   " + tag : "");
        }).join("\n") +
        "\nالأسعار دي هي المنشورة في المصدر، ومفيش في البيانات تفصيل لأسعار الشركات بشكل منفصل.";
      return { html: out, kind: "list", ids: match.slice(0, 3).map(function (p) { return p.id; }) };
    }
    // مفيش منتج شركات مطابق: نوضح إن المصادر بتنشر أفراد، ونعرض اللي منشور فعلًا
    var ind = filterBase({ cat: P.cat || "certificates", bank: P.bank, term: P.term, cur: P.cur })
      .filter(function (p) { return !p.segment || p.segment === "أفراد"; });
    var top = sortedByRate(ind, M).slice(0, 3);
    var s2 = "البنوك في مصر بتنشر أسعار الأفراد بس، فمفيش أسعار شركات في بيانات الموقع أصلًا — مش إن الرقم ناقص من صفحة قريناها، الشريحة نفسها مش منشورة في نشرات البنوك اللي بنعتمد عليها.\n";
    if (top.length) {
      s2 += "اللي منشور هو شريحة الأفراد" + (P.cat ? " في " + CAT_AR[P.cat] : "") + (P.bank ? " في " + bankName(P.bank) : "") + "، وأعلى 3 فيها:\n" +
        top.map(function (p) { return productLine(p, M, { brief: true }); }).join("\n");
    } else {
      s2 += "ومفيش منتجات أفراد مطابقة للسؤال ده في البيانات المنشورة.";
    }
    s2 += "\nلو عندك منتج شركات بعينه منشور رسميًا، ابعته ونضيفه من مصدره.";
    return { html: s2, kind: "nodata", ids: top.map(function (p) { return p.id; }) };
  }

  var MONTH_AR = { "يناير": 1, "فبراير": 2, "مارس": 3, "ابريل": 4, "أبريل": 4, "مايو": 5, "يونيو": 6,
    "يوليو": 7, "اغسطس": 8, "أغسطس": 8, "سبتمبر": 9, "اكتوبر": 10, "أكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12 };

  // «17 ديسمبر 2026» → تاريخ ميلادي (أو null لو الصيغة غير معروفة).
  function parseArDate(str) {
    var m = String(str || "").match(/(\d{1,2})\s+(\S+)\s+(\d{4})/);
    if (!m) return null;
    var mo = MONTH_AR[m[2]];
    if (!mo) return null;
    return new Date(Date.UTC(Number(m[3]), mo - 1, Number(m[1])));
  }

  // «إيه اللي اتغير؟»: تاريخ آخر تحديث + المنتجات اللي اتأكدنا من أرقامها آخر 7 أيام + قرار المركزي + سجل الموقع.
  function changesAnswer(P, done) {
    var k = KB() || {};
    var weekAgo = new Date(Date.now() - 7 * 864e5);
    var fresh = liveList().filter(function (p) {
      var d = parseArDate(p.reviewedDate);
      return d && d >= weekAgo;
    });
    var lines = [];
    var lastUpd = (k.meta && k.meta.lastUpdated) || "";
    if (lastUpd) lines.push("آخر تحديث للبيانات: " + lastUpd + ".");
    if (fresh.length) {
      var byBank = {};
      fresh.forEach(function (p) { byBank[p.bankId] = (byBank[p.bankId] || 0) + 1; });
      var bankIds = Object.keys(byBank).sort(function (a, b) { return byBank[b] - byBank[a]; });
      lines.push("خلال آخر 7 أيام اتأكدنا من أرقام " + nProducts(fresh.length) + " في " + nBanks(bankIds.length) + ".");
      lines.push("أكتر البنوك تحديثًا: " + bankIds.slice(0, 4).map(function (id) { return bankName(id) + " (" + byBank[id] + ")"; }).join(" · ") + ".");
      var ex = sortedByRate(fresh, null).slice(0, 3);
      lines.push("أمثلة من اللي اتحدّث:\n" + ex.map(function (p) {
        return "• " + esc(p.name) + " — " + esc(bankName(p.bankId)) + " (" + esc(p.reviewedDate) + ")";
      }).join("\n"));
    } else {
      lines.push("مفيش منتجات اتأكدنا من أرقامها خلال آخر 7 أيام؛ آخر تواريخ المراجعة المنشورة أقدم من كده.");
    }
    var note = k.cbeNote || {};
    if (note.decisionDate) {
      lines.push("البنك المركزي: قرار " + note.decisionDate + " — " + (note.changeSummary || "") +
        (note.depositRate ? " (إيداع " + note.depositRate + " · إقراض " + note.lendingRate + ")" : "") + ".");
    }
    loadWithdrawn(function (w) {
      var gone = (w && w.products || []).filter(function (x) {
        var d = parseArDate(x.removedOn);
        return d && d >= weekAgo;
      });
      if (gone.length) {
        lines.push("ومن اللي اتشال من القوائم خلال آخر 7 أيام:\n" + gone.slice(0, 4).map(function (x) {
          return "• " + esc(x.nameAr || x.id) + " — " + esc(bankName(x.bankId)) + " (" + esc(x.removedOn) + ")" +
            (x.reasonAr ? ": " + esc(x.reasonAr) : "");
        }).join("\n"));
      }
      done({ html: lines.join("\n"), kind: "changes", ids: fresh.slice(0, 3).map(function (p) { return p.id; }) });
    });
  }

  var WITHDRAWN = null, WITHDRAWN_LOADING = false, WITHDRAWN_WAIT = [];
  function loadWithdrawn(done) {
    if (WITHDRAWN) return done(WITHDRAWN);
    WITHDRAWN_WAIT.push(done);
    if (WITHDRAWN_LOADING) return;
    WITHDRAWN_LOADING = true;
    var finish = function (x) {
      WITHDRAWN = x || { products: [] };
      var w = WITHDRAWN_WAIT.slice();
      WITHDRAWN_WAIT.length = 0;
      WITHDRAWN_LOADING = false;
      w.forEach(function (f) { f(WITHDRAWN); });
    };
    if (typeof fetch !== "function") return finish(null);
    fetch("/data/withdrawn.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(finish).catch(function () { finish(null); });
  }

  function nBanks(n) {
    if (n === 1) return "بنك واحد";
    if (n === 2) return "بنكين";
    return n <= 10 ? n + " بنوك" : n + " بنكًا";
  }

  function unknownBankAnswer(P) {
    return { html: naText("البنك المذكور («" + esc(P.unknownBank) + "») غير موجود في بيانات الموقع.") +
      "\nالموقع يغطي " + Object.keys(banks()).length + " بنكًا؛ يمكن اختيار البنك من الصفحة الرئيسية." + closestLines(P),
      kind: "unanswered" };
  }

  // سؤال توضيحي واحد عندما ينقص جزء مؤثر في الطلب، بدل التخمين أو إلقاء قائمة.
  function clarify(P) {
    var M = P.term && P.term.months;

    // مدة ناقصة لسؤال ترتيب على شهادات/ودائع: نسأل فقط إذا كانت الإجابة تتغيّر بالمدة
    if (P.top && !M && !P.bank && (P.cat === "certificates" || P.cat === "deposits")) {
      var noun = P.cat === "certificates" ? "شهادة" : "وديعة";
      var tops = {}, want = [];
      [12, 36, 60].forEach(function (t) {
        var sub = filterBase({ cat: P.cat, bank: P.bank, islamic: P.islamic, cur: P.cur, amount: P.amount, term: { months: t } })
          .filter(function (p) { return rankRateFor(p, t) >= 0; });
        if (!sub.length) return;
        want.push(t);
        var top = sortedByRate(sub, t)[0];
        if (top) tops[top.id] = 1;
      });
      if (want.length && Object.keys(tops).length > 1) {
        return { html: "أنهي مدة تهمّك؟", kind: "clarify",
          chips: want.map(function (t) { return "أعلى عائد " + noun + " " + termLabel(t) + (P.bank ? " في " + bankName(P.bank) : ""); }) };
      }
    }

    // لا نوع ولا بنك ولا منتج، والسؤال قصير مبهم: نسأل عن النوع
    if (!P.cat && !P.bank && !P.top && !P.attr && !P.amount && !M && P.t.split(" ").length <= 3) {
      return { html: "تحب نتكلم عن إيه؟", kind: "clarify",
        chips: ["أعلى عائد شهادة 3 سنوات", "أعلى عائد وديعة سنة", "أعلى عائد حساب توفير", "شهادات بنك مصر"] };
    }

    // منتج موجود في أكثر من بنك: نسأل عن البنك
    var cands = matchProducts(P.t, null, 6);
    if (!P.bank && cands.length > 1) {
      var banksSeen = [], chips = [];
      cands.forEach(function (p) {
        if (banksSeen.indexOf(p.bankId) >= 0) return;
        banksSeen.push(p.bankId);
        chips.push(p.name + " في " + bankName(p.bankId));
      });
      if (chips.length >= 2) return { html: "أنهي بنك؟", kind: "clarify", chips: chips.slice(0, 4) };
    }
    return null;
  }

  function answerWith(P, done) {
    var t = P.t;
    if (/المركزي|central bank/.test(t) && !P.bank) return done(cbeAnswer());
    if (P.changes) return changesAnswer(P, done);
    if (P.segment === "corporate") return done(segmentAnswer(P));
    if (P.purpose && P.term && P.term.months && !P.compare) return done(maturityAnswer(P));
    if (P.unknownBank) return done(unknownBankAnswer(P));
    if (P.cat === "funds") return done(fundsAnswer(P));
    if (P.compare) return done(compareAnswer(P));

    var cands = matchProducts(t, P.bank, 4);
    if (cands.length && (P.attr === "min" || P.attr === "redemption" || P.attr === "fees" || P.attr === "payout")) {
      if (cands.length === 1) return done(detailAnswer(P, cands[0]));
      return done(attrAnswer(P, cands));
    }
    if (P.explain && P.attr === "variable") return done(attrAnswer(P));
    if (cands.length === 1) return done(detailAnswer(P, cands[0]));
    if (cands.length > 1) {
      var qt = contentTokens(t);
      var s0 = scoreName(qt, cands[0].name).score, s1 = scoreName(qt, cands[1].name).score;
      if (s0 - s1 >= 3 || (P.bank && s0 >= 3)) return done(detailAnswer(P, cands[0]));
      return done({ html: "قصدت أي منتج؟\n" + cands.slice(0, 4).map(function (p) {
        return "• <b>" + esc(p.name) + "</b> — " + esc(bankName(p.bankId)) + "\n   العائد: " + esc(rateText(p) || "غير متاح في المصدر") + "\n   " + links(p);
      }).join("\n"), kind: "disambiguate" });
    }

    var allP = products();
    var nameTokens = contentTokens(t).filter(function (w) { return w.length >= 4 && tokenFrequency(w, allP) > 0; });
    if (!cands.length && P.bank && nameTokens.length && !P.top && !P.amount &&
        (P.attr === null || P.attr === "rate")) {
      var l0 = listAnswer(P);
      l0.html = "لا يوجد في بيانات " + esc(bankName(P.bank)) + " منتج باسم يطابق «" +
        esc(nameTokens.join(" ")) + "».\n" + l0.html;
      l0.kind = "list";
      return done(l0);
    }
    if (P.bestBank) return done(bestBankAnswer(P));
    if (P.attr === "variable" || P.attr === "redemption" || P.attr === "min" || P.attr === "fees") return done(attrAnswer(P));
    if (P.attr === "payout" || P.payout) return done(listAnswer(P));
    if (P.top || P.amount) return done(rankAnswer(P));
    if (P.bank || P.cat || P.islamic || P.term) return done(listAnswer(P));
    return done(fallbackAnswer(P));
  }

  function answer(q, done) {
    done = done || function () {};
    var userDone = done;
    done = function (res) {
      if (EN && res) {
        res.html = enHtml(res.html);
        if (res.chips) res.chips = enChips(res.chips);
        if (hasArabic(String(res.html || "").replace(/<[^>]+>/g, " "))) {
          res.html += "<br><span class='qa-note'>" + EN_SOURCE_NOTE + "</span>";
        }
      }
      userDone(res);
    };
    var raw = String(q || "");
    var P = parse(raw);
    if (!raw.trim()) return done({ html: "اكتب سؤالك عن أي وعاء ادخاري في الموقع.", kind: "empty" });
    if (/^(سلام|السلام عليكم|اهلا|هاي|مرحبا|هلا|صباح الخير|مساء الخير)/.test(P.t)) {
      return done({ html: "أهلًا بك. اسأل عن أي شهادة أو وديعة أو حساب أو صندوق من بيانات الموقع: العائد، المدة، الحد الأدنى، دورية الصرف، شروط الاسترداد، أو مقارنة منتجين.", kind: "greeting",
        chips: ["أعلى عائد شهادة 3 سنوات", "أعلى عائد وديعة سنة", "شهادات بنك مصر"] });
    }
    if (!KB() || !products().length) {
      // الصفحة لسه بتحمّل البيانات: نستنى لحد 15 ثانية ونرد بدل ما نقول «مش جاهز».
      var tries = 0;
      var wait = function () {
        tries++;
        if (KB() && products().length) return answer(q, userDone);
        if (tries > 100) {
          return userDone({ html: naText("بيانات الموقع لسه بتوصل. جرّب السؤال تاني بعد لحظة."), kind: "nodata" });
        }
        setTimeout(wait, 150);
      };
      return wait();
    }

    // متابعة لسؤال سابق: نورّث البنك/النوع/المدة/المبلغ/المنتج
    if (isFollowUp(P.t)) P = mergeSession(P);

    // متابعة عن خاصية: المنتج المذكور بالاسم أولًا، ثم المنتج الذي كان في السياق
    if (P.follow && P.attr && !P.top && !P.amount) {
      var named = matchProducts(P.t, P.bank, 2)[0];
      var cp = named || byId(P.ctxProduct);
      if (cp) {
        var r = attrOfProduct(P, cp);
        remember(P, r);
        return done(r);
      }
    }

    var finish = function (res) {
      if (!res.chips) res.chips = chipsFor(P, res);
      if (res.kind && MISS_KINDS[res.kind]) recordMiss(raw, res, P);
      remember(P, res);
      done(res);
    };

    var cl = P.changes ? null : clarify(P);
    if (cl) { remember(P, cl); return done(cl); }

    var cur = P.cur || currentCurrency();
    if (cur !== "egp" && cur !== currentCurrency()) {
      return currencyProducts(cur, function (list) {
        if (!list || !list.length) {
          return finish({ html: naText("لا توجد بيانات منشورة بعملة " + (CUR_LABEL[cur] || cur) + " في الموقع."), kind: "unanswered" });
        }
        VIEW = list;
        try { answerWith(P, function (r) { VIEW = null; r.currency = cur; finish(r); }); }
        catch (e) { VIEW = null; finish(fallbackAnswer(P)); }
      });
    }
    answerWith(P, finish);
  }

  /* ================= 12. الربط بالواجهة والتسجيل ================= */

  var PENDING_LOG = [];
  var MISS_KEY = "qa_misses_v1";
  var MISS_KINDS = { unanswered: 1, nodata: 1, disambiguate: 1 };
  // كل سؤال مالوش جواب في البيانات يتسجل: السؤال + البنك + المنتج + التاريخ.
  function recordMiss(q, res, P) {
    var rec = {
      d: new Date().toISOString().slice(0, 10),
      q: String(q || "").replace(/\s+/g, " ").trim().slice(0, 160),
      kind: (res && res.kind) || "unknown",
      bank: (P && P.bank) || "",
      bankName: (P && P.bank) ? bankName(P.bank) : "",
      product: (res && res.ids && res.ids[0]) || (P && P.ctxProduct) || "",
      cat: (P && P.cat) || "",
      term: (P && P.term && P.term.months) || ""
    };
    try {
      var arr = [];
      try { arr = JSON.parse(root.localStorage.getItem(MISS_KEY) || "[]") || []; } catch (e2) { arr = []; }
      arr.push(rec);
      while (arr.length > 200) arr.shift();
      root.localStorage.setItem(MISS_KEY, JSON.stringify(arr));
    } catch (e) {}
    try {
      var gc = root.goatcounter;
      if (gc && typeof gc.count === "function") {
        gc.count({
          path: "qa/miss/" + (rec.bank || "any") + "/" + rec.kind + "/" + (rec.cat || "x") + "/" + (rec.term || "x"),
          title: rec.q, event: true
        });
      }
    } catch (e) {}
  }
  function misses() {
    try { return JSON.parse(root.localStorage.getItem(MISS_KEY) || "[]"); } catch (e) { return []; }
  }
  function clearMisses() { try { root.localStorage.removeItem(MISS_KEY); } catch (e) {} return true; }

  function logAsk(q, res) {
    PENDING_LOG.push({ q: String(q || "").replace(/\s+/g, " ").trim().slice(0, 140), kind: (res && res.kind) || "unknown" });
    flushLog();
  }
  function flushLog() {
    var gc = root.goatcounter;
    if (!gc || typeof gc.count !== "function") return;
    while (PENDING_LOG.length) {
      var r = PENDING_LOG.shift();
      try {
        gc.count({ path: "qa/q/" + encodeURIComponent(r.q).slice(0, 160), title: r.q, event: true });
        gc.count({ path: "qa/ans/" + r.kind, event: true });
      } catch (e) {}
    }
  }

  function wire() {
    try {
      EN = isENMode();
      if (EN) loadENMap();
      var fab = document.getElementById("qa-fab"), panel = document.getElementById("qa-panel"),
          log = document.getElementById("qa-log"), form = document.getElementById("qa-form"),
          inp = document.getElementById("qa-in"), close = document.getElementById("qa-close");
      if (!fab || !panel || !log || !form || !inp) return;

      if (!document.getElementById("qa-chip-style")) {
        var st = document.createElement("style");
        st.id = "qa-chip-style";
        st.textContent = ".qa-chips{display:flex;flex-wrap:wrap;gap:6px;align-self:flex-end;max-width:94%}" +
          ".qa-chip{background:var(--eb-white);border:1.5px solid var(--eb-gold-2);color:var(--eb-ink);border-radius:999px;" +
          "padding:6px 11px;font-family:inherit;font-size:12px;font-weight:800;line-height:1.45;cursor:pointer;" +
          "white-space:normal;text-align:center;max-width:100%}" +
          ".qa-chip:hover{background:var(--eb-cream-10,#f7f3e8)}" +
          ".qa-cmp{width:100%;border-collapse:collapse;font-size:12px;margin:6px 0;background:var(--eb-white)}" +
          ".qa-cmp th,.qa-cmp td{border:1px solid var(--eb-line,#e4ddcc);padding:5px 6px;text-align:right;vertical-align:top;line-height:1.45}" +
          ".qa-cmp thead th{background:var(--eb-cream-10,#f7f3e8);font-weight:800}" +
          ".qa-cmp tbody th{background:var(--eb-cream-10,#f7f3e8);font-weight:800;white-space:nowrap}" +
          ".qa-cmp-bank{font-weight:400;font-size:11px;color:var(--eb-muted,#6b6657)}" +
          ".qa-note{font-size:11px;color:var(--eb-muted,#6b6657)}" +
          ".qa-wait{opacity:.85}.qa-dots{font-size:12px;color:var(--eb-muted,#6b6657)}";
        document.head.appendChild(st);
      }

      function push(role, html) {
        var d = document.createElement("div");
        d.className = "qa-msg " + (role === "user" ? "qa-user" : "qa-bot");
        d.innerHTML = html;
        log.appendChild(d);
        log.scrollTop = log.scrollHeight;
      }
      // اقتراحات متابعة قابلة للنقر، تُرسل السؤال مباشرة.
      function pushChips(list) {
        if (!list || !list.length) return;
        var wrap = document.createElement("div");
        wrap.className = "qa-chips";
        list.forEach(function (item) {
          var label = typeof item === "string" ? item : (item && item.label);
          var href = typeof item === "string" ? null : (item && item.href);
          if (!label) return;
          if (href) {
            var a = document.createElement("a");
            a.className = "qa-chip qa-chip-link";
            a.href = href;
            a.textContent = label;
            wrap.appendChild(a);
            return;
          }
          var b = document.createElement("button");
          b.type = "button";
          b.className = "qa-chip";
          b.textContent = label;
          b.addEventListener("click", function () { wrap.remove(); ask(label); });
          wrap.appendChild(b);
        });
        log.appendChild(wrap);
        log.scrollTop = log.scrollHeight;
      }
      function ask(q) {
        q = String(q || "").trim();
        if (!q) return;
        push("user", esc(q));
        // رد فوري: سطر انتظار يتحول للجواب نفسه أول ما يجهز
        var holder = document.createElement("div");
        holder.className = "qa-msg qa-bot qa-wait";
        holder.innerHTML = "<span class='qa-dots'>ثانية واحدة…</span>";
        log.appendChild(holder);
        log.scrollTop = log.scrollHeight;
        var t0 = Date.now();
        answer(q, function (res) {
          holder.className = "qa-msg qa-bot";
          holder.innerHTML = res.html;
          pushChips(res.chips);
          logAsk(q, res);
          log.scrollTop = log.scrollHeight;
          if (root.QA && root.QA.lastTiming) { root.QA.lastTiming.answerMs = Date.now() - t0; }
        });
      }
      fab.classList.add("qa-ready");
      fab.addEventListener("click", function () { panel.classList.add("open"); fab.style.display = "none"; inp.focus(); });
      if (close) close.addEventListener("click", function () { panel.classList.remove("open"); fab.style.display = ""; });
      form.addEventListener("submit", function (e) { e.preventDefault(); var q = inp.value; inp.value = ""; ask(q); });
      root.addEventListener("load", function () { setTimeout(flushLog, 1200); });
    } catch (e) {}
  }

  var API = { version: VERSION, answer: answer, parse: parse, norm: norm, termFromText: termFromText,
    reset: function () { resetSession(); }, session: function () { return SESSION; },
    misses: misses, clearMisses: clearMisses, lastTiming: { answerMs: null },
    setLang: function (x) { EN = x === "en"; if (EN) loadENMap(); return EN; },
    enHtml: function (h) { return enHtml(h); },
    rankRateFor: rankRateFor, minimumOf: minimumOf, matchProducts: matchProducts, bankOf: bankOf,
    setView: function (l) { VIEW = l; }, currentCurrency: currentCurrency };

  root.QA = API;
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wire);
    else wire();
  }
})(typeof window !== "undefined" ? window : globalThis);
