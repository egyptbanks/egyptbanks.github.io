/* ============================================================================
   pe-explain.js — «جولة الكاميرا» على حاسبة الأوعية الادخارية  ·  v2.0
   ----------------------------------------------------------------------------
   إخراج ومونتاج: قطعة حركة وحيدة تشرح إزاي تستخدم حاسبة المقارنة، بتتنفّذ
   بـ CSS + DOM + JS بس. مفيش مكتبات، مفيش فيديو، مفيش خطوط جديدة، مفيش صوت.

   • سطر افتتاحي بالأرقام (بيتحرك زي عدّاد ميكانيكي).
   • استيدج: كلون من كارت الحاسبة الحقيقي بنفس المقاسات والألوان والخط.
   • كاميرا: زوم إن على العنصر ← وقفة ← سطر شرح في شريط سفلي محجوز ← انتقال.
   • تسلسل زمني واحد (timeline) بيحسب كل حاجة من الزمن t، فالناتج على الشاشة
     هو نفسه اللي بيتصوّر في الفيديو بالظبط. (PEExplain.seek(ms) للمونتاج)
   • عربي/إنجليزي من نفس الكومبوننت حسب لغة الصفحة.
   • بيبدأ لما يدخل الشاشة، بيقف لما يخرج، بيختفي أول ما المستخدم يلمس أي فلتر.
   • prefers-reduced-motion: الخطوات الأربعة الثابتة بدل الحركة.

   التركيب: <div data-pe-explain data-products="550" data-banks="36"></div>
            <script src="pe-explain.js" defer></script>
   ========================================================================== */
(function () {
  'use strict';
  if (window.PEExplain) return;

  var VERSION = '2.0';
  var SS_KEY = 'eb_pe_explain_seen_v2';

  /* ------------------------------------------------------------- نصوص -- */
  var TXT = {
    ar: {
      dir: 'rtl',
      leadA: 'بلمسات بسيطة يمكنك الآن المقارنة بين أكثر من',
      leadB: 'منتج في',
      leadC: 'بنك',
      caps: [
        'حدد العملة من هنا',
        'اكتب مبلغ الاستثمار أو الادخار المتوقع هنا',
        'حدد مدة الاستثمار',
        'اختار نوع الوعاء',
        'ثابت ولا متغير؟',
        'اختار البنك أو كل البنوك',
        'علّم على الإسلامية فقط لو عايز',
        'قارن لحد 3 بنوك في نفس الوقت',
        'دلوقتي شوف اللي ظهر تحت'
      ],
      fin1: 'أعلى وعاء ادخاري في المقارنة',
      fin2: 'أفضل 6 بنوك بالنسبة السنوية',
      fin3: 'والكروت اللي تطابق اختياراتك',
      resLabel: 'النتيجة',
      cta: 'جرّب الآن من فوق',
      step: 'خطوة',
      of: 'من',
      card1Title: 'حدد اختياراتك',
      card1Badge: 'تصفية فورية',
      card1Sub: 'اكتب المبلغ وحدد المدة واختر نوع الوعاء والبنك',
      compareLine: 'قارن بين',
      compareLine2: 'منتج في',
      compareLine3: 'بنك',
      curLbl: 'اختار العملة',
      curEgp: 'جنيه مصري',
      curUsd: 'دولار أمريكي',
      amtLbl: 'المبلغ',
      amtPh: 'ادخل المبلغ هنا',
      clear: 'مسح',
      termLbl: 'المدة',
      d: 'أيام', mo: 'شهور', y: 'سنوات',
      typeLbl: 'نوع الوعاء',
      all: 'الكل', accounts: 'حسابات', deposits: 'ودائع', certs: 'شهادات', funds: 'صناديق الاستثمار',
      rateLbl: 'طبيعة العائد',
      fixed: 'ثابت', variable: 'متغير',
      bankLbl: 'البنك',
      bankPh: 'اختار البنك من هنا',
      bankName: 'البنك الأهلي المصري',
      allBanks: 'جميع البنوك',
      isl: 'المنتجات الإسلامية فقط',
      eyebrow: 'أعلى وعاء ادخاري',
      prod: 'شهادة EXCELLENCE ذات العائد المتغير',
      prodBank: 'بنك saib',
      figPrompt: 'اكتب المبلغ عشان يظهر العائد المتوقع',
      figUnit: 'ج.م في السنة',
      st1: '3 سنوات', st1i: 'المدة',
      st2: 'شهري أو يومي', st2i: 'دورة الصرف',
      st3: '2,000,000 ج.م', st3i: 'الحد الأدنى',
      barsH: 'أفضل 6 بنوك بالنسبة السنوية',
      banks: ['بنك saib', 'بنك قطر الوطني', 'بنك الكويت الوطني - مصر', 'ميد بنك', 'بنك قناة السويس', 'التجاري وفا بنك'],
      back: 'الرجوع للأعلى'
    },
    en: {
      dir: 'ltr',
      leadA: 'With a few taps you can now compare more than',
      leadB: 'products at',
      leadC: 'banks',
      caps: [
        'Pick the currency',
        'Enter the amount you plan to invest or save',
        'Set the term',
        'Pick the product type',
        'Fixed or variable?',
        'Choose a bank, or all banks',
        'Islamic products only, if you want',
        'Compare up to 3 banks at once',
        'Now look at what appeared below'
      ],
      fin1: 'The top savings product in the comparison',
      fin2: 'The top 6 banks by annual rate',
      fin3: 'And the cards that match your choices',
      resLabel: 'Result',
      cta: 'Try it now, up above',
      step: 'Step',
      of: 'of',
      card1Title: 'Your choices',
      card1Badge: 'Live filter',
      card1Sub: 'Enter the amount, set the term, pick the type and the bank',
      compareLine: 'Compare',
      compareLine2: 'products at',
      compareLine3: 'banks',
      curLbl: 'Choose the currency',
      curEgp: 'Egyptian pound',
      curUsd: 'US dollar',
      amtLbl: 'Amount',
      amtPh: 'Enter the amount',
      clear: 'Clear',
      termLbl: 'Term',
      d: 'Days', mo: 'Months', y: 'Years',
      typeLbl: 'Product type',
      all: 'All', accounts: 'Accounts', deposits: 'Deposits', certs: 'Certificates', funds: 'Funds',
      rateLbl: 'Rate type',
      fixed: 'Fixed', variable: 'Variable',
      bankLbl: 'Bank',
      bankPh: 'Choose the bank',
      bankName: 'National Bank of Egypt',
      allBanks: 'All banks',
      isl: 'Islamic products only',
      eyebrow: 'Top savings product',
      prod: 'EXCELLENCE variable-rate certificate',
      prodBank: 'saib Bank',
      figPrompt: 'Enter an amount to see the expected return',
      figUnit: 'EGP a year',
      st1: '3 years', st1i: 'Term',
      st2: 'Monthly or daily', st2i: 'Payout cycle',
      st3: 'EGP 2,000,000', st3i: 'Minimum',
      barsH: 'Top 6 banks by annual rate',
      banks: ['saib Bank', 'QNB', 'NBK Egypt', 'MIDBANK', 'Suez Canal Bank', 'Attijariwafa Bank'],
      back: 'Back to top'
    }
  };
  function isEN() {
    var h = document.documentElement;
    return h.classList.contains('lang-en') || (h.getAttribute('lang') || '').toLowerCase().indexOf('en') === 0;
  }
  function T() { return TXT[isEN() ? 'en' : 'ar']; }

  /* ------------------------------------------------ أرقام الموقع وقت التشغيل --
     الكومبوننت مش بيعرض أرقام مكتوبة بالإيد: بيقرا KNOWLEDGE_BASE بتاع الصفحة
     ويحسب بنفس دوال الموقع (expectedReturn / termOk). لو البيانات لسه مجتش
     بيرجع للقيم الثابتة القديمة، فمفيش أي رقم غلط لو الصفحة اتغيرت. */
  function grab(fn) { try { return fn(); } catch (e) { return null; } }
  var AMT = 250000;
  var FALLBACK = {
    hero: { rate: '21.00', fig: 55000,
      name: 'شهادة EXCELLENCE ذات العائد المتغير', nameEn: 'EXCELLENCE variable-rate certificate',
      bank: 'بنك saib', bankEn: 'saib Bank',
      term: '3 سنوات', termEn: '3 years', payout: 'شهري أو يومي', payoutEn: 'Monthly or daily',
      min: '2,000,000 ج.م', minEn: 'EGP 2,000,000' },
    bars: [
      { ar: 'بنك saib', en: 'saib Bank', v: 21.00 },
      { ar: 'بنك قطر الوطني', en: 'QNB', v: 21.00 },
      { ar: 'بنك الكويت الوطني - مصر', en: 'NBK Egypt', v: 21.00 },
      { ar: 'ميد بنك', en: 'MIDBANK', v: 21.00 },
      { ar: 'بنك قناة السويس', en: 'Suez Canal Bank', v: 20.75 },
      { ar: 'التجاري وفا بنك', en: 'Attijariwafa Bank', v: 20.75 }
    ],
    cards: null,
    count: 6
  };

  var CAT = { certificates: ['شهادة ادخار', 'Certificate'], deposits: ['وديعة', 'Deposit'],
              accounts: ['حساب', 'Account'], funds: ['صندوق', 'Fund'] };
  var RTYPE = { fixed: ['ثابت', 'fixed'], variable: ['متغير', 'variable'] };

  function firstNum(s) { var m = String(s == null ? '' : s).match(/(\d[\d,\.]*)/); return m ? m[1] : ''; }
  function termInfo(dur) {
    var s = String(dur || ''), n = firstNum(s), en = s;
    if (/سن/.test(s)) en = n ? n + (n === '1' ? ' year' : ' years') : 'Years';
    else if (/شهر|شهور/.test(s)) en = n ? n + (n === '1' ? ' month' : ' months') : 'Months';
    else if (/يوم|أيام/.test(s)) en = n ? n + (n === '1' ? ' day' : ' days') : 'Days';
    return { ar: s, en: en };
  }
  function payoutEn(s) {
    var k = String(s || '').trim();
    var map = { 'سنوي': 'Yearly', 'سنوياً': 'Yearly', 'سنويا': 'Yearly', 'شهري': 'Monthly', 'شهرياً': 'Monthly',
      'شهريا': 'Monthly', 'ربع سنوي': 'Quarterly', 'ربع سنوياً': 'Quarterly', 'يومي': 'Daily', 'يومياً': 'Daily',
      'نهاية المدة': 'At maturity' };
    if (map[k]) return map[k];
    if (/شهر/.test(k) && /يوم/.test(k)) return 'Monthly or daily';
    if (/شهر/.test(k)) return 'Monthly';
    if (/يوم/.test(k)) return 'Daily';
    if (/ربع/.test(k)) return 'Quarterly';
    if (/سنو/.test(k)) return 'Yearly';
    return 'Periodic';
  }
  function minLabel(s) {
    var n = firstNum(s);
    if (!n) return { ar: String(s || ''), en: String(s || '') };
    return { ar: n + ' جم', en: 'EGP ' + n };
  }
  function termYears(dur) {
    var m = String(dur || '').match(/(\d+(?:\.\d+)?)/);
    var n = m ? parseFloat(m[1]) : 0;
    if (!n) { if (/واحدة/.test(dur)) n = 1; else return -1; }
    if (/شهر/.test(dur)) return n / 12;
    if (/يوم/.test(dur)) return n / 365;
    return n;
  }
  function enTerm(years, dur) {
    if (!(years > 0)) return '';
    if (/شهر/.test(dur)) return Math.round(years * 12) + '-month';
    if (/يوم/.test(dur)) return Math.round(years * 365) + '-day';
    return (Math.round(years * 10) / 10) + '-year';
  }
  function fmtNum(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  /* بيرجع {hero, bars, cards, count} من بيانات الصفحة، أو null لو مش موجودة */
  function readData() {
    /* الموقع بيعرّف KNOWLEDGE_BASE / expectedReturn كـ const في سكوب السكريبت،
       فمش بيبقوا على window. بنقراهم بالاسم وبنحمي القراءة بـ try. */
    var KB = grab(function () { return KNOWLEDGE_BASE; });
    var EST = grab(function () { return expectedReturn; });
    var STT = grab(function () { return state; });
    if (!KB || !KB.products || !KB.products.length) return null;
    if (typeof EST !== 'function') return null;
    var banks = KB.banks || {};
    function bankAr(id) { var b = banks[id]; return (b && (b.nameAr || b.name)) || id; }
    function bankEn(id) { var b = banks[id]; return (b && (b.nameEn || b.name)) || id; }
    function est(x) { try { return EST(x, AMT); } catch (e) { return null; } }
    function okRate(e) {
      if (!e) return 0;
      var r = +e.rate;
      var usable = (e.state === 'ok' || (e.state === 'pctvalue' && e.annualized)) && isFinite(r) && r > 0;
      return usable ? r : 0;
    }

    var scored = [];
    for (var i = 0; i < KB.products.length; i++) {
      var x = KB.products[i];
      if (!x || x.unverified || x.discontinued) continue;
      var e = est(x), r = okRate(e);
      if (r > 0) scored.push({ x: x, r: r, e: e });
    }
    if (!scored.length) return null;
    scored.sort(function (a, b) { return b.r - a.r; });

    /* 1) أعلى وعاء: نفس ترتيب كارت النتيجة في الموقع */
    var top = scored[0], tx = termInfo(top.x.duration), pm = minLabel(top.x.minAmount);
    var hero = {
      rate: top.r.toFixed(2),
      fig: Math.round(top.e.firstAnnual || top.e.annual || 0),
      name: top.x.name || '',
      nameEn: (function () {
        var y = enTerm(termYears(top.x.duration), top.x.duration);
        if (!y) return '';
        var kind = (top.x.tiers && top.x.tiers.length > 1) ? 'step-down'
          : (top.x.rateType === 'variable' ? 'variable-rate' : 'fixed');
        return y + ' ' + kind + ' certificate';
      })(),
      bank: bankAr(top.x.bankId), bankEn: bankEn(top.x.bankId),
      term: tx.ar, termEn: tx.en,
      payout: top.x.payout || '', payoutEn: payoutEn(top.x.payout),
      min: pm.ar, minEn: pm.en
    };

    /* 2) أفضل 6 بنوك بالنسبة السنوية (أعلى وعاء لكل بنك) */
    var best = {}, order = [];
    scored.forEach(function (s) {
      var k = s.x.bankId;
      if (!best[k]) { best[k] = s; order.push(k); }
    });
    var bars = order.map(function (k) {
      return { ar: bankAr(k), en: bankEn(k), v: best[k].r, id: k };
    }).sort(function (a, b) { return b.v - a.v; }).slice(0, 6);

    /* 3) كروت الشبكة: نفس فلتر الكلون (شهادات + ثابت + 3 سنوات + البنك المختار) */
    var pick = (STT && STT.selectedBank && STT.selectedBank !== 'ALL') ? STT.selectedBank : 'NBE';
    var pool = KB.products.filter(function (x) {
      if (!x || x.bankId !== pick || x.category !== 'certificates' || x.rateType !== 'fixed') return false;
      var y = termYears(x.duration);
      return y > 0 && Math.abs(y - 3) < 0.01;
    });
    pool.sort(function (a, b) {
      var ra = +a.termAvgRate || +a.headlineRate || 0, rb = +b.termAvgRate || +b.headlineRate || 0;
      return rb - ra;
    });
    var cards = pool.slice(0, 6).map(function (x, idx) {
      var e2 = est(x), r2 = +x.headlineRate || (e2 ? +e2.rate : 0) || 0;
      var step = !!(x.tiers && x.tiers.length > 1);
      var cat = CAT[x.category] || ['منتج', 'Product'];
      var rt = RTYPE[x.rateType] || ['', ''];
      var ty = termInfo(x.duration), fig = e2 ? Math.round(e2.firstAnnual || e2.annual || 0) : 0;
      var tyEn = enTerm(termYears(x.duration), x.duration);
      return {
        logo: x.bankId, bank: bankAr(x.bankId), bankEn: bankEn(x.bankId),
        tag: cat[0] + ' • ' + rt[0], tagEn: cat[1] + ' • ' + rt[1],
        title: x.name || '',
        titleEn: (tyEn ? tyEn + ' ' : '') + (step ? 'step-up' : rt[1]) + ' ' + cat[1].toLowerCase(),
        sub: x.payout || '', subEn: payoutEn(x.payout),
        rate: r2.toFixed(2) + '%', unit: step ? 'السنة الأولى' : 'سنوياً', unitEn: step ? 'year one' : 'a year',
        exp: fig ? '≈ ' + fmtNum(fig) + ' ج.م سنوياً' : '', expEn: fig ? '≈ EGP ' + fmtNum(fig) + ' a year' : '',
        gold: idx === 0
      };
    });
    function logoOf(k) {
      var b = banks[k] || {};
      var u = b.logoUrl || '';
      try { if (u) u = new URL(u, location.href).href; } catch (e) {}
      return { url: u, init: b.fallbackInitials || k, color: b.color || '#6B132B' };
    }
    var mq = bars.concat(order.map(function (k) {
      return { ar: bankAr(k), en: bankEn(k), v: best[k].r, id: k };
    }).sort(function (a, b) { return b.v - a.v; }).slice(6, 14));
    mq = mq.map(function (b) {
      var m = { ar: b.ar, en: b.en, v: b.v, id: b.id };
      m.logo = logoOf(b.id);
      return m;
    });
    return { hero: hero, bars: bars, cards: cards.length ? cards : null, count: pool.length, mq: mq };
  }

  /* نسخة النصوص + الأرقام الجاهزة للرسم */
  function tv() {
    if (ST.T) return ST.T;
    var t = {}, k;
    for (k in T()) t[k] = T()[k];
    var D = ST.D;
    if (D) {
      if (D.hero) {
        var h = D.hero, en = isEN();
        t.prod = en ? (h.nameEn || (h.termEn + ' certificate')) : h.name;
        t.prodBank = en ? h.bankEn : h.bank;
        t.heroRate = h.rate;
        t.heroFig = h.fig;
        t.st1 = en ? h.termEn : h.term; t.st2 = en ? h.payoutEn : h.payout; t.st3 = en ? h.minEn : h.min;
      }
      if (D.bars && D.bars.length) {
        var en2 = isEN(), mx = 0;
        D.bars.forEach(function (b) { if (b.v > mx) mx = b.v; });
        mx = mx * 1.02 || 1;
        t.banks = D.bars.map(function (b) { return en2 ? b.en : b.ar; });
        t.barRows = D.bars.map(function (b) { return { name: en2 ? b.en : b.ar, v: b.v, pct: b.v / mx * 100 }; });
      }
      if (D.cards) { t.gridCards = D.cards; t.gridCount = D.count; }
      if (D.mq) t.mqList = D.mq.map(function (b) {
        return { code: b.id, name: isEN() ? b.en : b.ar, logo: b.logo || null };
      });
    }
    if (!t.gridCards) { t.gridCards = CARDS; t.gridCount = CARDS.length ? 6 : 0; }
    if (!t.barRows) {
      t.barRows = FALLBACK.bars.map(function (b, i) {
        return { name: t.banks[i] || b.ar, v: b.v, pct: b.v / 21.5 * 100 };
      });
    }
    ST.T = t;
    return t;
  }

  /* ---------------------------------------------------------------- CSS -- */
  var CSS = `
.pe-ex{padding:0 0 10px;--bo:#6B132B;--bo2:#57101F;--gold:#C59B27;--gold2:#D4A73A;--line:#E7DCC9;--line2:#EFE3CF;
  --ink:#22181a;--mut:#7a6f66;--soft:#9a8f84;--goldbg:#FBF2DC;--goldline:#E7D2A0;--card:#FCFAF6;
  font-family:inherit;color:var(--ink);position:relative;margin:4px 0 0;
  transition:opacity .32s ease,max-height .42s ease}
.pe-ex.pe-out{opacity:0;max-height:0!important;overflow:hidden;margin:0!important;pointer-events:none}
.pe-ex *,.pe-ex *::before,.pe-ex *::after{box-sizing:border-box}

/* ---- السطر الافتتاحي ---- */
.pe-mq{position:relative;height:34px;margin:2px 0 10px;border-radius:8px;background-repeat:repeat-x;
  background-position:0 0;background-size:2835px 34px}
.pe-mq-track{display:flex;align-items:center;gap:8px;width:max-content;will-change:transform}
.pe-mq-i{display:inline-flex;align-items:center;gap:7px;height:34px;padding:0 11px;border-radius:999px;background:#fff;
  border:1px solid var(--line);white-space:nowrap;font-size:11.5px;font-weight:800;color:#4a3a30}
.pe-mq-i b{display:inline-flex;align-items:center;justify-content:center;min-width:36px;height:22px;padding:0 4px;
  border-radius:6px;background:var(--goldbg);border:1px solid var(--goldline);color:var(--bo);font-size:9.5px;font-weight:900;letter-spacing:.3px}
.pe-mq-img{display:block;height:26px;width:auto;max-width:104px;object-fit:contain}
.pe-mq-i{padding:0 12px;height:40px}
.pe-l{display:inline-block;will-change:transform,opacity;opacity:0}
.pe-ln{display:inline-flex;align-items:center;height:1.45em;padding:0 8px;margin:0 3px;border-radius:10px;
  background:var(--goldbg);border:1px solid var(--goldline);color:var(--bo);vertical-align:-.22em;
  will-change:transform,opacity;opacity:0}
.pe-hot{position:relative;z-index:2;transform:translateY(-2px);
  box-shadow:0 14px 26px -18px rgba(107,19,43,.55),0 0 0 3px rgba(197,155,39,.18);border-radius:12px}
.pe-lead{margin:2px 0 12px;text-align:center;font-size:16px;font-weight:900;line-height:1.9;color:var(--ink)}
@media(min-width:900px){.pe-lead{font-size:18px}}
.pe-lead .k-num{display:inline-flex;align-items:center;height:1.4em;padding:0 6px;margin:0 4px;border-radius:8px;
  background:var(--goldbg);border:1px solid var(--goldline);color:var(--bo);vertical-align:-.22em;direction:ltr}

/* ---- عدّاد ميكانيكي (أرقام بتلف) ---- */
.k-od{display:inline-flex;direction:ltr;vertical-align:baseline;line-height:1}
.k-odc{display:inline-block;height:1em;overflow:hidden;width:.62em;text-align:center;line-height:1}
.k-ods{display:flex;flex-direction:column;will-change:transform}
.k-ods b{display:block;height:1em;line-height:1;font-weight:inherit}
.k-sep{display:inline-block;line-height:1}

/* ---- الاستيدج ---- */
.pe-stage{position:relative;height:430px;border-radius:16px;border:1px solid var(--line);background:var(--card);
  overflow:hidden;box-shadow:inset 0 0 64px rgba(107,19,43,.05)}
@media(min-width:900px){.pe-stage{height:620px}}
.pe-cam{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.pe-clone{position:relative;display:grid;grid-template-columns:1fr;gap:12px;padding:12px 12px 240px;width:366px}
@media(min-width:900px){.pe-clone{grid-template-columns:536px 536px;column-gap:180px;row-gap:16px;padding:20px 170px 300px;width:1592px}}

/* ---- فينيت + تركيز ---- */
.pe-veil{position:absolute;inset:0;background:var(--card);z-index:9;pointer-events:none;opacity:1}
.pe-vig{position:absolute;inset:0;pointer-events:none;z-index:4;
  box-shadow:inset 0 0 44px 14px rgba(250,247,242,.85),inset 0 0 0 1px rgba(107,19,43,.04)}
.pe-ring{position:absolute;left:0;top:0;border-radius:14px;pointer-events:none;z-index:3;opacity:0;
  border:2px solid rgba(107,19,43,.34);box-shadow:0 0 0 7px rgba(107,19,43,.07),0 0 26px 6px rgba(197,155,39,.18)}

/* ---- كارت الكلون (نفس مقاسات الحاسبة الحقيقية) ---- */
.k-card{background:#fff;border:1px solid #d8d8d8;border-radius:18px;box-shadow:0 1px 2px rgba(0,0,0,.05);
  padding:18px;display:flex;flex-direction:column;gap:0;will-change:opacity}
.k-h{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:0 0 6px;font-size:20px;font-weight:900;color:var(--bo)}
.k-badge{font-size:12px;font-weight:800;color:#8a6a1f;background:var(--goldbg);border:1px solid var(--goldline);
  border-radius:999px;padding:3px 10px}
.k-sub{margin:0 0 12px;font-size:13px;font-weight:700;color:var(--mut);line-height:1.6}
.k-cmp{margin:0 0 14px;font-size:16px;font-weight:900;color:var(--bo);text-align:center;
  background:linear-gradient(90deg,#FAF7F2,#FBF2DC);border:1px solid var(--goldline);border-radius:14px;padding:12px;line-height:1.45}
.k-field{position:relative;margin:0 0 14px}
.k-field:last-child{margin-bottom:0;border-top:1px solid var(--line2);padding-top:14px}
.k-lbl{display:block;font-size:13px;font-weight:800;color:var(--ink);margin-bottom:6px;text-align:start}
.k-cur{display:flex;gap:8px;margin:0 0 14px;padding-bottom:12px;border-bottom:1px solid var(--line2)}
.k-curbtn{flex:1;display:flex;align-items:center;justify-content:center;gap:8px;height:44px;border-radius:12px;
  border:1px solid #d8cfc0;font:inherit;font-size:14px;font-weight:800;color:#4a3a30;background:#FAF7F2}
.k-fl{width:22px;height:15px;border-radius:3px;display:inline-block;position:relative;overflow:hidden;
  box-shadow:inset 0 0 0 1px rgba(0,0,0,.12)}
.k-fl-eg{background:linear-gradient(#CE1126 0 33.4%,#fff 33.4% 66.6%,#000 66.6%)}
.k-fl-eg::after{content:"";position:absolute;left:50%;top:50%;width:5px;height:6px;margin:-3px 0 0 -2.5px;background:#C59B27;border-radius:1px}
.k-fl-us{background:linear-gradient(90deg,#3C3B6E 0 44%,rgba(0,0,0,0) 44%),repeating-linear-gradient(#B22234 0 2.2px,#fff 2.2px 4.4px)}
.k-amt{display:flex;gap:8px;align-items:center}
.k-inp{flex:1;min-width:0;height:52px;border:1px solid #d8cfc0;border-radius:14px;background:#FAF7F2;
  display:flex;align-items:center;padding:0 14px;font-size:20px;font-weight:900;color:var(--bo);
  font-variant-numeric:tabular-nums;direction:ltr;justify-content:flex-start}
.k-inp .k-ph{font-size:15px;font-weight:700;color:#9a8f84;direction:rtl}
.k-clear{flex:0 0 46px;height:44px;border:1px solid var(--bo);border-radius:12px;background:var(--bo);
  color:#fff;font:inherit;font-weight:900;font-size:13px;line-height:1;display:flex;align-items:center;justify-content:center}
.k-term{display:flex;gap:8px}
.k-term label{flex:1;display:flex;flex-direction:column;gap:4px;align-items:center}
.k-ti{width:100%;height:44px;border:1px solid #d8cfc0;border-radius:12px;background:#FAF7F2;display:flex;
  align-items:center;justify-content:center;font-size:15px;font-weight:900;color:var(--bo);direction:ltr}
.k-ti.k-empty{font-size:14px;font-weight:800;color:#9a8f84;direction:rtl}
.k-row{display:flex;gap:8px;flex-wrap:wrap}
.k-chip{flex:1 1 28%;height:44px;border:1px solid #d8cfc0;border-radius:12px;background:#FAF7F2;color:#4a3a30;
  font:inherit;font-weight:800;font-size:13px;display:inline-flex;align-items:center;justify-content:center;padding:0 12px}
.k-sel{flex:1;min-width:0;height:44px;border:1px solid #d8cfc0;border-radius:12px;background:#FAF7F2;
  display:flex;align-items:center;justify-content:space-between;padding:0 12px;font-weight:800;font-size:13px;color:var(--ink)}
.k-sel .k-car{width:0;height:0;border:5px solid transparent;border-top-color:#7a6f66;margin-top:5px}
.k-isl{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:var(--ink)}
.k-check{width:18px;height:18px;border:1px solid #b9ab99;border-radius:4px;background:#fff;position:relative;flex:0 0 18px}
.k-check i{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:12px;
  font-weight:900;line-height:1;opacity:0}
.k-hero{background:linear-gradient(180deg,#FBF6EC 0%,#fff 100%);border:1px solid var(--line2);border-radius:14px;padding:14px}
.k-eyebrow{font-size:11px;font-weight:900;color:var(--mut);text-align:start}
.k-rate{font-size:44px;font-weight:900;color:var(--bo);line-height:1;text-align:start;margin:6px 0 2px;direction:ltr}
@media(min-width:900px){.k-rate{font-size:52px}}
.k-prod{font-size:14px;font-weight:900;color:var(--ink);text-align:start}
.k-prod span{display:block;font-size:12px;font-weight:700;color:var(--mut);margin-top:2px}
.k-fig{margin:8px 0 0;min-height:34px}
.k-fp{display:inline-block;font-size:12px;font-weight:800;color:#8a6a1f;background:var(--goldbg);
  border:1px solid var(--goldline);border-radius:10px;padding:7px 10px}
.k-fv{display:none;align-items:baseline;gap:6px;font-size:20px;font-weight:900;color:var(--ink);line-height:1.2}
.k-fv small{font-size:12px;font-weight:800;color:var(--mut)}
.k-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0 0}
.k-stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px}
.k-stat b{display:block;font-size:13px;font-weight:900;color:var(--bo);text-align:start;line-height:1.3}
.k-stat i{display:block;font-size:11px;font-weight:800;color:var(--mut);font-style:normal;text-align:start;margin-top:3px}
.k-bars-wrap{margin-top:14px;border-top:1px solid var(--line2);padding-top:12px}
.k-bars-h{font-size:12px;font-weight:900;color:var(--ink);text-align:start;margin:0 0 4px}
.k-bar-row{display:grid;grid-template-columns:112px minmax(0,1fr) 56px;align-items:center;gap:8px;margin-top:8px;
  border-radius:9px;padding:2px 4px}
.k-bar-name{font-size:11px;font-weight:800;color:#4a3a30;text-align:start;line-height:1.2}
.k-bar-track{background:#F1E7DA;border-radius:9px;height:24px;overflow:hidden}
.k-bar{display:block;height:24px;border-radius:9px;background:var(--bo)}
.k-bar-v{font-size:12px;font-weight:900;color:var(--bo);white-space:nowrap;direction:ltr;text-align:end}

/* ---- شريط الشرح (محجوز أسفل الاستيدج) ---- */
.pe-lb{position:absolute;left:0;right:0;bottom:0;z-index:6;padding:8px 12px 12px;pointer-events:none;
  background:var(--card)}
.pe-lb::before{content:'';position:absolute;left:0;right:0;bottom:100%;height:44px;pointer-events:none;
  background:linear-gradient(to top,rgba(252,250,246,1) 0%,rgba(252,250,246,.9) 34%,rgba(252,250,246,0) 100%)}
@media(min-width:900px){.pe-lb{padding:10px 18px 14px}.pe-lb::before{height:52px}}
.pe-lb-in{display:flex;align-items:center;gap:10px;min-height:56px;background:#FFFDF8;border:1px solid var(--goldline);
  border-radius:14px;padding:9px 14px;margin-bottom:12px;
  box-shadow:0 14px 30px -18px rgba(60,10,25,.55),0 1px 3px rgba(0,0,0,.05)}
.pe-num{flex:0 0 auto;font-size:11px;font-weight:900;color:#8a6a1f;background:var(--goldbg);border:1px solid var(--goldline);
  border-radius:999px;padding:3px 8px;direction:ltr;font-variant-numeric:tabular-nums}
.pe-cap{flex:1;font-size:16px;font-weight:900;color:var(--ink);line-height:1.5;text-align:start}
@media(min-width:900px){.pe-cap{font-size:17px}}
.pe-num-t{display:inline-block;direction:ltr;unicode-bidi:isolate;font-variant-numeric:tabular-nums}
@media(max-width:899px){
  .pe-lb-in{flex-direction:column;align-items:flex-start;gap:5px;min-height:0;padding:8px 12px}
  .pe-cap{font-size:15.5px;line-height:1.42}
}
.pe-cap .k-arrow{display:inline-block;color:var(--bo);font-weight:900}

/* ---- زرار الرجوع (شكل to-top-fab الحقيقي) ---- */
.pe-fab{position:absolute;left:14px;bottom:112px;z-index:8;width:40px;height:40px;border-radius:999px;
  background:var(--bo);color:#fff;border:2px solid var(--gold2);display:flex;align-items:center;justify-content:center;
  font-size:18px;font-weight:900;line-height:1;opacity:0;box-shadow:0 2px 10px rgba(0,0,0,.25),0 0 6px 1px rgba(212,167,58,.5)}
.pe-tap{position:absolute;z-index:9;pointer-events:none;border-radius:50%;border:2px solid rgba(107,19,43,.55);
  background:rgba(107,19,43,.10)}

/* ---- reduced motion: الخطوات الأربعة الثابتة ---- */
.pe-hide{display:none!important}
.pe-still{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;list-style:none;padding:0;margin:0}
.pe-still button{display:flex;align-items:center;gap:8px;width:100%;background:#FAF7F2;border:1px solid var(--line);
  border-radius:14px;padding:10px 12px;font:inherit;font-weight:800;font-size:12px;color:var(--ink);cursor:pointer;text-align:start}
.pe-still .pe-n{flex:0 0 22px;width:22px;height:22px;border-radius:50%;background:var(--bo);color:#fff;font-size:11px;
  font-weight:900;display:inline-flex;align-items:center;justify-content:center}
@media(prefers-reduced-motion:reduce){.pe-stage{display:none!important}}
`;

  /* --------------------------------------------------------- أدوات صغيرة -- */
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function hex(c) {
    c = c.replace('#', '');
    if (c.length === 3) c = c[0] + c[0] + c[1] + c[1] + c[2] + c[2];
    return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)];
  }
  function mix(a, b, p) {
    var A = hex(a), B = hex(b), o = '#';
    for (var i = 0; i < 3; i++) {
      var v = Math.round(A[i] + (B[i] - A[i]) * clamp(p, 0, 1));
      o += ('0' + v.toString(16)).slice(-2);
    }
    return o;
  }
  function easeInOut(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
  function easeOut(u) { return 1 - Math.pow(1 - u, 3); }
  function easeSettle(u) { return 1 - Math.pow(1 - u, 4); }
  function easeQuint(u) { return 1 - Math.pow(1 - u, 5); }

  /* عدّاد ميكانيكي: كل رقم عمود بيتحرك بالـ transform، مفيش تغيير نصي كل فريم */
  function odoHtml(n) {
    var s = String(Math.round(n)), out = '';
    for (var i = 0; i < s.length; i++) {
      if (i > 0 && (s.length - i) % 3 === 0) out += '<span class="k-sep">,</span>';
      out += '<span class="k-odc"><span class="k-ods"><b>0</b><b>1</b><b>2</b><b>3</b><b>4</b>' +
             '<b>5</b><b>6</b><b>7</b><b>8</b><b>9</b></span></span>';
    }
    return '<span class="k-od" aria-hidden="true" data-target="' + s + '">' + out + '</span>';
  }
  function setOdo(el, p) {
    if (!el) return;
    var target = el.getAttribute('data-target') || '', cols = el.querySelectorAll('.k-ods');
    for (var i = 0; i < cols.length; i++) {
      var d = (parseInt(target.charAt(i), 10) || 0) * p;
      cols[i].style.transform = 'translateY(' + (-d * 10).toFixed(2) + '%)';
    }
  }

  /* ------------------------------------------------------- كلون الحاسبة -- */
  /* شريط اللوجوهات: صورة واحدة (سيكوينس مكرّر مرتين) كخلفية متكرّرة.
     مفيش تحميل صور وقت التشغيل، فمفيش فراغ ولا قياس ناقص. */
  var MQ_W = 2835, MQ_H = 34, MQ_SEQ = 1417.5;
  function mqSrc() {
    if (typeof window !== 'undefined' && window.__PE_MQ_SRC) return window.__PE_MQ_SRC;
    var el = document.querySelector('[data-pe-explain]');
    return (el && el.getAttribute('data-pe-mq')) || 'mq-sprite.webp';
  }
  function mqHtml(t) {
    return '<div class="pe-mq"></div>';
  }


  function cloneHtml(t, products, banks) {
    var curBtn = function (k, flag, label) {
      return '<div class="k-curbtn" data-cur="' + k + '"><i class="k-fl k-fl-' + flag + '"></i><span>' + label + '</span></div>';
    };
    var chip = function (row, k, label, on) {
      return '<div class="k-chip' + (on ? ' on' : '') + '" data-' + row + '="' + k + '">' + label + '</div>';
    };
    var ti = function (k, label) { return '<label><span class="k-ti k-empty" data-t="' + k + '">' + label + '</span></label>'; };
    var bars = t.barRows || FALLBACK.bars.map(function (b, i) {
      return { name: t.banks[i] || b.ar, v: b.v, pct: b.v / 21.5 * 100 };
    });
    var barHtml = bars.map(function (b) {
      return '<div class="k-bar-row"><span class="k-bar-name">' + b.name + '</span>' +
        '<span class="k-bar-track"><i class="k-bar" data-w="' + b.pct.toFixed(2) + '"></i></span>' +
        '<span class="k-bar-v">' + b.v.toFixed(2) + '%</span></div>';
    }).join('');

    return '' +
    '<div class="k-card" data-card="form">' +
      '<div class="k-h"><span>' + t.card1Title + '</span><span class="k-badge">' + t.card1Badge + '</span></div>' +
      '<p class="k-sub">' + t.card1Sub + '</p>' +
      '<p class="k-cmp">' + t.compareLine + ' <b>' + products + '</b> ' + t.compareLine2 + ' <b>' + banks + '</b> ' + t.compareLine3 + '</p>' +

      '<div class="k-field k-flat" data-f="cur">' +
        '<span class="k-lbl">' + t.curLbl + '</span>' +
        '<div class="k-cur">' + curBtn('egp', 'eg', t.curEgp) + curBtn('usd', 'us', t.curUsd) + '</div>' +
      '</div>' +

      '<div class="k-field" data-f="amt">' +
        '<span class="k-lbl">' + t.amtLbl + '</span>' +
        '<div class="k-amt"><div class="k-inp"><span class="k-ph">' + t.amtPh + '</span><span data-amt></span></div>' +
        '<div class="k-clear">' + t.clear + '</div></div>' +
      '</div>' +

      '<div class="k-field" data-f="term">' +
        '<span class="k-lbl">' + t.termLbl + '</span>' +
        '<div class="k-term">' + ti('d', t.d) + ti('mo', t.mo) + ti('y', t.y) + '</div>' +
      '</div>' +

      '<div class="k-field" data-f="type">' +
        '<span class="k-lbl">' + t.typeLbl + '</span>' +
        '<div class="k-row" data-row="type">' +
          chip('t', 'all', t.all, true) + chip('t', 'accounts', t.accounts) + chip('t', 'deposits', t.deposits) +
          chip('t', 'certificates', t.certs) + chip('t', 'funds', t.funds) +
        '</div>' +
      '</div>' +

      '<div class="k-field" data-f="rate">' +
        '<span class="k-lbl">' + t.rateLbl + '</span>' +
        '<div class="k-row" data-row="rate">' +
          chip('r', 'all', t.all, true) + chip('r', 'fixed', t.fixed) + chip('r', 'variable', t.variable) +
        '</div>' +
      '</div>' +

      '<div class="k-field" data-f="bank">' +
        '<span class="k-lbl">' + t.bankLbl + '</span>' +
        '<div class="k-amt"><div class="k-sel"><span data-bank>' + t.bankPh + '</span><i class="k-car"></i></div>' +
        '<div class="k-clear">' + t.clear + '</div></div>' +
      '</div>' +

      '<div class="k-field" data-f="isl">' +
        '<div class="k-isl"><span class="k-check"><i>✓</i></span><span>' + t.isl + '</span></div>' +
      '</div>' +
    '</div>' +

    '<div class="k-card" data-card="result">' +
      '<div class="k-hero" data-f="hero">' +
        '<div class="k-eyebrow">' + t.eyebrow + '</div>' +
        '<div class="k-rate">' + (t.heroRate || FALLBACK.hero.rate) + '%</div>' +
        '<div class="k-prod">' + t.prod + '<span>' + t.prodBank + '</span></div>' +
        '<div class="k-fig" data-fig><span class="k-fp">' + t.figPrompt + '</span><span class="k-fv"></span></div>' +
      '</div>' +
      '<div class="k-stats">' +
        '<div class="k-stat"><b>' + t.st1 + '</b><i>' + t.st1i + '</i></div>' +
        '<div class="k-stat"><b>' + t.st2 + '</b><i>' + t.st2i + '</i></div>' +
        '<div class="k-stat"><b>' + t.st3 + '</b><i>' + t.st3i + '</i></div>' +
      '</div>' +
      '<div class="k-bars-wrap" data-f="bars">' +
        '<div class="k-bars-h">' + t.barsH + '</div>' +
        '<div class="k-bars">' + barHtml + '</div>' +
      '</div>' +
    '</div>';
  }

  /* ------------------------------------------------------------- الحالة -- */
  var ST = {
    host: null, root: null, stage: null, cam: null, clone: null, lead: null,
    capEl: null, numEl: null, segs: [], rings: [], tap: null, fab: null,
    rects: {}, cams: {}, camWide: null, cloneW: 0, cloneH: 0,
    safe: {w: 0, h: 0, cx: 0, cy: 0},
    seq: [], loopMs: 0, introMs: 0, outroMs: 0, moveMs: 0, tailMs: 0, fadeMs: 0,
    products: 550, banks: 36,
    playing: false, visible: false, mounted: false, dead: false, loopIndex: 0,
    t0: 0, raf: 0, lastT: -1, lastCap: -1, lastNum: -1, lastAmt: -1,
    reduced: false, manual: false
  };

  function mobile() { return window.matchMedia('(max-width: 899px)').matches; }
  function reduced() { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; }

  /* ------------------------------------------------------------ المشاهد -- */
  var BEATS = [
    { key: 'currency', rect: 'cur', step: 1 },
    { key: 'amount', rect: 'amt', step: 1 },
    { key: 'term', rect: 'term', step: 1 },
    { key: 'type', rect: 'type', step: 1 },
    { key: 'rate', rect: 'rate', step: 1 },
    { key: 'bank', rect: 'bank', step: 1 },
    { key: 'islamic', rect: 'isl', step: 1 },
    { key: 'compare', rect: 'bars', step: 1 },
    { key: 'result', rect: 'hero', step: 1 },
    { key: 'hero', rect: 'hero', step: 0 },
    { key: 'bars6', rect: 'bars', step: 0 },
    { key: 'grid6', rect: 'gridtop', step: 0, move: 1100, anchor: 'top' }
  ];

  /* ------------------------------------------------------ قياس ومواضع الكاميرا -- */
  function measure() {
    if (!ST.stage) return;
    var mob = mobile();
    var stageW = ST.stage.clientWidth, stageH = ST.stage.clientHeight;
    /* شريط الشرح: خلفية صلبة + تدرّج تلاشي فوقه. خط التلاشي هو الحدّ اللي
       الكاميرا لازم تخلّيه في فراغ، عشان مفيش عنصر يتقطع في حرف الفريم. */
    var feather = mob ? 44 : 52;
    ST.cam.style.transform = 'none';
    var sr = ST.stage.getBoundingClientRect();
    var lbEl = $('.pe-lb', ST.root);
    ST.cutLine = lbEl ? (lbEl.getBoundingClientRect().top - sr.top) - feather : stageH - 150;
    if (!(ST.cutLine > stageH * 0.45)) ST.cutLine = stageH - 150;
    ST.feather = feather;
    ST.safe.w = stageW - (mob ? 20 : 48);
    ST.safe.cx = stageW / 2;
    ST.safe.h = ST.cutLine - (mob ? 10 : 16);
    ST.safe.cy = (mob ? 10 : 16) + ST.safe.h / 2;
    ST.cloneW = ST.clone.offsetWidth;
    ST.cloneH = ST.clone.offsetHeight;
    ST.rects = {};
    $$('[data-f]', ST.clone).forEach(function (el) {
      var r = el.getBoundingClientRect();
      ST.rects[el.getAttribute('data-f')] = {
        x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height
      };
    });
    ST.els = {};
    $$('[data-f]', ST.clone).forEach(function (el) { ST.els[el.getAttribute('data-f')] = el; });
    ST.mqW = ST.mqTrack ? ST.mqTrack.scrollWidth : 0;
    $$('[data-card]', ST.clone).forEach(function (el) {
      var r = el.getBoundingClientRect();
      ST.rects['card:' + el.getAttribute('data-card')] = {
        x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height
      };
    });

    (function () {
      var head = ST.rects['res'], cards = $$('.k-pc', ST.clone);
      if (!head || !cards.length) return;
      function box(list) {
        var x0 = head.x, x1 = head.x + head.w, y1 = head.y;
        list.forEach(function (c) {
          var r = c.getBoundingClientRect();
          var q = { x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height };
          x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x + q.w); y1 = Math.max(y1, q.y + q.h);
        });
        return { x: x0, y: head.y, w: x1 - x0, h: y1 - head.y };
      }
      ST.rects['gridtop'] = box([cards[0]]);
      ST.rects['gridfull'] = box(cards);
    })();

    /* عناصر ورقية (بدون أبناء) عشان نعرف الفراغات بينها */
    ST.leaf = [];
    $$('*', ST.clone).forEach(function (el) {
      if (el.children.length) return;
      var r = el.getBoundingClientRect();
      if (r.height < 3) return;
      ST.leaf.push([r.top - sr.top, r.bottom - sr.top]);
    });

    /* لو خط التلاشي واقع جوه عنصر، نزحّ الكاميرا رأسيًا لأقرب فراغ */
    function gapSnap(cam, sc) {
      if (!ST.leaf || !ST.leaf.length) return cam;
      var line = ST.cutLine;
      function ok(ty) {
        var lc = (line - ty) / sc;
        for (var i = 0; i < ST.leaf.length; i++) {
          var b = ST.leaf[i];
          if (lc > b[0] - 3 && lc < b[1] + 3) return false;
        }
        return true;
      }
      var H = ST.cloneH * sc;
      function clampTy(v) { return clamp(v, stageH - H, 0); }
      if (ok(cam.ty)) return cam;
      for (var d = 5; d <= 70; d += 5) {
        if (ok(clampTy(cam.ty - d))) { cam.ty = clampTy(cam.ty - d); return cam; }
        if (ok(clampTy(cam.ty + d))) { cam.ty = clampTy(cam.ty + d); return cam; }
      }
      return cam;
    }

    /* ---- كادر ثابت: مقياس واحد لكل مشهد، ومفيش زوم داخل وخارج ----
       الديسكتوب بيعرض كارت واحد بعرض الاستيدج بالكامل (مفيش حاجة من الكارت
       التاني باينة)، والانتقال بين الحاجات بان هادي. الموبايل نفس المقياس
       في كل اللقطات. */
    var cardW = mob ? ST.cloneW : 536;
    /* الديسكتوب: الكارت كامل بعرضه وبهوامش حواليه زي الموبايل، مش سلايس مقصوص */
    var sCard = mob ? stageW / cardW : Math.min(1.28, (stageW - 150) / 536);
    var sGrid = mob ? sCard : Math.min(1, ST.safe.w / ST.cloneW);
    ST.camStart = null;

    function camFor(r, sc, anchor) {
      var H = ST.cloneH * sc, W = ST.cloneW * sc;
      var tx = stageW / 2 - sc * (r.x + r.w / 2);
      var ty = anchor === 'top'
        ? (ST.safe.cy - ST.safe.h / 2) - sc * r.y
        : ST.safe.cy - sc * (r.y + r.h / 2);
      tx = clamp(tx, stageW - W, 0);
      ty = clamp(ty, stageH - H, 0);
      return { s: sc, tx: tx, ty: ty };
    }

    ST.cams = {};
    BEATS.forEach(function (b) {
      var key = b.rect === 'gridtop' ? (mob ? 'gridtop' : 'gridfull') : b.rect;
      var r = ST.rects[key];
      if (!r) { ST.cams[b.key] = { s: sCard, tx: (stageW - ST.cloneW * sCard) / 2, ty: 0 }; return; }
      var sc = sCard;
      if (b.rect === 'gridtop') {
        sc = mob ? sCard : Math.min(ST.safe.w / r.w, ST.safe.h / r.h);
      }
      ST.cams[b.key] = gapSnap(camFor(r, sc, b.anchor), sc);
    });
    ST.camStart = ST.cams[BEATS[0].key];
    buildTimeline();
  }

  /* --------------------------------------------------------- التسلسل الزمني -- */
  function buildTimeline() {
    var t = tv();
    var FADE = 90;
    ST.introMs = 1460;
    ST.outroMs = 0;        // مفيش سحب في الآخر: الفيديو بيخلص على الكروت + CTA
    ST.tailMs = 420;
    ST.fadeMs = FADE;

    var clock = ST.introMs, seq = [];
    for (var i = 0; i < BEATS.length; i++) {
      var b = BEATS[i];
      var cap = b.step ? t.caps[i] : t['fin' + (i - 8)];
      var MOVE = b.move || 800;
      var hold = clamp(560 + cap.length * 20, 820, 1180);
      seq.push({ key: b.key, rect: b.rect, step: b.step, cap: cap,
                 moveStart: clock, arrive: clock + MOVE, holdEnd: clock + MOVE + hold });
      clock = clock + MOVE + hold + FADE;
    }
    ST.seq = seq;
    ST.ctaStart = clock;
    ST.loopMs = clock + 1590 + ST.tailMs;
  }

  function lerp(a, b, u) { return a + (b - a) * u; }
  function lerpCam(a, b, u) {
    var e = easeInOut(u);
    return { s: lerp(a.s, b.s, e), tx: lerp(a.tx, b.tx, e), ty: lerp(a.ty, b.ty, e) };
  }

  function camAt(t) {
    var q = ST.seq, n = q.length;
    if (t < q[0].arrive) return ST.cams[q[0].key];
    for (var i = 1; i < n; i++) {
      if (t < q[i].arrive) {
        if (t < q[i].moveStart) return ST.cams[q[i - 1].key];
        return lerpCam(ST.cams[q[i - 1].key], ST.cams[q[i].key],
          (t - q[i].moveStart) / (q[i].arrive - q[i].moveStart));
      }
    }
    return ST.cams[q[n - 1].key];
  }

  function beatAt(t) {
    var q = ST.seq;
    for (var i = 0; i < q.length; i++) if (t < q[i].arrive) return i - 1;
    return q.length - 1;
  }

  /* --------------------------------------------------------------- الرسم -- */
  var AMOUNT = '250,000';
  var LEAD_N = 500;          // «أكثر من 500» — رقم أرضي مش بيتغير
  var FOCUS = [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2];

  function pv(i, off, dur, t) {
    var a = ST.seq[i].arrive + off;
    return clamp((t - a) / dur, 0, 1);
  }
  function setText(el, s) { if (el && el.__v !== s) { el.__v = s; el.textContent = s; } }

  function dimAt(f) {
    var DIM = 0.62;
    var form = f <= 0 ? 1 : (f >= 1 ? DIM : lerp(1, DIM, f));
    var res = f <= -1 ? 1 : (f <= 0 ? lerp(1, DIM, f + 1) : (f <= 1 ? lerp(DIM, 1, f) : lerp(1, DIM, f - 1)));
    var grid = f <= 0 ? DIM : (f <= 1 ? DIM : lerp(DIM, 1, f - 1));
    return { form: form, res: res, grid: grid };
  }

  function render(t) {
    ST.curT = t;
    var q = ST.seq, n = q.length, tx = tv();

    /* ---- الكاميرا: مقياس ثابت + بان هادي، مفيش زوم ---- */
    var c = camAt(t);
    ST.cam.style.transform = 'translate3d(' + c.tx.toFixed(2) + 'px,' + c.ty.toFixed(2) + 'px,0) scale(' + c.s.toFixed(4) + ')';

    /* ---- التعتيم + إبراز العنصر المستهدف ---- */
    var beat = beatAt(t);
    var dm = dimAt(FOCUS[beat < 0 ? 0 : beat]);
    ST.cardForm.style.opacity = dm.form.toFixed(3);
    ST.cardRes.style.opacity = dm.res.toFixed(3);
    var gOn = clamp((t - q[11].moveStart + 100) / 320, 0, 1);
    ST.gridWrap.style.opacity = (dm.grid * gOn).toFixed(3);

    var hotEl = (beat >= 0 && ST.els) ? ST.els[q[beat].rect] : null;
    if (ST.hotEl && ST.hotEl !== hotEl) ST.hotEl.classList.remove('pe-hot');
    if (hotEl && t >= q[beat].arrive - 60) hotEl.classList.add('pe-hot');
    ST.hotEl = hotEl;

    /* ---- العملة ---- */
    var pCur = pv(0, 60, 260, t);
    var egp = ST.el.egp;
    egp.style.background = mix('#FAF7F2', '#6B132B', pCur);
    egp.style.color = mix('#4a3a30', '#ffffff', pCur);
    egp.style.borderColor = mix('#d8cfc0', '#6B132B', pCur);

    /* ---- المبلغ ---- */
    var pAmt = pv(1, 70, 620, t);
    var shown = Math.round(pAmt * AMOUNT.length);
    setText(ST.el.amt, AMOUNT.slice(0, shown));
    ST.el.ph.style.opacity = shown > 0 ? 0 : 1;
    var lit = pv(1, 40, 240, t);
    ST.el.amtBox.style.borderColor = mix('#d8cfc0', '#6B132B', lit);
    ST.el.amtBox.style.background = mix('#FAF7F2', '#ffffff', lit);
    ST.el.amtBox.style.boxShadow = '0 0 0 ' + (3 * lit).toFixed(2) + 'px rgba(107,19,43,' + (0.10 * lit).toFixed(3) + ')';

    /* ---- العائد المتوقع ---- */
    var pFig = pv(1, 700, 760, t);
    setOdo(ST.el.fig, easeOut(pFig));
    ST.el.fp.style.display = pFig > 0.02 ? 'none' : 'inline-block';
    ST.el.fv.style.display = pFig > 0.02 ? 'flex' : 'none';

    /* ---- المدة ---- */
    var pTerm = pv(2, 130, 240, t);
    ST.el.y.textContent = pTerm > 0.35 ? '3' : tx.y;
    ST.el.y.className = 'k-ti' + (pTerm > 0.35 ? '' : ' k-empty');

    /* ---- نوع الوعاء ---- */
    var pType = pv(3, 80, 260, t);
    chipPaint(ST.el.cert, pType);
    chipPaint(ST.el.typeAll, 1 - pType);

    /* ---- طبيعة العائد ---- */
    var pRate = pv(4, 80, 260, t);
    chipPaint(ST.el.fixed, pRate);
    chipPaint(ST.el.rateAll, 1 - pRate);

    /* ---- البنك ---- */
    var pBank = pv(5, 150, 240, t);
    setText(ST.el.bank, pBank > 0.5 ? tx.bankName : tx.bankPh);
    ST.el.bankSel.style.borderColor = mix('#d8cfc0', '#6B132B', pBank);
    ST.el.bankSel.style.background = mix('#FAF7F2', '#ffffff', pBank);

    /* ---- الإسلامية ---- */
    var pIsl = pv(6, 80, 240, t);
    ST.el.check.style.background = mix('#ffffff', '#6B132B', pIsl);
    ST.el.check.style.borderColor = mix('#b9ab99', '#6B132B', pIsl);
    ST.el.check.firstChild.style.opacity = pIsl.toFixed(3);

    /* ---- المقارنة: الأشرطة ---- */
    var bars = ST.el.bars;
    for (var i = 0; i < bars.length; i++) {
      var pb = pv(7, 80 + i * 70, 480, t);
      var w = parseFloat(bars[i].getAttribute('data-w')) || 0;
      bars[i].style.width = (w * easeOut(pb)).toFixed(2) + '%';
      bars[i].style.background = mix('#6B132B', '#C59A2B', i < 3 ? pb : 0);
    }
    var pTop = pv(7, 560, 320, t);
    ST.el.barRows.forEach(function (row, k) {
      row.style.background = k < 3 && pTop > 0
        ? 'linear-gradient(90deg,rgba(212,167,58,' + (0.18 * pTop).toFixed(3) + '),rgba(212,167,58,0))' : 'none';
      row.style.boxShadow = k < 3 && pTop > 0 ? 'inset 3px 0 0 rgba(212,167,58,' + pTop.toFixed(2) + ')' : 'none';
    });

    /* ---- الشبكة: العدّاد + الكروت (آخر مشهد) ---- */
    var pCount = pv(11, 140, 1100, t);
    setOdo(ST.el.count, easeOut(pCount));
    ST.el.gridCards.forEach(function (card, k) {
      var pc = pv(11, 240 + k * 80, 380, t);
      var e = easeOut(pc);
      card.style.opacity = e.toFixed(3);
      card.style.transform = 'translateY(' + ((1 - e) * 18).toFixed(2) + 'px) scale(' + (0.97 + 0.03 * e).toFixed(4) + ')';
    });

    /* ---- شريط البنوك المتحرك (ماشي على التايم لاين، مش CSS) ---- */
    if (ST.mq) {
      var ph = (ST.loopIndex + t / ST.loopMs) % 1;
      ST.mq.style.backgroundPositionX = (-(ph * MQ_SEQ)).toFixed(2) + 'px';
    }

    /* ---- السطر الافتتاحي: كشف على أجزاء + عدّاد + نبضة ---- */
    /* السطر الافتتاحي ظاهر من أول فريم (بدون صعود) عشان وصلة اللف تبقى ناعمة */
    for (var lp = 0; lp < ST.leadParts.length; lp++) {
      var lel = ST.leadParts[lp];
      lel.style.opacity = '1';
      lel.style.transform = 'none';
    }
    setOdo(ST.leadN1, 1);
    setOdo(ST.leadN2, 1);

    /* نفس الكرم في أول وآخر اللفّة: حجاب بلون الاستيدج بيتلاشى خلال 350ms */
    if (ST.veil) {
      var dEdge = Math.min(t, ST.loopMs - t);
      var edge = Math.max(0, Math.min(1, (dEdge - 60) / 290));
      ST.veil.style.opacity = (1 - Math.max(0, edge)).toFixed(3);
      if (ST.mq) ST.mq.style.opacity = Math.max(0, edge).toFixed(3);
    }
    var PULSE = [[1, 1350], [3, 1520]];
    for (var pp = 0; pp < PULSE.length; pp++) {
      var u2 = clamp((t - PULSE[pp][1]) / 760, 0, 1), pel = ST.leadParts[PULSE[pp][0]];
      if (!pel) continue;
      pel.style.boxShadow = (u2 > 0 && u2 < 1)
        ? '0 0 0 ' + (2 + u2 * 13).toFixed(1) + 'px rgba(197,155,39,' + (0.34 * (1 - u2)).toFixed(3) + ')'
        : 'none';
    }

    /* ---- شريط الشرح ---- */
    var capI = -1, capOp = 0;
    for (var j = 0; j < n; j++) {
      var st = q[j];
      if (t >= st.arrive - 70 && t <= st.holdEnd + 70) {
        capI = j;
        var pin = clamp((t - (st.arrive - 70)) / 220, 0, 1);
        var pout = clamp((t - (st.holdEnd - 30)) / 100, 0, 1);
        capOp = Math.min(pin, 1 - pout);
        break;
      }
    }
    if (t >= ST.ctaStart && t <= ST.ctaStart + 1400) {
      capI = -2;
      var ci = clamp((t - ST.ctaStart) / 240, 0, 1);
      var co = clamp((t - (ST.ctaStart + 1290)) / 110, 0, 1);
      capOp = Math.min(ci, 1 - co);
    }
    if (capI >= 0) {
      setText(ST.capEl, q[capI].cap);
      setText(ST.numEl, q[capI].step ? (tx.step + ' ' + String(capI + 1) + ' / 9') : tx.resLabel);
    } else if (capI === -2) {
      setText(ST.capEl, tx.cta);
      setText(ST.numEl, '↑');
    }
    ST.capEl.parentNode.style.opacity = capOp.toFixed(3);
    ST.capEl.parentNode.style.transform = 'translateY(' + ((1 - capOp) * 7).toFixed(2) + 'px)';

    /* ---- حلقة التركيز ---- */
    var ringOn = [0, 0];
    for (var r2 = 0; r2 < n; r2++) {
      var ss = q[r2];
      var pi = clamp((t - (ss.arrive - 110)) / 280, 0, 1);
      var po = clamp((t - (ss.holdEnd - 40)) / 150, 0, 1);
      var op2 = Math.min(pi, 1 - po);
      if (op2 <= 0) continue;
      var rr = ST.rects[ss.rect];
      if (!rr) continue;
      var ring = ST.rings[r2 % 2];
      ring.style.left = (rr.x - 8) + 'px';
      ring.style.top = (rr.y - 8) + 'px';
      ring.style.width = (rr.w + 16) + 'px';
      ring.style.height = (rr.h + 16) + 'px';
      ringOn[r2 % 2] = Math.max(ringOn[r2 % 2], op2);
    }
    ST.rings[0].style.opacity = ringOn[0].toFixed(3);
    ST.rings[1].style.opacity = ringOn[1].toFixed(3);

    /* ---- نبضة الضغط (على الاختيارات بس) ---- */
    var tapOp = 0, tapScale = 1, tapAt = null;
    for (var m = 0; m < 7; m++) {
      var at = q[m].arrive + 40;
      if (t >= at && t <= at + 560) { tapAt = m; break; }
    }
    if (tapAt !== null) {
      var u3 = (t - (q[tapAt].arrive + 40)) / 560;
      tapOp = (1 - u3) * 0.85;
      tapScale = 0.35 + u3 * 0.95;
      var rect = ST.rects[q[tapAt].rect];
      if (rect) {
        ST.tap.style.left = (rect.x + rect.w / 2) + 'px';
        ST.tap.style.top = (rect.y + rect.h / 2) + 'px';
      }
    }
    ST.tap.style.opacity = tapOp.toFixed(3);
    ST.tap.style.transform = 'translate(-50%,-50%) scale(' + tapScale.toFixed(3) + ')';

    /* ---- ستارة البداية والنهاية ---- */
    var op = 1;
    var end = ST.loopMs - ST.tailMs;
    if (t > end) op = 1 - clamp((t - end) / 170, 0, 1);
    /* الاستيدج ظاهر من أول فريم — مفيش فريم بصندوق فاضي */
    ST.cam.style.opacity = op.toFixed(3);
  }

  /* ---------------------------------------------------- شبكة الكروت (المكافأة) -- */
  var CSS2 = `
.k-gt{grid-column:1/-1;margin-top:2px}
.k-res{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:900;color:var(--bo);
  background:linear-gradient(90deg,#FAF7F2,#FBF2DC);border:1px solid var(--goldline);border-radius:12px;
  padding:9px 12px;margin:0 0 12px;line-height:1.4}
.k-res .k-od{color:var(--bo);font-size:15px}
.k-grid{display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:900px){.k-grid{grid-template-columns:repeat(3,1fr);gap:16px}}
.k-pc{background:#fff;border:1px solid #d8d8d8;border-radius:16px;padding:14px;box-shadow:0 1px 2px rgba(0,0,0,.05);
  display:flex;flex-direction:column;gap:8px;will-change:transform,opacity}
.k-pc.gold{border:2px solid #C59B27;box-shadow:0 0 0 4px rgba(197,155,39,.12),0 8px 20px -14px rgba(107,19,43,.5)}
.k-pc-h{display:flex;align-items:center;gap:8px}
.k-pc-logo{flex:0 0 auto;height:26px;min-width:44px;border:1px solid #E5E7EB;border-radius:8px;background:#fff;
  display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:900;color:#8A1538;letter-spacing:.3px}
.k-pc-bank{font-size:11px;font-weight:800;color:var(--mut);line-height:1.2}
.k-pc-tag{align-self:flex-start;font-size:10px;font-weight:900;color:var(--bo);background:#F7EEF1;
  border:1px solid rgba(107,19,43,.18);border-radius:6px;padding:2px 6px}
.k-pc-t{font-size:14px;font-weight:900;color:#111827;margin:0;line-height:1.4}
.k-pc-t span{display:block;font-size:11px;font-weight:800;color:var(--mut);margin-top:2px}
.k-pc-r{margin-top:auto;background:#FAF7F2;border:1px solid var(--line2);border-radius:10px;padding:8px 10px}
.k-pc-r i{display:block;font-style:normal;font-size:10px;font-weight:800;color:var(--mut)}
.k-pc-r b{display:block;font-size:16px;font-weight:900;color:var(--bo);margin-top:1px;direction:ltr;text-align:start}
.k-pc-r u{display:block;text-decoration:none;font-size:10px;font-weight:800;color:#8a6a1f;margin-top:3px}
`;

  var CARDS = [
    { logo: 'NBE', bank: 'البنك الأهلي المصري', bankEn: 'National Bank of Egypt', tag: 'شهادة ادخار • ثابت', tagEn: 'Certificate • fixed',
      title: 'الشهادة البلاتينية الثلاثية', titleEn: 'Platinum 3-year certificate', sub: 'ربع سنوي', subEn: 'Quarterly', rate: '18.85%', unit: 'سنوياً', unitEn: 'a year',
      exp: '≈ 11,781 ج.م ربع سنوي', expEn: '≈ EGP 11,781 a quarter', gold: true },
    { logo: 'NBE', bank: 'البنك الأهلي المصري', bankEn: 'National Bank of Egypt', tag: 'شهادة ادخار • ثابت', tagEn: 'Certificate • fixed',
      title: 'الشهادة البلاتينية الثلاثية', titleEn: 'Platinum 3-year certificate', sub: 'شهري', subEn: 'Monthly', rate: '18.75%', unit: 'سنوياً', unitEn: 'a year',
      exp: '≈ 3,906 ج.م شهرياً', expEn: '≈ EGP 3,906 a month' },
    { logo: 'NBE', bank: 'البنك الأهلي المصري', bankEn: 'National Bank of Egypt', tag: 'شهادة ادخار • متدرج', tagEn: 'Certificate • step-up',
      title: 'الشهادة البلاتينية المتدرجة', titleEn: 'Platinum step-up certificate', sub: 'صرف سنوي', subEn: 'Annual payout', rate: '22.00%', unit: 'السنة الأولى', unitEn: 'year one',
      exp: '≈ 55,000 ج.م سنوياً', expEn: '≈ EGP 55,000 a year' }
  ];

  function gridHtml(t) {
    var en = isEN();
    var cards = (t.gridCards || []).map(function (c, i) {
      return '<article class="k-pc' + (c.gold ? ' gold' : '') + '" data-pc="' + i + '">' +
        '<div class="k-pc-h"><span class="k-pc-logo">' + c.logo + '</span><span class="k-pc-bank">' + (en ? c.bankEn : c.bank) + '</span></div>' +
        '<span class="k-pc-tag">' + (en ? c.tagEn : c.tag) + '</span>' +
        '<h4 class="k-pc-t">' + (en ? c.titleEn : c.title) + '<span>' + (en ? c.subEn : c.sub) + '</span></h4>' +
        '<div class="k-pc-r"><i>' + (en ? 'Annual rate' : 'معدل العائد السنوي') + '</i>' +
        '<b>' + c.rate + ' <small style="font-size:11px">' + (en ? c.unitEn : c.unit) + '</small></b>' +
        '<u>' + (en ? c.expEn : c.exp) + '</u></div>' +
        '</article>';
    }).join('');
    var n = t.gridCount || (t.gridCards ? t.gridCards.length : 0);
    return '<div class="k-gt"><div class="k-res" data-f="res">' +
      (en ? 'Found ' : 'تم العثور على ') + odoHtml(n) + (en ? ' documented products that match your choices' : ' وعاء موثق مطابق لاختياراتك') +
      '</div><div class="k-grid" data-f="grid">' + cards + '</div></div>';
  }

  /* ------------------------------------------------------------ التركيب -- */
  function ensureStyle() {
    if (document.getElementById('pe-ex-css')) return;
    var st = document.createElement('style');
    st.id = 'pe-ex-css';
    st.textContent = CSS + CSS2;
    document.head.appendChild(st);
  }

  function chipPaint(el, q) {
    if (!el) return;
    el.style.background = mix('#FAF7F2', '#6B132B', q);
    el.style.color = mix('#4a3a30', '#ffffff', q);
    el.style.borderColor = mix('#d8cfc0', '#6B132B', q);
  }

  function build(host) {
    ST.T = null; ST.D = readData();
    var t = tv();
    ensureStyle();

    var root = document.createElement('div');
    root.className = 'pe-ex notranslate';
    root.setAttribute('translate', 'no');
    root.innerHTML =
      mqHtml(t) +
      '<p class="pe-lead">' +
        '<span class="pe-l">' + t.leadA + '</span> ' +
        '<span class="pe-ln">' + odoHtml(LEAD_N) + '</span> ' +
        '<span class="pe-l">' + t.leadB + '</span> ' +
        '<span class="pe-ln">' + odoHtml(ST.banks) + '</span> ' +
        '<span class="pe-l">' + t.leadC + '</span>' +
      '</p>' +
      '<div class="pe-stage">' +
        '<div class="pe-cam"><div class="pe-clone">' + cloneHtml(t, ST.products, ST.banks) + gridHtml(t) + '</div>' +
          '<div class="pe-ring"></div><div class="pe-ring"></div><div class="pe-tap"></div>' +
        '</div>' +
        '<div class="pe-vig"></div>' +
        '<div class="pe-lb"><div class="pe-lb-in"><span class="pe-num"><span class="pe-num-t">1 / 9</span></span><span class="pe-cap"></span></div></div>' +
        '<div class="pe-veil"></div>' +
      '</div>';
    host.appendChild(root);

    ST.host = host; ST.root = root;
    ST.lead = $('.pe-lead', root);
    ST.stage = $('.pe-stage', root);
    ST.cam = $('.pe-cam', root);
    ST.clone = $('.pe-clone', root);
    ST.capEl = $('.pe-cap', root);
    ST.veil = $('.pe-veil', root);
    ST.numEl = $('.pe-num-t', root);
    ST.rings = $$('.pe-ring', root);
    ST.tap = $('.pe-tap', root);
    ST.cardForm = $('[data-card="form"]', root);
    ST.cardRes = $('[data-card="result"]', root);
    ST.gridWrap = $('.k-gt', root);

    ST.leadParts = $$('.pe-l, .pe-ln', root);
    ST.leadN1 = $('.k-od', ST.leadParts[1]);
    ST.leadN2 = $('.k-od', ST.leadParts[3]);
    ST.mq = $('.pe-mq', root);
    if (ST.mq) ST.mq.style.backgroundImage = 'url("' + mqSrc() + '")';
    ST.mqTrack = null;
    if (ST.mqTrack) {
      var fixW = function () {
        ST.mqW = ST.mqTrack.scrollWidth;
        var pills = $$('.pe-mq-i', ST.mqTrack);
        var n = Math.round(pills.length / 4);
        if (n > 0 && pills.length > n) {
          var d = pills[n].offsetLeft - pills[0].offsetLeft;
          if (d > 50) ST.mqSeq = d;
        }
        if (!ST.mqSeq) ST.mqSeq = ST.mqW / 4;
      };
      $$('.pe-mq-img', ST.mqTrack).forEach(function (im) {
        if (im.complete) return;
        im.addEventListener('load', fixW);
        im.addEventListener('error', fixW);
      });
      setTimeout(fixW, 400);
    }

    ST.el = {
      egp: $('[data-cur="egp"]', root),
      amt: $('[data-amt]', root),
      ph: $('.k-ph', root),
      amtBox: $('.k-amt .k-inp', root),
      fig: $('[data-fig]', root),
      y: $('[data-t="y"]', root),
      cert: $('[data-t="certificates"]', root),
      typeAll: $('[data-t="all"]', root),
      fixed: $('[data-r="fixed"]', root),
      rateAll: $('[data-r="all"]', root),
      bank: $('[data-bank]', root),
      bankSel: $('.k-sel', root),
      check: $('.k-check', root),
      bars: $$('.k-bar', root),
      barRows: $$('.k-bar-row', root),
      count: $('.k-res .k-od', root),
      gridCards: $$('.k-pc', root)
    };
    ST.el.fp = $('.k-fp', root);
    ST.el.fv = $('.k-fv', root);
    ST.el.fv.innerHTML = odoHtml(t.heroFig || FALLBACK.hero.fig) + '<small>' + t.figUnit + '</small>';
    ST.el.fig = $('.k-od', ST.el.fv);
  }

  /* ------------------------------------------------------------ التشغيل -- */
  function seen() { try { return sessionStorage.getItem(SS_KEY) === '1'; } catch (e) { return false; } }
  function markSeen() { try { sessionStorage.setItem(SS_KEY, '1'); } catch (e) {} }

  function staticFallback(host) {
    ST.host = host;
    ST.T = null; ST.D = readData();
    ensureStyle();
    var t = tv();
    var steps = [t.caps[0], t.caps[1], t.caps[2], t.caps[3]];
    var root = document.createElement('div');
    root.className = 'pe-ex notranslate';
    root.setAttribute('translate', 'no');
    root.setAttribute('dir', t.dir);
    root.setAttribute('lang', isEN() ? 'en' : 'ar');
    root.innerHTML = mqHtml(t) +
      '<p class="pe-lead">' + t.leadA + ' ' + LEAD_N + ' ' + t.leadB + ' ' + ST.banks + ' ' + t.leadC + '</p>' +
      '<ol class="pe-still">' + steps.map(function (c, i) {
        return '<li><button type="button"><span class="pe-n">' + (i + 1) + '</span><span>' + c + '</span></button></li>';
      }).join('') + '</ol>';
    host.appendChild(root);
    ST.root = root;
  }

  /* متابعة اللغة في الوضعين: المتحرك والثابت */
  function watchLang() {
    if (!('MutationObserver' in window) || ST.langObs) return;
    var lang = document.documentElement.lang, dir = document.documentElement.dir, cls = document.documentElement.className;
    ST.langObs = new MutationObserver(function () {
      var l2 = document.documentElement.lang, d2 = document.documentElement.dir, c2 = document.documentElement.className;
      if (l2 === lang && d2 === dir && c2 === cls) return;
      lang = l2; dir = d2; cls = c2;
      if (ST.dead || !ST.host) return;
      if (reduced()) {
        if (ST.root && ST.root.parentNode) ST.root.parentNode.removeChild(ST.root);
        ST.root = null;
        staticFallback(ST.host);
      } else {
        rebuild();
      }
    });
    ST.langObs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir', 'class'] });
  }

  function tick(now) {
    if (!ST.playing) return;
    /* نجدول الإطار الجاي قبل الرسم: لو حصل أي خطأ في render الشرح مايتجمّدش */
    ST.raf = requestAnimationFrame(tick);
    if (!ST.t0) { ST.t0 = now - (ST.pausedAt || 0); ST.lastT = -1; }
    var t = (now - ST.t0) % ST.loopMs;
    if (t < ST.lastT - 1) ST.loopIndex++;
    ST.lastT = t; ST.pausedAt = t; ST.lastFrameAt = now;
    try { render(t); } catch (e) {}
  }
  /* حرس الوقت: المتصفحات (و iOS بالأخص) بتوقف requestAnimationFrame
     أحيانًا من غير ما تبلّغ. بنلاحظ السكوت ونرجّع الحلقة من نفس النقطة. */
  function startWatch() {
    if (ST.watch) return;
    ST.watch = setInterval(function () {
      if (!ST.playing || ST.dead) return;
      if (performance.now() - (ST.lastFrameAt || 0) < 1200) return;
      cancelAnimationFrame(ST.raf);
      ST.t0 = 0; ST.lastFrameAt = performance.now();
      ST.raf = requestAnimationFrame(tick);
    }, 800);
  }
  function play() {
    if (!ST.root || ST.dead) return;
    ST.manual = false;
    ST.playing = true; ST.t0 = 0; ST.lastT = -1; ST.lastFrameAt = performance.now();
    cancelAnimationFrame(ST.raf);
    ST.raf = requestAnimationFrame(tick);
    startWatch();
  }
  function pause() {
    ST.playing = false;
    cancelAnimationFrame(ST.raf);
  }

  function rebuild() {
    if (!ST.root || ST.dead) return;
    var wasPlaying = ST.playing;
    pause();
    var host = ST.host;
    ST.root.parentNode.removeChild(ST.root);
    ST.mounted = false;
    ST.root = null;
    build(host);
    ST.mounted = true;
    measure();
    render(0);
    if (wasPlaying) play();
  }

  function mount(el) {
    el = el || document.querySelector('[data-pe-explain]');
    if (!el || ST.mounted || ST.dead) return;
    if (seen()) return;
    ST.products = parseInt(el.getAttribute('data-products'), 10) || 550;
    ST.banks = parseInt(el.getAttribute('data-banks'), 10) || 36;
    ST.tapKey = ['cur', 'amt', 'term', 'type', 'rate', 'bank', 'isl', null, null];
    ST.ringStep = [-1, -1];
    ST.mounted = true;

    if (reduced()) { staticFallback(el); watchLang(); return; }

    build(el);
    measure();
    render(0);

    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (ents) {
        ents.forEach(function (e) {
          if (ST.manual) return;
          if (e.isIntersecting && e.intersectionRatio > 0.25) {
            /* مش مشروطة بـ playing: على iOS ممكن الحلقة تكون ماتت والعلم لسه true */
            play();
          } else { pause(); }
        });
      }, { threshold: [0, 0.25, 0.5] });
      io.observe(ST.stage);
      ST.io = io;
    } else { play(); }

    /* الرجوع من الخلفية أو من bfcache: نكمّل من نفس النقطة */
    function resumeFromHide() {
      if (document.hidden || ST.dead || !ST.root) return;
      ST.t0 = 0; ST.lastFrameAt = performance.now();
      cancelAnimationFrame(ST.raf);
      if (!ST.playing) play(); else ST.raf = requestAnimationFrame(tick);
    }
    document.addEventListener('visibilitychange', resumeFromHide);
    window.addEventListener('pageshow', resumeFromHide);
    window.addEventListener('focus', resumeFromHide);

    var rt = 0;
    window.addEventListener('resize', function () {
      clearTimeout(rt);
      rt = setTimeout(function () { if (ST.root && !ST.dead) { measure(); render(ST.curT || 0); } }, 160);
    });

    watchLang();

    document.addEventListener('pointerdown', onTouch, true);
    document.addEventListener('change', onTouch, true);
  }

  function onTouch(e) {
    if (!ST.root || ST.dead || !e.target || !e.target.closest) return;
    if (e.target.closest('.pe-ex')) return;
    if (e.target.closest('#cb-section, #plan-section, #products-section, #currency-switch')) dismiss();
  }

  function dismiss() {
    if (!ST.root || ST.dead) return;
    pause();
    ST.dead = true;
    ST.mounted = false;
    if (ST.watch) { clearInterval(ST.watch); ST.watch = null; }
    if (ST.io) ST.io.disconnect();
    if (ST.langObs) ST.langObs.disconnect();
    document.removeEventListener('pointerdown', onTouch, true);
    document.removeEventListener('change', onTouch, true);
    var r = ST.root;
    r.classList.add('pe-out');
    markSeen();
    setTimeout(function () { if (r.parentNode) r.parentNode.removeChild(r); }, 460);
  }

  window.PEExplain = {
    version: VERSION,
    mount: mount,
    dismiss: dismiss,
    replay: function (el) {
      try { sessionStorage.removeItem(SS_KEY); } catch (e) {}
      ST.dead = false;
      mount(el || document.querySelector('[data-pe-explain]'));
      if (ST.root) { ST.t0 = 0; play(); }
    },
    play: play,
    pause: pause,
    seek: function (ms) { pause(); ST.manual = true; render(clamp(ms, 0, ST.loopMs - 1)); },
    loopMs: function () { return ST.loopMs; },
    _state: ST
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { mount(); });
  } else { mount(); }
})();
