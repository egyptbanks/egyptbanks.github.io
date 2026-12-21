/* اتجاه ج — منطق صفحات المقارنة (شهادات / ودائع / حسابات / صناديق) */
(function () {
  const { P, F, B } = window.D;
  const CFG = window.PAGE;
  const $ = s => document.querySelector(s);
  const $$ = s => Array.from(document.querySelectorAll(s));

  const I18N = {
    ar: {
      brand: 'البنوك في مصر', filter: 'تصفية', panelTitle: 'تصفية النتائج',
      currency: 'العملة', allCur: 'كل العملات', bank: 'البنك', allBanks: 'كل البنوك', searchBank: 'اكتب اسم البنك',
      deal: 'نوع المعاملات', all: 'الكل', conventional: 'نمطي', islamic: 'إسلامي',
      clearAll: 'مسح الكل', show: 'عرض', results: 'نتيجة', resultsMany: 'نتيجة',
      product: 'المنتج', rateCol: 'العائد السنوي', term: 'المدة', payout: 'دورية الصرف', min: 'الحد الأدنى',
      source: 'المصدر', compare: 'قارن', inCompare: '✓ في المقارنة', empty: 'لا توجد منتجات مطابقة للفلاتر المختارة. جرّب «مسح الكل».',
      annual: 'سنوياً', varRate: 'عائد متغير', noRate: 'غير متاح في المصدر',
      active: 'فلاتر نشطة', activeOne: 'فلتر نشط', allShown: 'كل البنوك',
      inCompareShort: 'في المقارنة', showCompare: 'اعرض المقارنة', close: 'إغلاق', kind: 'النوع', cmpTitle: 'مقارنة المنتجات',
      foot: 'الرقم هو أعلى نسبة معلنة للمنتج؛ النسب حسب الشريحة أو دورية الصرف على صفحة كل منتج. الأرقام منقولة من المصادر الرسمية المذكورة، وهي استرشادية ومتغيرة، والمصدر الرسمي هو المرجع.',
      fundType: 'النوع', perf: 'الأداء المعلن', nav: 'سعر الوثيقة', manager: 'مدير الصندوق',
      fundsFoot: 'بيانات الصناديق منقولة من صفحاتها الرسمية؛ الأداء المنشور ليس وعداً بعائد مستقبلي، وسعر الوثيقة يتغير يومياً.'
    },
    en: {
      brand: 'Banks in Egypt', filter: 'Filter', panelTitle: 'Filter results',
      currency: 'Currency', allCur: 'All currencies', bank: 'Bank', allBanks: 'All banks', searchBank: 'Search a bank',
      deal: 'Deal type', all: 'All', conventional: 'Conventional', islamic: 'Islamic',
      clearAll: 'Clear all', show: 'Show', results: 'result', resultsMany: 'results',
      product: 'Product', rateCol: 'Annual rate', term: 'Term', payout: 'Payout', min: 'Minimum',
      source: 'Source', compare: 'Compare', inCompare: '✓ Compared', empty: 'No products match these filters. Try “Clear all”.',
      annual: 'a year', varRate: 'Variable return', noRate: 'Not available in the source',
      active: 'active filters', activeOne: 'active filter', allShown: 'All banks',
      inCompareShort: 'in comparison', showCompare: 'Show comparison', close: 'Close', kind: 'Type', cmpTitle: 'Compare products',
      foot: 'The figure shown is the product’s highest published rate; rates by tier or payout frequency are on each product page. Figures come from the official sources named, are indicative and change, and the official source is the reference.',
      fundType: 'Type', perf: 'Published performance', nav: 'Unit price', manager: 'Fund manager',
      fundsFoot: 'Fund data comes from the official pages; published performance is not a promise of future return, and the unit price changes daily.'
    }
  };

  const DEF_CUR = 'ALL';
  const S = { lang: 'ar', cur: DEF_CUR, banks: new Set(), deal: 'all', cmp: new Set(), q: '', bankOpen: false };
  const t = k => I18N[S.lang][k];
  const isFunds = CFG.kind === 'funds';
  const CAT = P.filter(p => p[1] === CFG.cat);
  const rows = () => (isFunds ? F : CAT);

  const idOf = r => (isFunds ? r[13] : r[16]);
  const nmOf = r => isFunds ? (S.lang === 'ar' ? r[1] : (r[2] || r[1])) : (S.lang === 'ar' ? r[2] : (r[3] || r[2]));

  const CUR_NAME = { EGP: { ar: 'جنيه مصري', en: 'Egyptian pound' }, USD: { ar: 'دولار أمريكي', en: 'US dollar' },
    EUR: { ar: 'يورو', en: 'Euro' }, GBP: { ar: 'جنيه إسترليني', en: 'Pound sterling' },
    SAR: { ar: 'ريال سعودي', en: 'Saudi riyal' }, AED: { ar: 'درهم إماراتي', en: 'UAE dirham' },
    AUD: { ar: 'دولار أسترالي', en: 'Australian dollar' }, QAR: { ar: 'ريال قطري', en: 'Qatari riyal' } };

  function curOf(r) { return isFunds ? (r[12] || 'EGP') : r[13]; }
  function fmtRate(n) {
    let v = Math.round(n * 100000) / 100000;
    let s = String(v);
    if (s.indexOf('.') < 0) s += '.00'; else if (s.split('.')[1].length === 1) s += '0';
    return s;
  }
  function logo(i) {
    const code = B[i][2];
    return '<span class="logo"><img src="logos/' + code + '.webp" alt="" loading="lazy"'
      + ' onerror="if(!this.dataset.s){this.dataset.s=1;this.src=\'logos/' + code + '\';}'
      + 'else{this.parentNode.classList.add(\'ph\');this.style.display=\'none\';}"></span>';
  }
  function bankName(i) { return S.lang === 'ar' ? B[i][0] : B[i][1]; }
  function activeCount() { return (S.cur !== DEF_CUR ? 1 : 0) + S.banks.size + (!isFunds && S.deal !== 'all' ? 1 : 0); }
  function currencies() {
    const set = new Set();
    rows().forEach(r => set.add(curOf(r)));
    const rest = Array.from(set).filter(c => c !== 'EGP').sort((a, b) => a.localeCompare(b));
    return ['ALL'].concat(set.has('EGP') ? ['EGP'] : []).concat(rest);
  }
  function match(r) {
    if (S.cur !== 'ALL' && curOf(r) !== S.cur) return false;
    if (S.banks.size && !S.banks.has(r[0])) return false;
    if (!isFunds && S.deal === 'islamic' && !r[12]) return false;
    if (!isFunds && S.deal === 'conventional' && r[12]) return false;
    return true;
  }
  function view() {
    const list = rows().filter(match);
    if (isFunds) return list;
    return list.slice().sort((a, b) => {
      const ra = a[4] === null ? -1 : a[4], rb = b[4] === null ? -1 : b[4];
      if (ra === rb) return 0;
      return rb - ra;
    });
  }
  function countTxt(n) { return S.lang === 'ar' ? n + ' ' + t('results') : n + ' ' + (n === 1 ? t('results') : t('resultsMany')); }

  /* ---------- table + cards ---------- */
  function rateCell(r) {
    if (isFunds) return '';
    if (r[4] === null) return '<td class="r norate"><span class="rate" style="font-size:13px;color:#9CA3AF">' + t('noRate') + '</span></td>';
    const lbl = r[5] === 'variable' ? t('varRate') : t('annual');
    return '<td class="r"><span class="rate num">' + fmtRate(r[4]) + '<span class="pct">%</span></span><span class="sub">' + lbl + '</span></td>';
  }
  function badges(r) {
    let b = '';
    if (!isFunds && r[12]) b += '<span class="badge isl">' + t('islamic') + '</span>';
    if (!isFunds && r[5] === 'variable') b += ' <span class="badge var">' + t('varRate') + '</span>';
    return b;
  }
  function rowHtml(r) {
    const nm = nmOf(r);
    const cell = '<div class="pc">' + logo(r[0]) + '<div style="min-width:0"><div class="pb">' + bankName(r[0]) + '</div>'
      + '<div class="pn">' + nm + (badges(r) ? ' <span style="white-space:nowrap">' + badges(r) + '</span>' : '') + '</div></div></div>';
    if (isFunds) {
      return '<tr>'
        + '<td>' + cell + '</td>'
        + '<td class="d">' + (S.lang === 'ar' ? r[3] : (r[4] || r[3])) + '</td>'
        + '<td class="d">' + (S.lang === 'ar' ? r[5] : (r[6] || r[5])) + '</td>'
        + '<td class="d">' + (S.lang === 'ar' ? r[7] : (r[8] || r[7])) + '</td>'
        + '<td class="src"><a href="' + r[9] + '" target="_blank" rel="noopener">' + t('source') + ' ↗</a></td>'
        + '<td class="a"><button class="cmp' + (S.cmp.has(idOf(r)) ? ' on' : '') + '" data-cmp="' + idOf(r) + '">' + (S.cmp.has(idOf(r)) ? t('inCompare') : t('compare')) + '</button></td>'
        + '</tr>';
    }
    return '<tr>'
      + '<td>' + cell + '</td>'
      + rateCell(r)
      + '<td class="d">' + (S.lang === 'ar' ? r[6] : (r[7] || r[6])) + '</td>'
      + '<td class="d">' + (S.lang === 'ar' ? r[8] : (r[9] || r[8])) + '</td>'
      + '<td class="d">' + (S.lang === 'ar' ? r[10] : (r[11] || r[10])) + '</td>'
      + '<td class="src"><a href="' + r[14] + '" target="_blank" rel="noopener">' + t('source') + ' ↗</a></td>'
      + '<td class="a"><button class="cmp' + (S.cmp.has(idOf(r)) ? ' on' : '') + '" data-cmp="' + idOf(r) + '">' + (S.cmp.has(idOf(r)) ? t('inCompare') : t('compare')) + '</button></td>'
      + '</tr>';
  }
  function cardHtml(r) {
    const nm = nmOf(r);
    const top = '<div class="ct">' + logo(r[0]) + '<span class="pb">' + bankName(r[0]) + '</span>'
      + '<span style="margin-inline-start:auto;display:flex;gap:4px">' + badges(r) + '</span></div>';
    if (isFunds) {
      return '<article class="card">' + top + '<h3 class="cn">' + nm + '</h3>'
        + '<div class="cm"><div class="m"><dt>' + t('fundType') + '</dt><dd>' + (S.lang === 'ar' ? r[3] : (r[4] || r[3])) + '</dd></div>'
        + '<div class="m"><dt>' + t('nav') + '</dt><dd>' + (S.lang === 'ar' ? r[7] : (r[8] || r[7])) + '</dd></div></div>'
        + '<div class="cm" style="border-top:0;padding-top:0"><div class="m"><dt>' + t('perf') + '</dt><dd>' + (S.lang === 'ar' ? r[5] : (r[6] || r[5])) + '</dd></div></div>'
        + '<div class="cr" style="margin-top:8px"><span class="src" style="font-size:10px"><a href="' + r[9] + '" target="_blank" rel="noopener">' + t('source') + ' ↗</a></span>'
        + '<button class="cmp' + (S.cmp.has(idOf(r)) ? ' on' : '') + '" data-cmp="' + idOf(r) + '">' + (S.cmp.has(idOf(r)) ? t('inCompare') : t('compare')) + '</button></div>'
        + '</article>';
    }
    const rate = r[4] === null
      ? '<div class="rate" style="font-size:13px;color:#9CA3AF">' + t('noRate') + '</div>'
      : '<div><span class="rate num">' + fmtRate(r[4]) + '<span class="pct">%</span></span><div class="sub">' + (r[5] === 'variable' ? t('varRate') : t('annual')) + '</div></div>';
    return '<article class="card">' + top + '<h3 class="cn">' + nm + '</h3>'
      + '<div class="cr">' + rate + '<button class="cmp' + (S.cmp.has(idOf(r)) ? ' on' : '') + '" data-cmp="' + idOf(r) + '">' + (S.cmp.has(idOf(r)) ? t('inCompare') : t('compare')) + '</button></div>'
      + '<div class="cm">'
      + '<div class="m"><dt>' + t('term') + '</dt><dd>' + (S.lang === 'ar' ? r[6] : (r[7] || r[6])) + '</dd></div>'
      + '<div class="m"><dt>' + t('payout') + '</dt><dd>' + (S.lang === 'ar' ? r[8] : (r[9] || r[8])) + '</dd></div>'
      + '<div class="m"><dt>' + t('min') + '</dt><dd>' + (S.lang === 'ar' ? r[10] : (r[11] || r[10])) + '</dd></div>'
      + '</div></article>';
  }

  /* ---------- filter panel ---------- */
  function chip(label, on, act, val) {
    return '<button class="chip' + (on ? ' on' : '') + '" data-act="' + act + '" data-val="' + val + '">'
      + (on ? '<span class="tick">✓</span>' : '') + label + '</button>';
  }
  function panelHtml() {
    const cur = currencies().map(c => chip(c === 'ALL' ? t('allCur') : (CUR_NAME[c] ? CUR_NAME[c][S.lang] : c), S.cur === c, 'cur', c)).join('');
    const banksSorted = B.map((b, i) => i).sort((a, b) => bankName(a).localeCompare(bankName(b), 'ar'));
    const bankList = banksSorted.map(i => '<button class="bank-opt' + (S.banks.has(i) ? ' on' : '') + '" data-bank="' + i + '">'
      + '<span class="box">' + (S.banks.has(i) ? '✓' : '') + '</span>' + bankName(i) + '</button>').join('');
    const deal = ['all', 'conventional', 'islamic'].map(k => chip(t(k), S.deal === k, 'deal', k)).join('');
    return '<div class="pcols">'
      + '<div class="pcol"><h3>' + t('currency') + '</h3><div class="opts">' + cur + '</div>'
      + (isFunds ? '' : '<h3 style="margin-top:16px">' + t('deal') + '</h3><div class="opts">' + deal + '</div>') + '</div>'
      + '<div class="pcol pcol-bank">'
      + '<button type="button" class="psec-h" id="bankToggle" aria-expanded="' + (S.bankOpen ? 'true' : 'false') + '" aria-controls="bankBody">'
      + '<span class="psec-t">' + t('bank') + (S.banks.size ? ' <b class="psec-n">' + S.banks.size + '</b>' : '') + '</span>'
      + '<span class="psec-a" aria-hidden="true">' + (S.bankOpen ? '▴' : '▾') + '</span></button>'
      + '<div class="psec-b" id="bankBody"' + (S.bankOpen ? '' : ' hidden') + '><div class="bank-box">'
      + '<input class="bank-search" id="bankSearch" type="search" placeholder="' + t('searchBank') + '" autocomplete="off">'
      + '<div class="bank-list" id="bankList">' + bankList + '</div></div></div></div>'
      + '</div>'
      + '<div class="pfoot"><span class="hint"><b id="actCount" class="num">0</b> <span id="hint"></span></span>'
      + '<button class="apply" id="apply"><span>' + t('show') + '</span> <span id="applyCount" class="num">0</span> <span>' + t('results') + '</span></button></div>';
  }

  function pillsHtml() {
    const out = [];
    if (S.cur !== DEF_CUR) out.push({ k: 'cur', txt: S.cur === 'ALL' ? t('allCur') : (CUR_NAME[S.cur] ? CUR_NAME[S.cur][S.lang] : S.cur) });
    S.banks.forEach(i => out.push({ k: 'b' + i, txt: bankName(i) }));
    if (!isFunds && S.deal !== 'all') out.push({ k: 'deal', txt: t(S.deal) });
    return out.map(p => '<span class="pill">' + p.txt + '<button data-drop="' + p.k + '">✕</button></span>').join('');
  }

  function render() {
    const list = view();
    $('#resCount').textContent = list.length;
    $('#pills').innerHTML = pillsHtml();
    $('#badge').hidden = activeCount() === 0;
    $('#badge').textContent = activeCount();
    $('#clearAll').hidden = activeCount() === 0;
    const sub = $('#pageSub');
    if (sub) sub.innerHTML = countTxt(list.length) + '<span class="dot">·</span>' + (S.lang === 'ar' ? CFG.subAr : CFG.subEn);
    $('#thead').innerHTML = isFunds
      ? '<tr><th>' + t('product') + '</th><th>' + t('fundType') + '</th><th>' + t('perf') + '</th><th>' + t('nav') + '</th><th></th><th></th></tr>'
      : '<tr><th>' + t('product') + '</th><th class="r">' + t('rateCol') + '</th><th>' + t('term') + '</th><th>' + t('payout') + '</th><th>' + t('min') + '</th><th></th><th></th></tr>';
    $('#tbody').innerHTML = list.length ? list.map(rowHtml).join('')
      : '<tr><td colspan="7"><div class="empty" style="border:0;background:transparent">' + t('empty') + '</div></td></tr>';
    $('#cards').innerHTML = list.length ? list.map(cardHtml).join('') : '<div class="empty">' + t('empty') + '</div>';
    $('#panel').innerHTML = '<div class="panel-in">' + panelHtml() + '</div>';
    $('#actCount').textContent = activeCount();
    $('#actCount').hidden = activeCount() === 0;
    $('#applyCount').textContent = list.length;
    $('#hint').textContent = activeCount() ? activeCount() + ' ' + (activeCount() === 1 ? t('activeOne') : t('active')) : t('allShown') + ' · ' + (S.cur === 'ALL' ? t('allCur') : (CUR_NAME[S.cur] ? CUR_NAME[S.cur][S.lang] : S.cur));
    if (S.q) { const bs = $('#bankSearch'); if (bs) { bs.value = S.q; $$('#bankList .bank-opt').forEach(el => { el.style.display = el.textContent.indexOf(S.q) >= 0 ? '' : 'none'; }); } }
    $('#pageFoot').textContent = isFunds ? t('fundsFoot') : t('foot');
    $('#h1').textContent = S.lang === 'ar' ? CFG.titleAr : CFG.titleEn;
    const _n = view().length, _b = new Set(view().map(r => r[0])).size;
    const _cnt = S.lang === 'ar'
      ? ': ' + _n + ' ' + t('results') + ' في ' + _b + ' بنك'
      : ': ' + _n + ' ' + (_n === 1 ? t('results') : t('resultsMany')) + ' across ' + _b + ' banks';
    document.title = (S.lang === 'ar' ? CFG.titleAr : CFG.titleEn) + _cnt + ' | ' + t('brand');
    $$('[data-i18n]').forEach(el => { const k = el.dataset.i18n; if (I18N[S.lang][k]) el.textContent = I18N[S.lang][k]; });
    $$('.lang-btn').forEach(b => { b.textContent = S.lang === 'ar' ? 'EN' : 'ع'; });
    $$('.tab').forEach(a => { a.querySelector('.tl').textContent = S.lang === 'ar' ? a.dataset.ar : a.dataset.en; });
    renderTray();
  }

  /* ---------- compare tray ---------- */
  function cmpList() { return rows().filter(r => S.cmp.has(idOf(r))); }
  function renderTray() {
    let tray = document.getElementById('cmpTray');
    const n = S.cmp.size;
    document.body.classList.toggle('has-tray', n > 0);
    if (!n) { if (tray) tray.remove(); return; }
    if (!tray) { tray = document.createElement('div'); tray.id = 'cmpTray'; tray.className = 'cmp-tray'; document.body.appendChild(tray); }
    const items = cmpList();
    tray.innerHTML = '<div class="ct-in"><span class="ct-n"><b class="num">' + n + '</b> ' + t('inCompareShort') + '</span>'
      + '<div class="ct-chips">' + items.map(r => '<span class="ct-chip">' + nmOf(r) + '<button data-uncmp="' + idOf(r) + '" aria-label="' + t('close') + '">✕</button></span>').join('') + '</div>'
      + '<button class="ct-go" id="cmpOpen">' + t('showCompare') + '</button>'
      + '<button class="ct-clear" id="cmpClear">' + t('clearAll') + '</button></div>';
  }
  function openCmp() {
    const items = cmpList().slice(0, 4);
    if (items.length < 2) return;
    const m = document.createElement('div');
    m.id = 'cmpModal'; m.className = 'cmp-modal';
    const rateOf = r => r[4] === null ? t('noRate') : fmtRate(r[4]) + '% ' + (r[5] === 'variable' ? t('varRate') : t('annual'));
    const rowsHtml = isFunds
      ? [['fundType', r => (S.lang === 'ar' ? r[3] : (r[4] || r[3]))], ['perf', r => (S.lang === 'ar' ? r[5] : (r[6] || r[5]))],
         ['nav', r => (S.lang === 'ar' ? r[7] : (r[8] || r[7]))], ['source', r => '<a href="' + r[9] + '" target="_blank" rel="noopener">' + t('source') + ' ↗</a>']]
      : [['rateCol', rateOf], ['term', r => (S.lang === 'ar' ? r[6] : (r[7] || r[6]))], ['payout', r => (S.lang === 'ar' ? r[8] : (r[9] || r[8]))],
         ['min', r => (S.lang === 'ar' ? r[10] : (r[11] || r[10]))], ['kind', r => r[12] ? t('islamic') : t('conventional')],
         ['source', r => '<a href="' + r[14] + '" target="_blank" rel="noopener">' + t('source') + ' ↗</a>']];
    m.innerHTML = '<div class="cm-box" role="dialog" aria-modal="true" aria-label="' + t('cmpTitle') + '">'
      + '<div class="cm-h"><h2>' + t('cmpTitle') + '</h2><button class="cm-x" id="cmpClose" aria-label="' + t('close') + '">✕</button></div>'
      + '<div class="cm-body"><table class="cm-t"><thead><tr><th></th>'
      + items.map(r => '<th><div class="cm-n">' + nmOf(r) + '</div><div class="cm-b">' + bankName(r[0]) + '</div></th>').join('')
      + '</tr></thead><tbody>'
      + rowsHtml.map(([k, f]) => '<tr><th>' + t(k) + '</th>' + items.map(r => '<td>' + f(r) + '</td>').join('') + '</tr>').join('')
      + '</tbody></table></div></div>';
    document.body.appendChild(m);
    m.addEventListener('click', e => { if (e.target === m || e.target.id === 'cmpClose') m.remove(); });
  }

  /* ---------- events ---------- */
  function openP() { $('#panel').classList.add('open'); $('#toggleFilter').setAttribute('aria-expanded', 'true'); }
  function closeP() { $('#panel').classList.remove('open'); $('#toggleFilter').setAttribute('aria-expanded', 'false'); }
  function resetAll() { S.cur = DEF_CUR; S.banks = new Set(); S.deal = 'all'; }

  document.addEventListener('click', e => {
    if (e.target.closest('#bankToggle')) { S.bankOpen = !S.bankOpen; render(); return; }
    const b = e.target.closest('[data-act]');
    if (b) {
      const a = b.dataset.act, v = b.dataset.val;
      if (a === 'cur') S.cur = v;
      else if (a === 'deal') S.deal = v;
      render(); return;
    }
    const bk = e.target.closest('[data-bank]');
    if (bk) {
      const i = Number(bk.dataset.bank);
      S.banks.has(i) ? S.banks.delete(i) : S.banks.add(i);
      render(); return;
    }
    const dp = e.target.closest('[data-drop]');
    if (dp) {
      const k = dp.dataset.drop;
      if (k === 'cur') S.cur = DEF_CUR;
      else if (k === 'deal') S.deal = 'all';
      else if (k[0] === 'b') S.banks.delete(Number(k.slice(1)));
      render(); return;
    }
    const cm = e.target.closest('[data-cmp]');
    if (cm) {
      const k = cm.dataset.cmp;
      if (S.cmp.has(k)) S.cmp.delete(k); else S.cmp.add(k);
      render(); return;
    }
    const un = e.target.closest('[data-uncmp]');
    if (un) { S.cmp.delete(un.dataset.uncmp); render(); return; }
    if (e.target.closest('#cmpClear')) { S.cmp.clear(); render(); return; }
    if (e.target.closest('#cmpOpen')) { openCmp(); return; }
    const ap = e.target.closest('#apply');
    if (ap) { closeP(); return; }
    const ca = e.target.closest('#clearAll');
    if (ca) { resetAll(); render(); return; }
  });

  document.addEventListener('input', e => {
    if (e.target.id !== 'bankSearch') return;
    const q = e.target.value.trim();
    S.q = q;
    $$('#bankList .bank-opt').forEach(el => {
      el.style.display = !q || el.textContent.indexOf(q) >= 0 ? '' : 'none';
    });
  });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const m = document.getElementById('cmpModal');
    if (m) { m.remove(); return; }
    closeP();
  });

  window.addEventListener('DOMContentLoaded', () => {
    $('#toggleFilter').addEventListener('click', () => $('#panel').classList.contains('open') ? closeP() : openP());
    $('.lang-btn').addEventListener('click', () => { S.lang = S.lang === 'ar' ? 'en' : 'ar'; document.documentElement.lang = S.lang; document.documentElement.dir = I18N[S.lang] === I18N.ar ? 'rtl' : 'ltr'; render(); });
    render();
    if (location.hash.indexOf('panel') >= 0) openP();
  });
})();
