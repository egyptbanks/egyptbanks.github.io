/* Direction ج on the bank pages: the same filter bar, panel, badge and clear-all as the category pages
   (/assets/cat-filter.css), driving the static tables the build already writes.
   22 Dec 2026 (Mohamed, via main): the bank pages carried their own small panel; this replaces it with the
   category pages' control - dropdown on a desktop, sheet from the bottom on a phone - and keeps the page
   working with JS off. Filters: currency, product type, style (conventional / Islamic). */
(function () {
  var host = document.getElementById('bank-filter-host');
  if (!host) return;
  var isEN = (document.documentElement.lang || 'ar').toLowerCase().indexOf('en') === 0;
  var T = isEN ? {
    filter: 'Filter', all: 'All', clear: 'Clear all', show: 'Show', results: 'results', result: 'result',
    currency: 'Currency', type: 'Product type', style: 'Style', conv: 'Conventional', isl: 'Islamic',
    none: 'No products match these filters.', active: 'active filters', activeOne: 'active filter',
    allCur: 'All currencies'
  } : {
    filter: 'تصفية', all: 'الكل', clear: 'مسح الكل', show: 'عرض', results: 'نتيجة', result: 'نتيجة',
    currency: 'العملة', type: 'نوع الوعاء', style: 'النمط', conv: 'نمطي', isl: 'إسلامي',
    none: 'لا توجد منتجات مطابقة للفلاتر المختارة.', active: 'فلاتر نشطة', activeOne: 'فلتر نشط',
    allCur: 'كل العملات'
  };
  var CUR = { EGP: ['جنيه', 'EGP'], USD: ['دولار', 'USD'], EUR: ['يورو', 'EUR'], GBP: ['إسترليني', 'GBP'],
    AED: ['درهم', 'AED'], SAR: ['ريال', 'SAR'], QAR: ['ريال قطري', 'QAR'], AUD: ['دولار أسترالي', 'AUD'],
    FX: ['عملات أجنبية', 'Foreign currency'] };
  var CAT = { accounts: ['حسابات', 'Accounts'], certificates: ['شهادات', 'Certificates'],
    deposits: ['ودائع', 'Deposits'], funds: ['صناديق', 'Funds'] };
  var CUR_ORDER = ['EGP', 'USD', 'EUR', 'GBP', 'AED', 'SAR', 'QAR', 'AUD', 'FX'];
  var CAT_ORDER = ['accounts', 'certificates', 'deposits', 'funds'];
  function lab(map, k) { var v = map[k]; return v ? (isEN ? v[1] : v[0]) : k; }

  var tables = [].slice.call(document.querySelectorAll('main table.rs'));
  if (!tables.length) return;
  // Only the product rows: a table's header row and the segments table are not products, and hiding a header
  // row would break the table under a filter. This is also why the page can say 53 products while these tables
  // hold 58 rows.
  var rows = [];
  tables.forEach(function (t) {
    [].forEach.call(t.tBodies[0].rows, function (r) {
      if (r.hasAttribute('data-cur')) rows.push(r);
    });
  });

  // the groups the page actually has
  var curs = {}, cats = {}, modes = {};
  rows.forEach(function (r) {
    var c = (r.getAttribute('data-cur') || 'EGP').toUpperCase(); curs[c] = (curs[c] || 0) + 1;
    var k = r.getAttribute('data-cat'); if (k) cats[k] = (cats[k] || 0) + 1;
    var m = r.getAttribute('data-isl'); if (m !== null) modes[m] = (modes[m] || 0) + 1;
  });
  var curList = CUR_ORDER.filter(function (c) { return curs[c]; });
  var catList = CAT_ORDER.filter(function (c) { return cats[c]; });
  var groups = [];
  if (curList.length > 1) groups.push({ key: 'cur', title: T.currency, all: T.allCur, opts: curList.map(function (c) { return [c, lab(CUR, c)]; }) });
  if (catList.length > 1) groups.push({ key: 'cat', title: T.type, all: T.all, opts: catList.map(function (c) { return [c, lab(CAT, c)]; }) });
  if (Object.keys(modes).length > 1) groups.push({ key: 'mode', title: T.style, all: T.all, opts: [['0', T.conv], ['1', T.isl]] });
  if (!groups.length) return;

  var state = { cur: 'all', cat: 'all', mode: 'all' };

  // ---- toolbar ----
  var bar = document.createElement('div');
  bar.className = 'cf-bar';
  bar.innerHTML =
    '<button type="button" class="cf-btn" id="bfToggle" aria-expanded="false" aria-controls="bfPanel">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 6h16M7 12h10M10 18h4"/></svg>' +
      '<span>' + T.filter + '</span><span class="cf-badge" id="bfBadge" hidden>0</span></button>' +
    '<div class="cf-pills" id="bfPills"></div>' +
    '<button type="button" class="cf-clear" id="bfClear" hidden>' + T.clear + '</button>';
  host.parentNode.insertBefore(bar, host.nextSibling);

  // ---- panel ----
  var panel = document.createElement('div');
  panel.className = 'cf-panel';
  panel.id = 'bfPanel';
  panel.innerHTML = '<div class="cf-panel-in"><div class="cf-cols">' +
    groups.map(function (g) {
      return '<div class="cf-col"><h3>' + g.title + '</h3><div class="cf-opts">' +
        '<button type="button" class="cf-chip on" data-bf-g="' + g.key + '" data-bf-v="all"><span class="cf-tick">✓</span>' + g.all + '</button>' +
        g.opts.map(function (o) { return '<button type="button" class="cf-chip" data-bf-g="' + g.key + '" data-bf-v="' + o[0] + '">' + o[1] + '</button>'; }).join('') +
        '</div></div>';
    }).join('') +
    '</div><div class="cf-foot"><span class="cf-hint" id="bfHint"></span>' +
      '<button type="button" class="cf-apply" id="bfApply"><span>' + T.show + '</span> <b id="bfApplyN">0</b> <span>' + T.results + '</span></button>' +
    '</div></div>';
  bar.parentNode.insertBefore(panel, bar.nextSibling);

  var empty = document.createElement('div');
  empty.className = 'cf-empty';
  empty.textContent = T.none;
  panel.parentNode.insertBefore(empty, panel.nextSibling);

  var $ = function (id) { return document.getElementById(id); };
  var countEl = document.getElementById('bank-count');
  var tpl = countEl ? (countEl.getAttribute('data-tpl') || '{n}') : null;

  function activeCount() { return (state.cur !== 'all' ? 1 : 0) + (state.cat !== 'all' ? 1 : 0) + (state.mode !== 'all' ? 1 : 0); }
  function match(r) {
    if (state.cur !== 'all' && (r.getAttribute('data-cur') || 'EGP').toUpperCase() !== state.cur) return false;
    if (state.cat !== 'all' && r.getAttribute('data-cat') !== state.cat) return false;
    if (state.mode !== 'all' && r.getAttribute('data-isl') !== state.mode) return false;
    return true;
  }
  function render() {
    var shown = 0;
    rows.forEach(function (r) {
      var ok = match(r);
      r.style.display = ok ? '' : 'none';
      r.classList.toggle('cf-off', !ok);
      if (ok) shown++;
    });
    // a card or a heading left with nothing in it disappears, exactly as before
    [].slice.call(document.querySelectorAll('.card')).forEach(function (cd) {
      if (!cd.querySelector('table.rs')) return;
      var vis = 0;
      [].forEach.call(cd.querySelectorAll('table.rs tbody tr'), function (r) { if (r.style.display !== 'none') vis++; });
      cd.style.display = vis ? '' : 'none';
      var h = cd.previousElementSibling;
      if (h && h.tagName === 'H3') h.style.display = vis ? '' : 'none';
    });
    [].slice.call(document.querySelectorAll('h2.grp')).forEach(function (h) {
      var any = false, el = h.nextElementSibling;
      while (el && el.tagName !== 'H2') {
        if (el.classList && el.classList.contains('card') && el.style.display !== 'none') any = true;
        el = el.nextElementSibling;
      }
      h.style.display = any ? '' : 'none';
    });
    if (countEl && tpl) countEl.textContent = tpl.replace('{n}', shown);
    $('bfApplyN').textContent = shown;
    empty.classList.toggle('on', shown === 0);
    var n = activeCount();
    $('bfBadge').hidden = n === 0;
    $('bfBadge').textContent = n;
    $('bfClear').hidden = n === 0;
    var pills = [];
    groups.forEach(function (g) {
      var v = state[g.key];
      if (v === 'all') return;
      var label = v;
      g.opts.forEach(function (o) { if (o[0] === v) label = o[1]; });
      pills.push('<span class="cf-pill">' + label + '<button type="button" data-bf-drop="' + g.key + '">✕</button></span>');
    });
    $('bfPills').innerHTML = pills.join('');
    $('bfHint').textContent = n ? n + ' ' + (n === 1 ? T.activeOne : T.active) : T.filter;
    [].forEach.call(panel.querySelectorAll('[data-bf-g]'), function (b) {
      var on = b.getAttribute('data-bf-v') === state[b.getAttribute('data-bf-g')];
      b.classList.toggle('on', on);
      var tick = b.querySelector('.cf-tick');
      if (on && !tick) b.insertAdjacentHTML('afterbegin', '<span class="cf-tick">✓</span>');
      else if (!on && tick) tick.remove();
    });
  }

  $('bfToggle').addEventListener('click', function () {
    var open = panel.classList.toggle('open');
    this.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  $('bfApply').addEventListener('click', function () {
    panel.classList.remove('open');
    $('bfToggle').setAttribute('aria-expanded', 'false');
  });
  $('bfClear').addEventListener('click', function () {
    state = { cur: 'all', cat: 'all', mode: 'all' }; render();
  });
  panel.addEventListener('click', function (e) {
    var c = e.target.closest('[data-bf-g]');
    if (c) { state[c.getAttribute('data-bf-g')] = c.getAttribute('data-bf-v'); render(); }
  });
  bar.addEventListener('click', function (e) {
    var d = e.target.closest('[data-bf-drop]');
    if (d) { state[d.getAttribute('data-bf-drop')] = 'all'; render(); }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { panel.classList.remove('open'); $('bfToggle').setAttribute('aria-expanded', 'false'); }
  });

  render();
})();
