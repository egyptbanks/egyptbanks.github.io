/*! qa-boot.js — 19 Dec 2026 (Mohamed, via main): «اسأل الموقع» now opens on every page, not only the home page.
 *
 *  qa.js answers from the global KNOWLEDGE_BASE, and only the home page builds it (it fetches the site's own
 *  data files and merges them). A bank page or a product page is static HTML and has no such global, so the
 *  widget there had nothing to read. This file fetches the same two files the home page starts from and
 *  builds the same shape the home page builds, then the widget loads qa.js. It adds no data of its own and
 *  changes no answer: it is the home page's own source, loaded where the home page is not.
 *
 *  Idempotent: when KNOWLEDGE_BASE already carries products (the home page, or a second tap) it does nothing.
 *  It exposes its promise as window.__qaBoot so the loader can wait for the data before opening the panel.
 */
(function () {
  var ready = function () { return Promise.resolve(); };
  try {
    if (typeof KNOWLEDGE_BASE !== "undefined" && KNOWLEDGE_BASE && KNOWLEDGE_BASE.products && KNOWLEDGE_BASE.products.length) {
      window.__qaBoot = ready();
      return;
    }
  } catch (e) {}
  if (typeof fetch !== "function" || typeof Promise !== "function") { window.__qaBoot = ready(); return; }
  var get = function (u) {
    return fetch(u, { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; });
  };
  window.__qaBoot = Promise.all([get("/data/knowledge_base.json"), get("/data/egp_extra.json")])
    .then(function (a) {
      var kb = a[0], ex = a[1];
      if (!kb || !kb.products) return;
      if (ex) {
        if (ex.products && ex.products.length) {
          var ids = {};
          ex.products.forEach(function (p) { ids[p.id] = 1; });
          kb.products = kb.products.filter(function (p) { return !ids[p.id]; }).concat(ex.products);
        }
        if (ex.funds && ex.funds.length) kb.funds = (kb.funds || []).concat(ex.funds);
        if (ex.banks) Object.keys(ex.banks).forEach(function (b) {
          if (kb.banks && kb.banks[b]) Object.assign(kb.banks[b], ex.banks[b]);
          else { kb.banks = kb.banks || {}; kb.banks[b] = ex.banks[b]; }
        });
      }
      kb.products = kb.products || [];
      kb.funds = kb.funds || [];
      kb.banks = kb.banks || {};
      try { window.KNOWLEDGE_BASE = kb; } catch (e) {}
    })
    .catch(function () {});
})();
