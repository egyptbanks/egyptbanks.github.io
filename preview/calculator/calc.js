/* حاسبة العائد — 20 Dec 2026
   Ranks certificates and deposits by the money they are expected to pay for the amount and term the
   visitor types. Every rate comes from the product's own published rows through engine.js (the site's own
   calculation code); a product whose rate cannot be resolved from its source is left out of the ranking
   and counted in the note under it. No estimate, no model knowledge, no hand-typed figure. */
(function () {
  "use strict";

  var CALC = window.CALC, RANK = window.RANK;
  var LANG = "ar";
  try {
    var q = new URLSearchParams(location.search).get("lang");
    LANG = (q || localStorage.getItem("eb_lang") || "ar") === "en" ? "en" : "ar";
  } catch (e) { LANG = "ar"; }
  var EN = LANG === "en";
  document.documentElement.lang = EN ? "en" : "ar";
  document.documentElement.dir = EN ? "ltr" : "rtl";

  var T = EN ? {
    docTitle: "Return calculator — Banks in Egypt",
    title: "Return calculator",
    sub: "Type the amount and the term to see the products that fit, ranked by the pounds you would actually receive.",
    back: "Main site →",
    amount: "Amount", amountPh: "Enter the amount", amountUnit: "EGP",
    amountHint: "In Egyptian pounds. The minimum differs from one product to another.",
    term: "Term", termHint: "How long you will keep the money. Only products whose published term covers it are shown.",
    months: "months", years: "years",
    all: "All", certificates: "Certificates", deposits: "Deposits",
    curNote: "Calculated in Egyptian pounds — before taxes and fees",
    resTitle: "Ranked by expected return", sort: "Arithmetic order by expected return — not a rating and not a recommendation of any bank",
    varTitle: "Variable return", varSort: "Today's published rate — the bank changes it",
    countFixed: "{n} fixed-return products", countFixedOne: "1 fixed-return product", countVar: "{n} variable-return products", countVarOne: "1 variable-return product",
    varEmpty: "No variable-return product matches this amount and term.",
    countOne: "1 product fits", countMany: "{n} products fit",
    countNone: "No product fits",
    empty: "Type the amount and the term to see the ranking.",
    noMatch: "No product matches this amount and term. Try another term.",
    showAll: "Show all {n} results", showLess: "Show the first 10",
    annual: "a year", upfront: "paid upfront", variable: "variable",
    totalSub: "expected return",
    exclTitle: "Not in the ranking",
    rTerm: "term does not match the product's published term",
    rTermUnknown: "the official source does not state a clear term",
    rSegment: "the rate depends on the customer segment the bank classifies you in",
    rBelow: "amount is below the product's minimum",
    rNa: "rate not published in the source",
    rZero: "the bank publishes a zero rate",
    rOther: "data incomplete in the source",
    rPick: "the rate depends on a choice made on the product page (payout frequency or tier)",
    rNoMin: "the bank publishes no minimum amount, so no return is calculated",
    eq: "Expected return = amount × annual rate × (term in months ÷ 12)",
    methodTitle: "The equation and the assumptions",
    method: [
      "<b>The rate</b> is the one the product publishes for your amount and term: the balance band your amount falls in, the term row, and the payout frequency shown on each row.",
      "<b>Simple interest, not compound.</b> The return paid out is not reinvested, so the total over the term is the annual rate × the number of years.",
      "<b>The amount</b> is the one you typed. If the product publishes a minimum step or a maximum balance, the figure is computed on that published step or cap.",
      "<b>The term</b> is the one you typed. Only products whose published term covers it are ranked; a 3-year certificate never appears for a 1-year term.",
      "<b>Payout frequency:</b> where a product publishes more than one, the row uses the frequency its card opens on, and the row says which one.",
      "<b>The ranking is for the fixed / published rate only.</b> A variable-return product (linked to the corridor rate, daily variable, mudaraba or a projected profit) is listed in its own section under the results, marked «Variable return», and never heads the ranking.",
      "<b>Variable rates</b> are computed at today's published rate. The bank changes them with its own decisions.",
      "<b>Before taxes and fees.</b> Where a product publishes a tax or an exemption, it is written on its row.",
      "<b>A product with an unpublished figure is not estimated.</b> It is left out of the ranking and counted under it with the reason.",
      "<b>The ranking is arithmetic.</b> It orders the expected return, nothing else: no rating, no preference, no recommendation of any bank.",
      "<b>The source and the review date</b> of every figure are on the product's own page, linked in its row."
    ],
    footer: "A personal initiative, not affiliated with any bank. The figures are indicative and come from each bank's official sources; the official source prevails. Every figure is reviewed and dated."
  } : {
    docTitle: "حاسبة العائد — البنوك في مصر",
    title: "حاسبة العائد",
    sub: "اكتب المبلغ والمدة، وتشوف الأوعية المناسبة مرتبة بالمصري اللي هيتقبض فعليًا.",
    back: "الموقع الرئيسي ←",
    amount: "المبلغ", amountPh: "ادخل المبلغ هنا", amountUnit: "جم",
    amountHint: "بالجنيه المصري. الحد الأدنى للمبلغ بيختلف من منتج للتاني.",
    term: "المدة", termHint: "المدة اللي هتحتفظ فيها بالفلوس. بتظهر الأوعية اللي مدهتا المعلنة بتشمل المدة دي.",
    months: "شهور", years: "سنوات",
    all: "الكل", certificates: "شهادات", deposits: "ودائع",
    curNote: "الحساب بالجنيه المصري — العائد قبل الضرائب والمصاريف",
    resTitle: "الترتيب بالعائد المتوقع", sort: "ترتيب حسابي بالعائد المتوقع — مش تقييم ولا ترشيح لبنك",
    varTitle: "عائد متغير", varSort: "سعر اليوم المنشور — بيتغير بقرار البنك",
    countFixed: "{n} وعاء بعائد ثابت", countFixedOne: "وعاء واحد بعائد ثابت", countVar: "{n} وعاء بعائد متغير", countVarOne: "وعاء واحد بعائد متغير",
    varEmpty: "مفيش وعاء بعائد متغير مطابق للمبلغ والمدة دول.",
    countOne: "وعاء واحد مناسب", countMany: "{n} وعاء مناسب", countNone: "مفيش وعاء مطابق",
    empty: "اكتب المبلغ والمدة عشان يظهر الترتيب.",
    noMatch: "مفيش وعاء مطابق للمبلغ والمدة دول. جرّب مدة تانية.",
    showAll: "اعرض كل النتائج ({n})", showLess: "اعرض أول 10",
    annual: "سنويًا", upfront: "يُدفع مقدمًا", variable: "متغير",
    totalSub: "العائد المتوقع",
    exclTitle: "أوعية مش داخلة الترتيب",
    rTerm: "المدة مش مطابقة لمدة المنتج المعلنة",
    rTermUnknown: "المصدر الرسمي مش بيحدد مدة واضحة",
    rSegment: "العائد بيختلف حسب شريحة العميل اللي البنك بيصنّفك فيها",
    rBelow: "المبلغ أقل من الحد الأدنى للمنتج",
    rNa: "النسبة مش منشورة في المصدر",
    rZero: "البنك بينشر عائد صفر",
    rOther: "بيانات ناقصة في المصدر",
    rPick: "العائد بيختلف حسب اختيار في صفحة المنتج (دورية الصرف أو الشريحة)",
    rNoMin: "الحد الأدنى للمبلغ غير منشور في المصدر، فالعائد مش محسوب",
    eq: "العائد المتوقع = المبلغ × النسبة السنوية × (المدة بالأشهر ÷ 12)",
    methodTitle: "المعادلة والافتراضات",
    method: [
      "<b>النسبة</b> هي اللي المنتج بينشرها لمبلغك ومدتك: شريحة المبلغ اللي مبلغك واقع فيها، وصف المدة، ودورية الصرف المكتوبة في الصف.",
      "<b>فائدة بسيطة، مش مركبة.</b> العائد اللي بيتصرف مش بيتعاد استثماره، فإجمالي المدة = النسبة السنوية × عدد السنوات.",
      "<b>المبلغ</b> هو اللي كتبته. لو المنتج بينشر مضاعفات للحد الأدنى أو حد أقصى للرصيد، الحساب بيتم على المضاعف أو الحد الأقصى المنشور.",
      "<b>المدة</b> هي اللي كتبتها. بس الأوعية اللي مدهتا المعلنة بتشملها هي اللي بتظهر؛ شهادة 3 سنوات مش بتظهر لمدة سنة.",
      "<b>دورية الصرف:</b> لو المنتج بينشر أكتر من دورية، الصف بيستخدم الدورية اللي بطاقته بتفتح عليها في الموقع، ومكتوب في الصف أي دورية.",
      "<b>الترتيب للعائد الثابت/المعلن بس.</b> المنتج بعائد متغير (مرتبط بالكوريدور، أو يومي متغير، أو مضاربة، أو ربح متوقع) بيتعرض في قسم منفصل تحت النتائج موسوم «عائد متغير»، ومش بيتصدّر الترتيب.",
      "<b>العائد المتغير</b> محسوب بسعر اليوم المنشور؛ البنك بيغيّره بقراراته.",
      "<b>قبل الضرائب والمصاريف.</b> لو المنتج بينص على ضريبة أو إعفاء، مكتوب في صفه.",
      "<b>المنتج اللي رقمه مش منشور مش بيتقدّر.</b> بيتشال من الترتيب وبيتعدّ تحته مع السبب.",
      "<b>الترتيب حسابي.</b> بيرتب العائد المتوقع بس: مفيش تقييم ولا تفضيل ولا ترشيح لأي بنك.",
      "<b>المصدر وتاريخ المراجعة</b> لكل رقم موجودين على صفحة المنتج نفسها، ولينكها في صفه."
    ],
    footer: "مبادرة شخصية غير تابعة لأي بنك. الأرقام استرشادية ومنقولة من المصادر الرسمية لكل بنك، والمصدر الرسمي هو المرجع. كل رقم مراجَع وبتاريخ."
  };

  document.title = T.docTitle;

  /* ---------- helpers ---------- */
  function $(id) { return document.getElementById(id); }
  function fmt(n) { return Number(n).toLocaleString("en-US"); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]; }); }

  function termLabel(m) {
    m = Number(m);
    if (!EN) return CALC.termLabel(m);
    if (m === 1) return "1 month";
    if (m === 2) return "2 months";
    if (m < 12) return m + " months";
    if (m % 12 === 0) { var y = m / 12; return y === 1 ? "1 year" : y + " years"; }
    return m + " months";
  }
  function freqLabel(code) {
    if (!code) return "";
    return (EN ? CALC.PAY_ENW : CALC.PAY_AR)[code] || "";
  }
  function rateNum(t) { var m = String((t && t.rate) || "").match(/\d+(?:\.\d+)?/); return m ? parseFloat(m[0]) : null; }
  function num(raw) {
    var s = CALC.arDigits(String(raw == null ? "" : raw)).replace(/[^\d.]/g, "");
    if (!s) return 0;
    var v = parseFloat(s);
    return isFinite(v) ? v : 0;
  }

  /* ---------- state ---------- */
  var state = { amount: 0, months: 36, cat: "all", showAllFixed: false, showAllVar: false, meta: null, products: [] };
  var TOP = 10;

  /* ---------- render ---------- */
  function bankOf(p) { return (state.meta.banks || {})[p.bankId] || { nameAr: p.bankId, nameEn: p.bankId, logoUrl: "" }; }
  function prodName(p) {
    if (!EN) return p.name;
    var s = state.meta.en && state.meta.en[p.id];
    return (s && s.name) || "";
  }
  function prodLabel(p, field) {
    var s = state.meta.en && state.meta.en[p.id];
    if (!EN) return p[field] || "";
    return (s && s[field]) || "";
  }
  function isPublished(p) { return (state.meta.published || []).indexOf(p.id) >= 0; }
  function productHref(p) {
    if (!isPublished(p)) return p.sourceUrl || "";
    return (EN ? "../../en/banks/" : "../../banks/") + String(p.bankId).toLowerCase() + "/" + p.id + "/";
  }

  function rowHtml(row, i, top) {
    var p = row.p, bank = bankOf(p), M0 = state.months;
    var name = prodName(p) || (EN ? "" : p.name);
    if (EN && !name) return "";
    var href = productHref(p);
    var logo = bank.logoUrl
      ? '<img src="' + esc(bank.logoUrl) + '" alt="" loading="lazy" decoding="async" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\'">'
        + '<span class="ini" style="display:none;background:' + esc(bank.color || "#262A30") + '">' + esc(bank.initials || p.bankId) + "</span>"
      : '<span class="ini" style="background:' + esc(bank.color || "#262A30") + '">' + esc(bank.initials || p.bankId) + "</span>";

    var typeLabel = EN ? (prodLabel(p, "rateTypeLabel") || "") : (p.rateTypeLabel || "");
    var catLabel = p.category === "deposits" ? T.deposits : T.certificates;
    var meta = [catLabel, typeLabel, termLabel(M0), row.freqOptions > 1 ? freqLabel(row.freq) : ""].filter(Boolean).join(" · ");

    var rateCell;
    if (row.basis === "upfront") {
      rateCell = "<b>" + Number(row.pct).toFixed(2) + "%</b><span>" + T.upfront + "</span>";
    } else {
      rateCell = "<b>" + Number(row.rate).toFixed(2) + "%</b><span class=\"" + (p.rateType === "variable" ? "var" : "") + "\">"
        + (p.rateType === "variable" ? T.variable : T.annual) + "</span>";
    }

    var tax = EN ? prodLabel(p, "tax") : (p.tax || "");

    return '<article class="row' + (top && i === 0 ? " first" : "") + '">'
      + '<div class="rk">' + (i + 1) + "</div>"
      + '<div class="bk">' + logo + "<span>" + esc(EN ? (bank.nameEn || bank.nameAr) : bank.nameAr) + "</span></div>"
      + '<div class="pd"><a href="' + esc(href) + '">' + esc(name) + "</a>"
      + '<span class="meta">' + esc(meta) + "</span>"
      + '<span class="rt-inline' + (p.rateType === "variable" ? " var" : "") + '">'
      + (row.basis === "upfront" ? Number(row.pct).toFixed(2) + "% " + T.upfront : Number(row.rate).toFixed(2) + "% " + (p.rateType === "variable" ? T.variable : T.annual))
      + "</span>"
      + (tax ? '<span class="tax">' + esc(tax) + "</span>" : "")
      + "</div>"
      + '<div class="rt">' + rateCell + "</div>"
      + '<div class="tt"><b>' + fmt(row.total) + " " + T.amountUnit + "</b><span>" + T.totalSub + "</span></div>"
      + "</article>";
  }

  function paintList(rows, els, showAll, emptyText, top) {
    var shown = showAll ? rows : rows.slice(0, TOP);
    els.rows.innerHTML = shown.length ? shown.map(function (r, i) { return rowHtml(r, i, top); }).join("") : (emptyText ? '<div class="empty">' + emptyText + "</div>" : "");
    els.moreRow.hidden = rows.length <= TOP;
    if (!els.moreRow.hidden) els.moreBtn.textContent = showAll ? T.showLess : T.showAll.replace("{n}", fmt(rows.length));
  }

  function render() {
    var A = state.amount, M = state.months;
    var rowsEl = $("rows"), varEl = $("var-rows"), varHead = $("var-head");

    if (!state.products.length) { rowsEl.innerHTML = '<div class="empty">' + T.empty + "</div>"; return; }
    if (!A || !M) {
      rowsEl.innerHTML = '<div class="empty">' + T.empty + "</div>";
      $("res-count").textContent = "";
      $("more-row").hidden = true; $("excl").hidden = true;
      varHead.hidden = true; varEl.innerHTML = ""; $("var-more-row").hidden = true;
      return;
    }

    var res = RANK.rank(state.products, A, M, state.cat);

    paintList(res.fixed, { rows: rowsEl, moreRow: $("more-row"), moreBtn: $("more-btn") }, state.showAllFixed, T.noMatch, true);
    $("res-count").textContent = res.fixed.length
      ? (res.fixed.length === 1 ? T.countFixedOne : T.countFixed.replace("{n}", fmt(res.fixed.length)))
      : T.countNone;

    varHead.hidden = !res.variable.length;
    paintList(res.variable, { rows: varEl, moreRow: $("var-more-row"), moreBtn: $("var-more-btn") }, state.showAllVar, T.varEmpty, false);
    $("var-count").textContent = res.variable.length
      ? (res.variable.length === 1 ? T.countVarOne : T.countVar.replace("{n}", fmt(res.variable.length)))
      : "";

    $("res-ctx").textContent = EN
      ? "Amount " + fmt(A) + " EGP · term " + termLabel(M)
      : "المبلغ " + fmt(A) + " جم · المدة " + termLabel(M);

    var reasons = res.reasons;
    var order = ["term", "term_unknown", "nomin", "segment", "below", "na", "pick", "zero", "other"];
    var labels = { term: T.rTerm, term_unknown: T.rTermUnknown, nomin: T.rNoMin, segment: T.rSegment, below: T.rBelow, na: T.rNa, pick: T.rPick, zero: T.rZero, other: T.rOther };
    var items = order.filter(function (r) { return reasons[r]; })
      .map(function (r) { return "<li><b>" + fmt(reasons[r]) + "</b> — " + labels[r] + "</li>"; });
    var excl = $("excl");
    if (items.length) { $("excl-list").innerHTML = items.join(""); excl.hidden = false; }
    else { excl.hidden = true; }
  }

  /* ---------- wiring ---------- */
  function syncTermUnitLabel() {
    var sel = $("term-unit");
    sel.options[0].text = T.months;
    sel.options[1].text = T.years;
  }

  function setTermFromInput() {
    var n = num($("term").value);
    var unit = $("term-unit").value;
    state.months = Math.round(unit === "y" ? n * 12 : n);
    state.showAllFixed = false; state.showAllVar = false;
    render();
  }

  function paintStatic() {
    document.querySelector("header .brand h1").textContent = EN ? "Banks in Egypt" : "البنوك في مصر";
    $("page-title").textContent = T.title;
    $("page-sub").textContent = T.sub;
    $("back-link").textContent = T.back;
    $("back-link").href = EN ? "../?lang=en" : "../";
    document.querySelector('label[for="amount"]').textContent = T.amount;
    $("amount").placeholder = T.amountPh;
    $("amount-unit").textContent = T.amountUnit;
    $("amount-hint").textContent = T.amountHint;
    document.querySelector('label[for="term"]').textContent = T.term;
    $("term-hint").textContent = T.termHint;
    $("cur-note").textContent = T.curNote;
    $("res-title").textContent = T.resTitle;
    $("var-title").textContent = T.varTitle;
    $("var-sort").textContent = T.varSort;
    $("res-sort").textContent = T.sort;
    $("excl-title").textContent = T.exclTitle;
    $("method-title").textContent = T.methodTitle;
    $("method-eq").textContent = T.eq;
    $("method-list").innerHTML = T.method.map(function (x) { return "<li>" + x + "</li>"; }).join("");
    $("footer-note").textContent = T.footer;
    syncTermUnitLabel();

    var seg = $("cat-seg");
    seg.querySelectorAll("button").forEach(function (b) {
      b.textContent = b.dataset.cat === "all" ? T.all : b.dataset.cat === "certificates" ? T.certificates : T.deposits;
      b.classList.toggle("on", b.dataset.cat === state.cat);
    });

    var aChips = EN ? [50000, 100000, 250000, 500000, 1000000] : [50000, 100000, 250000, 500000, 1000000];
    $("amount-chips").innerHTML = aChips.map(function (v) {
      return '<button type="button" class="chip" data-amt="' + v + '">' + fmt(v) + "</button>";
    }).join("");

    var tChips = EN ? [[6, "m"], [12, "m"], [24, "m"], [36, "m"], [60, "m"]]
                    : [[6, "m"], [12, "m"], [24, "m"], [36, "m"], [60, "m"]];
    $("term-chips").innerHTML = tChips.map(function (x) {
      return '<button type="button" class="chip" data-months="' + x[0] + '">' + termLabel(x[0]) + "</button>";
    }).join("");

    var lt = $("lang-toggle");
    lt.textContent = EN ? "AR" : "EN";
    lt.href = EN ? "?lang=ar" : "?lang=en";
    lt.addEventListener("click", function () {
      try { localStorage.setItem("eb_lang", EN ? "ar" : "en"); } catch (e) {}
    });
  }

  function wire() {
    var amountEl = $("amount"), termEl = $("term"), unitEl = $("term-unit");
    var tmr = null;
    function amountChanged() {
      state.amount = num(amountEl.value);
      state.showAllFixed = false; state.showAllVar = false;
      clearTimeout(tmr);
      tmr = setTimeout(render, 120);
    }
    amountEl.addEventListener("input", amountChanged);
    termEl.addEventListener("input", function () { clearTimeout(tmr); tmr = setTimeout(setTermFromInput, 120); });
    unitEl.addEventListener("change", setTermFromInput);

    $("amount-chips").addEventListener("click", function (e) {
      var b = e.target.closest("[data-amt]"); if (!b) return;
      amountEl.value = fmt(Number(b.dataset.amt));
      state.amount = Number(b.dataset.amt);
      state.showAllFixed = false; state.showAllVar = false;
      render();
    });
    $("term-chips").addEventListener("click", function (e) {
      var b = e.target.closest("[data-months]"); if (!b) return;
      var m = Number(b.dataset.months);
      if (m % 12 === 0) { unitEl.value = "y"; termEl.value = m / 12; }
      else { unitEl.value = "m"; termEl.value = m; }
      setTermFromInput();
    });
    $("cat-seg").addEventListener("click", function (e) {
      var b = e.target.closest("[data-cat]"); if (!b) return;
      state.cat = b.dataset.cat;
      state.showAllFixed = false; state.showAllVar = false;
      $("cat-seg").querySelectorAll("button").forEach(function (x) { x.classList.toggle("on", x === b); });
      render();
    });
    $("more-btn").addEventListener("click", function () { state.showAllFixed = !state.showAllFixed; render(); });
    $("var-more-btn").addEventListener("click", function () { state.showAllVar = !state.showAllVar; render(); });
  }

  /* ---------- boot ---------- */
  function boot() {
    paintStatic();
    wire();
    // a shared link can carry the amount and the term: ?a=100000&t=36 (t is in months)
    try {
      var qs = new URLSearchParams(location.search);
      var qa = num(qs.get("a") || ""), qt = num(qs.get("t") || "");
      if (qa > 0) { state.amount = qa; $("amount").value = fmt(qa); }
      if (qt > 0) {
        state.months = Math.round(qt);
        if (state.months % 12 === 0) { $("term-unit").value = "y"; $("term").value = state.months / 12; }
        else { $("term-unit").value = "m"; $("term").value = state.months; }
      }
    } catch (e) {}
    var files = ["../egp_extra.json", "calc-meta.json"];
    Promise.all(files.map(function (u) {
      return fetch(u, { cache: "no-cache" }).then(function (r) {
        if (!r.ok) throw new Error(u + " " + r.status);
        return r.json();
      });
    })).then(function (res) {
      var data = res[0], meta = res[1];
      state.meta = meta;
      state.products = (data.products || []).filter(function (p) { return p.category !== "accounts"; });
      CALC.setProducts(data.products || []);
      render();
    }).catch(function (err) {
      console.error("[calc] data failed:", err);
      $("rows").innerHTML = '<div class="empty">' + (EN ? "Could not load the data. Please try again." : "تعذر تحميل البيانات — جرّب تاني.") + "</div>";
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
