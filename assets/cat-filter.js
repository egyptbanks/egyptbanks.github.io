/* Direction ج: filter bar + inline panel for the category pages.
   Works on the static table the build already writes, so the page keeps working with JS off.
   Filters: bank (multi-select with search) and deal type (conventional / Islamic). */
(function () {
  var table = document.querySelector('main table.list');
  if (!table || !table.tBodies[0]) return;
  var isEN = (document.documentElement.lang || 'ar').toLowerCase().indexOf('en') === 0;
  var T = isEN ? {
    filter: 'Filter', bank: 'Bank', deal: 'Type', all: 'All', conv: 'Conventional', isl: 'Islamic',
    show: 'Show', results: 'results', result: 'result', clear: 'Clear all', search: 'Search bank name',
    active: 'active filters', activeOne: 'active filter', none: 'No products match these filters.',
    banks: 'All banks', currency: 'Currency', allCur: 'All currencies'
  } : {
    filter: 'تصفية', bank: 'البنك', deal: 'نوع المعاملة', all: 'الكل', conv: 'نمطي', isl: 'إسلامي',
    show: 'عرض', results: 'نتيجة', result: 'نتيجة', clear: 'مسح الكل', search: 'اكتب اسم البنك',
    active: 'فلاتر نشطة', activeOne: 'فلتر نشط', none: 'لا توجد منتجات مطابقة للفلاتر المختارة.',
    banks: 'كل البنوك', currency: 'العملة', allCur: 'كل العملات'
  };

  var rows = [].slice.call(table.tBodies[0].rows);
  var banks = {};      // id -> name
  var order = [];
  var curs = {};       // currency code -> how many rows
  var curOrder = [];
  rows.forEach(function (tr) {
    // the bank link is the one that ends at the bank page itself (/banks/<id>/), not a product page
    var a = null, id = null;
    [].forEach.call(tr.querySelectorAll('a[href*="/banks/"]'), function (x) {
      var m = (x.getAttribute('href') || '').match(/\/banks\/([^\/]+)\/?$/);
      if (m) { a = x; id = m[1]; }
    });
    if (!a) return;
    tr.setAttribute('data-cf-bank', id);
    if (!banks[id]) { banks[id] = a.textContent.trim(); order.push(id); }
    var _c = (tr.getAttribute('data-cf-cur') || 'EGP').toUpperCase();
    if (!curs[_c]) { curs[_c] = 0; curOrder.push(_c); }
    curs[_c]++;
    if (!tr.hasAttribute('data-cf-deal')) {
      var txt = tr.textContent || '';
      tr.setAttribute('data-cf-deal', /إسلامي|Islamic/i.test(txt) ? 'islamic' : 'conventional');
    }
  });
  order.sort(function (x, y) { return banks[x].localeCompare(banks[y], isEN ? 'en' : 'ar'); });
  // Egyptian pounds first, then the other currencies by how many products each one has
  curOrder.sort(function (x, y) {
    if (x === 'EGP') return -1;
    if (y === 'EGP') return 1;
    return curs[y] - curs[x];
  });
  var CUR_AR = { EGP: 'جنيه مصري', USD: 'دولار', EUR: 'يورو', GBP: 'إسترليني', SAR: 'ريال سعودي',
    AED: 'درهم', AUD: 'دولار أسترالي', QAR: 'ريال قطري' };
  function curName(c) { return isEN ? c : (CUR_AR[c] || c); }

  var state = { banks: {}, deal: 'all', cur: 'all' };

  // ---- toolbar ----
  var bar = document.createElement('div');
  bar.className = 'cf-bar';
  bar.innerHTML =
    '<button type="button" class="cf-btn" id="cfToggle" aria-expanded="false" aria-controls="cfPanel">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 6h16M7 12h10M10 18h4"/></svg>' +
      '<span>' + T.filter + '</span><span class="cf-badge" id="cfBadge" hidden>0</span></button>' +
    '<div class="cf-pills" id="cfPills"></div>' +
    '<button type="button" class="cf-clear" id="cfClear" hidden>' + T.clear + '</button>' +
    '<div class="cf-res"><b id="cfCount">0</b> <span>' + T.results + '</span></div>';

  var card = table.closest('.card') || table;
  card.parentNode.insertBefore(bar, card);
  card.classList.add('cf-on');

  // ---- panel ----
  var panel = document.createElement('div');
  panel.className = 'cf-panel';
  panel.id = 'cfPanel';
  panel.innerHTML =
    '<div class="cf-panel-in"><div class="cf-cols">' +
      (curOrder.length > 1 ? '<div class="cf-col"><h3>' + T.currency + '</h3><div class="cf-opts">' +
        '<button type="button" class="cf-chip on" data-cf-cur="all"><span class="cf-tick">✓</span>' + T.allCur + '</button>' +
        curOrder.map(function (c) { return '<button type="button" class="cf-chip" data-cf-cur="' + c + '">' + curName(c) + '</button>'; }).join('') +
        '</div></div>' : '') +
      '<div class="cf-col"><h3>' + T.deal + '</h3><div class="cf-opts">' +
        '<button type="button" class="cf-chip on" data-cf-deal="all"><span class="cf-tick">✓</span>' + T.all + '</button>' +
        '<button type="button" class="cf-chip" data-cf-deal="conventional">' + T.conv + '</button>' +
        '<button type="button" class="cf-chip" data-cf-deal="islamic">' + T.isl + '</button>' +
      '</div></div>' +
      '<div class="cf-col">' +
        '<button type="button" class="cf-sec" id="cfBankHead" aria-expanded="false" aria-controls="cfBankBody">' +
          '<span class="cf-sec-t">' + T.bank + '<b class="cf-sec-n" id="cfBankN" hidden>0</b></span>' +
          '<span class="cf-sec-a" aria-hidden="true">▾</span></button>' +
        '<div class="cf-sec-b" id="cfBankBody" hidden><div class="cf-bank-box">' +
        '<input class="cf-bank-search" id="cfSearch" type="search" placeholder="' + T.search + '" autocomplete="off">' +
        '<div class="cf-bank-list" id="cfBankList">' +
          order.map(function (id) {
            return '<button type="button" class="cf-bank" data-cf-b="' + id + '"><span class="cf-box"></span>' + banks[id] + '</button>';
          }).join('') +
        '</div></div></div></div>' +
    '</div><div class="cf-foot"><span class="cf-hint" id="cfHint"></span>' +
      '<button type="button" class="cf-apply" id="cfApply"><span>' + T.show + '</span> <b id="cfApplyN">0</b> <span>' + T.results + '</span></button>' +
    '</div></div>';
  card.parentNode.insertBefore(panel, card);

  var empty = document.createElement('div');
  empty.className = 'cf-empty';
  empty.textContent = T.none;
  card.parentNode.insertBefore(empty, panel.nextSibling);

  var $ = function (id) { return document.getElementById(id); };

  function activeCount() { return Object.keys(state.banks).length + (state.deal !== 'all' ? 1 : 0) + (state.cur !== 'all' ? 1 : 0); }
  function match(tr) {
    if (state.cur !== 'all' && (tr.getAttribute('data-cf-cur') || 'EGP').toUpperCase() !== state.cur) return false;
    if (state.deal !== 'all' && tr.getAttribute('data-cf-deal') !== state.deal) return false;
    var ks = Object.keys(state.banks);
    if (ks.length && !state.banks[tr.getAttribute('data-cf-bank')]) return false;
    return true;
  }
  function render() {
    var shown = 0;
    rows.forEach(function (tr) {
      var ok = match(tr);
      tr.classList.toggle('cf-off', !ok);
      if (ok) shown++;
    });
    $('cfCount').textContent = shown;
    $('cfApplyN').textContent = shown;
    empty.classList.toggle('on', shown === 0);
    card.style.display = shown === 0 ? 'none' : '';
    var n = activeCount();
    $('cfBadge').hidden = n === 0;
    $('cfBadge').textContent = n;
    $('cfClear').hidden = n === 0;
    var pills = [];
    Object.keys(state.banks).forEach(function (id) {
      pills.push('<span class="cf-pill">' + banks[id] + '<button type="button" data-cf-drop="' + id + '">✕</button></span>');
    });
    if (state.deal !== 'all') {
      pills.push('<span class="cf-pill">' + (state.deal === 'islamic' ? T.isl : T.conv) +
        '<button type="button" data-cf-drop="deal">✕</button></span>');
    }
    if (state.cur !== 'all') {
      pills.push('<span class="cf-pill">' + curName(state.cur) +
        '<button type="button" data-cf-drop="cur">✕</button></span>');
    }
    $('cfPills').innerHTML = pills.join('');
    $('cfHint').textContent = n ? n + ' ' + (n === 1 ? T.activeOne : T.active) : T.banks;
    var nb = Object.keys(state.banks).length;
    var nEl = document.getElementById('cfBankN');
    if (nEl) { nEl.hidden = nb === 0; nEl.textContent = nb; }
    [].forEach.call(panel.querySelectorAll('[data-cf-deal]'), function (b) {
      var on = b.getAttribute('data-cf-deal') === state.deal;
      b.classList.toggle('on', on);
      var tick = b.querySelector('.cf-tick');
      if (on && !tick) { b.insertAdjacentHTML('afterbegin', '<span class="cf-tick">✓</span>'); }
      else if (!on && tick) { tick.remove(); }
    });
    [].forEach.call(panel.querySelectorAll('[data-cf-cur]'), function (b) {
      var on = b.getAttribute('data-cf-cur') === state.cur;
      b.classList.toggle('on', on);
      var tick = b.querySelector('.cf-tick');
      if (on && !tick) b.insertAdjacentHTML('afterbegin', '<span class="cf-tick">✓</span>');
      else if (!on && tick) tick.remove();
    });
    [].forEach.call(panel.querySelectorAll('[data-cf-b]'), function (b) {
      var on = !!state.banks[b.getAttribute('data-cf-b')];
      b.classList.toggle('on', on);
      b.querySelector('.cf-box').textContent = on ? '✓' : '';
    });
    document.dispatchEvent(new CustomEvent('cf:render'));
  }

  $('cfToggle').addEventListener('click', function () {
    var open = panel.classList.toggle('open');
    this.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  $('cfApply').addEventListener('click', function () {
    panel.classList.remove('open');
    $('cfToggle').setAttribute('aria-expanded', 'false');
  });
  $('cfClear').addEventListener('click', function () {
    state.banks = {}; state.deal = 'all'; state.cur = 'all'; render();
  });
  panel.addEventListener('click', function (e) {
    var h = e.target.closest('#cfBankHead');
    if (h) {
      var body = document.getElementById('cfBankBody');
      var willOpen = body.hidden;
      body.hidden = !willOpen;
      h.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
      h.querySelector('.cf-sec-a').textContent = willOpen ? '▴' : '▾';
      return;
    }
    var cu = e.target.closest('[data-cf-cur]');
    if (cu) { state.cur = cu.getAttribute('data-cf-cur'); render(); return; }
    var d = e.target.closest('[data-cf-deal]');
    if (d) { state.deal = d.getAttribute('data-cf-deal'); render(); return; }
    var b = e.target.closest('[data-cf-b]');
    if (b) {
      var id = b.getAttribute('data-cf-b');
      if (state.banks[id]) delete state.banks[id]; else state.banks[id] = 1;
      render();
    }
  });
  bar.addEventListener('click', function (e) {
    var d = e.target.closest('[data-cf-drop]');
    if (!d) return;
    var k = d.getAttribute('data-cf-drop');
    if (k === 'deal') state.deal = 'all';
    else if (k === 'cur') state.cur = 'all';
    else delete state.banks[k];
    render();
  });
  $('cfSearch').addEventListener('input', function () {
    var q = this.value.trim();
    [].forEach.call(panel.querySelectorAll('[data-cf-cur]'), function (b) {
      var on = b.getAttribute('data-cf-cur') === state.cur;
      b.classList.toggle('on', on);
      var tick = b.querySelector('.cf-tick');
      if (on && !tick) b.insertAdjacentHTML('afterbegin', '<span class="cf-tick">✓</span>');
      else if (!on && tick) tick.remove();
    });
    [].forEach.call(panel.querySelectorAll('[data-cf-b]'), function (b) {
      b.style.display = (!q || b.textContent.indexOf(q) >= 0) ? '' : 'none';
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { panel.classList.remove('open'); $('cfToggle').setAttribute('aria-expanded', 'false'); }
  });
  document.addEventListener('cf:render', function () {});
  render();
})();

/* Design ج, part 2: mobile cards and the compare tray.
   Built from the same server-rendered table, so the page keeps every product, link and figure with JS off. */
(function () {
  var table = document.querySelector('main table.list');
  if (!table || !table.tBodies[0]) return;
  var rows = [].slice.call(table.tBodies[0].rows);
  if (!rows.length) return;
  var isEN = (document.documentElement.lang || 'ar').toLowerCase().indexOf('en') === 0;
  var T = isEN ? {
    compare: 'Compare', picked: 'selected', clear: 'Clear', close: 'Close',
    pick: 'Pick up to 3 products to compare', max: 'You can compare 3 products'
  } : {
    compare: 'قارن', picked: 'مختار', clear: 'مسح', close: 'إغلاق',
    pick: 'اختر حتى 3 منتجات للمقارنة', max: 'المقارنة بين 3 منتجات كحد أقصى'
  };
  var wrap = table.closest('.card') || table;
  var isFunds = (table.getAttribute('data-cf-kind') || '') === 'funds';
  var MAX = 3, picked = [];

  var box = document.createElement('div');
  box.className = 'cf-cards';
  wrap.parentNode.insertBefore(box, wrap.nextSibling);
  wrap.classList.add('cf-hide-mobile');

  function cellText(tr, i) { return tr.cells[i] ? tr.cells[i].innerHTML : ''; }
  function label(tr, i) { return tr.cells[i] ? (tr.cells[i].getAttribute('data-l') || '') : ''; }

  rows.forEach(function (tr, i) {
    var a = tr.cells[0] ? tr.cells[0].querySelector('a') : null;
    var img = tr.cells[1] ? tr.cells[1].querySelector('img') : null;
    var bankA = tr.cells[1] ? tr.cells[1].querySelector('a') : null;
    var card = document.createElement('article');
    card.className = 'cf-card';
    card.setAttribute('data-cf-i', i);
    card.innerHTML =
      '<div class="cfc-top">' +
        (img ? '<img class="cf-logo" src="' + img.getAttribute('src') + '" alt="" width="30" height="15" loading="lazy">' : '') +
        '<span class="cfc-bank">' + (bankA ? bankA.textContent : '') + '</span>' +
        (tr.getAttribute('data-cf-deal') === 'islamic' ? '<span class="cfc-isl">' + (isEN ? 'Islamic' : 'إسلامي') + '</span>' : '') +
      '</div>' +
      '<a class="cfc-name" href="' + (a ? a.getAttribute('href') : '#') + '">' + (a ? a.textContent : '') + '</a>' +
      (isFunds
        ? '<div class="cfc-meta cfc-meta-top">' +
            [2, 3, 4].map(function (i) {
              return '<div><dt>' + label(tr, i) + '</dt><dd>' + cellText(tr, i) + '</dd></div>';
            }).join('') + '</div>'
        : '<div class="cfc-rate' + (tr.cells[2] && tr.cells[2].children.length > 1 ? ' cfc-tiers' : '') + '">' +
            cellText(tr, 2) + '</div>' +
          '<div class="cfc-meta">' +
            '<div><dt>' + label(tr, 3) + '</dt><dd>' + cellText(tr, 3) + '</dd></div>' +
            '<div><dt>' + label(tr, 4) + '</dt><dd>' + cellText(tr, 4) + '</dd></div>' +
          '</div>') +
      '<button type="button" class="cf-cmp" aria-pressed="false">' + T.compare + '</button>';
    box.appendChild(card);
  });

  var tray = document.createElement('div');
  tray.className = 'cf-tray';
  tray.hidden = true;
  tray.innerHTML =
    '<div class="cft-in"><div class="cft-chips" id="cftChips"></div>' +
      '<div class="cft-actions"><button type="button" class="cft-clear" id="cftClear">' + T.clear + '</button>' +
      '<button type="button" class="cft-go" id="cftGo">' + T.compare + ' <b id="cftN">0</b></button></div></div>';
  document.body.appendChild(tray);

  function findButtons(i) {
    return [].slice.call(document.querySelectorAll('[data-cf-i="' + i + '"] .cf-cmp'))
      .concat([].slice.call(rows[i].querySelectorAll('.cf-cmp')));
  }
  function sync() {
    document.body.classList.toggle('has-tray', picked.length > 0);
    tray.hidden = picked.length === 0;
    document.getElementById('cftN').textContent = picked.length;
    document.getElementById('cftChips').innerHTML = picked.map(function (i) {
      var a = rows[i].cells[0].querySelector('a');
      return '<span class="cft-chip">' + (a ? a.textContent : '') +
        '<button type="button" data-cft-drop="' + i + '" aria-label="' + T.clear + '">✕</button></span>';
    }).join('');
    rows.forEach(function (tr, i) {
      var on = picked.indexOf(i) >= 0;
      findButtons(i).forEach(function (b) {
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    });
  }
  function toggle(i) {
    var at = picked.indexOf(i);
    if (at >= 0) picked.splice(at, 1);
    else if (picked.length >= MAX) { flash(); return; }
    else picked.push(i);
    sync();
  }
  var flashTimer = null;
  function flash() {
    tray.classList.add('cft-warn');
    if (flashTimer) clearTimeout(flashTimer);
    flashTimer = setTimeout(function () { tray.classList.remove('cft-warn'); }, 900);
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest('.cf-cmp');
    if (b) {
      var host = b.closest('[data-cf-i]');
      var i = host ? +host.getAttribute('data-cf-i') : rows.indexOf(b.closest('tr'));
      if (i >= 0) { toggle(i); e.preventDefault(); }
      return;
    }
    var d = e.target.closest('[data-cft-drop]');
    if (d) { toggle(+d.getAttribute('data-cft-drop')); return; }
  });
  document.getElementById('cftClear').addEventListener('click', function () { picked = []; sync(); });

  function openModal() {
    var cols = [2, 3, 4];  /* same three indices on both kinds of page */
    var m = document.createElement('div');
    m.className = 'cf-modal';
    var head = '<tr><th></th>' + picked.map(function (i) {
      var a = rows[i].cells[0].querySelector('a');
      return '<th>' + (a ? a.textContent : '') + '</th>';
    }).join('') + '</tr>';
    var bodyRows = cols.map(function (c) {
      return '<tr><th>' + label(rows[picked[0]], c) + '</th>' + picked.map(function (i) {
        return '<td>' + cellText(rows[i], c) + '</td>';
      }).join('') + '</tr>';
    }).join('');
    var banks = '<tr><th>' + (isEN ? 'Bank' : 'البنك') + '</th>' + picked.map(function (i) {
      var b = rows[i].cells[1].querySelector('a');
      return '<td>' + (b ? b.textContent : '') + '</td>';
    }).join('') + '</tr>';
    m.innerHTML = '<div class="cfm-box" role="dialog" aria-modal="true">' +
      '<div class="cfm-h"><b>' + T.compare + '</b><button type="button" class="cfm-x" aria-label="' + T.close + '">✕</button></div>' +
      '<div class="cfm-body"><table class="cfm-t"><thead>' + head + '</thead><tbody>' + banks + bodyRows + '</tbody></table></div></div>';
    document.body.appendChild(m);
    m.addEventListener('click', function (e) {
      if (e.target === m || e.target.closest('.cfm-x')) m.remove();
    });
    document.addEventListener('keydown', function esc(e) {
      if (e.key === 'Escape') { m.remove(); document.removeEventListener('keydown', esc); }
    });
  }
  document.getElementById('cftGo').addEventListener('click', function () {
    if (picked.length < 2) { flash(); return; }
    openModal();
  });

  document.addEventListener('cf:render', function () {
    [].forEach.call(box.children, function (c) {
      var tr = rows[+c.getAttribute('data-cf-i')];
      c.classList.toggle('cf-off', !!tr && tr.classList.contains('cf-off'));
    });
  });
  sync();
})();
