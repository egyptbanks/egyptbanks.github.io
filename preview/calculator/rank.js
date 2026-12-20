/* حاسبة العائد — the ranking rule, in one place.
   20 Dec 2026: the page and the build-time check both use this file, so the figure a visitor sees and the
   figure the check reads can never come from two different rules.

   resolve(product, amount, months, category) returns one of:
     { skip: true }                      not in this list (an account, or another product type)
     { reason: "<why>" }                 out of the ranking, with the reason shown under it
     { row: {...} }                      a ranked row: total = the money expected over the term

   Nothing is estimated. A product whose published rate cannot be resolved for this amount and term is out,
   with the reason. The rate always comes from engine.js (the site's own calculation code). */
(function (root) {
  "use strict";

  function make(CALC) {

    function resolve(p, A, M, cat) {
      if (p.category === "accounts") return { skip: true };
      if (cat && cat !== "all" && p.category !== cat) return { skip: true };

      CALC.clearSel();
      CALC.setAmount(A);
      CALC.setTerm(M);

      var tm = CALC.termMatch(p, M);
      if (tm === null) return { reason: "term_unknown" };
      if (tm !== true) return { reason: "term" };

      // the site's own automatic pick: the published term row that covers the chosen term (termAutoSel)
      if (p.tiers && p.tiers.length >= 2) {
        var hit = CALC.termHit(p);
        if (hit) CALC.setTier(p.id, p.tiers.indexOf(hit.t));
      }

      // 20 Dec 2026 (the site's own rule on the top card): when a bank publishes no minimum amount, the
      // site shows the rate and no pound figure. The ranking keeps the same rule instead of computing a
      // return for an amount that may be below a minimum the source never printed.
      var min = CALC.productMinimum(p);
      if (min === null || min === undefined || !isFinite(min)) return { reason: "nomin" };

      // a customer segment is the bank's classification of the customer, not something an amount decides
      if (p.segmentPick) return { reason: "segment" };

      var r = CALC.expectedReturn(p, A);

      if (r.state !== "ok") {
        if (r.state === "upfront") {
          var list = r.list || [], pick = null, i, sp;
          if (list.length === 1) pick = list[0];
          else {
            for (i = 0; i < list.length && !pick; i++) {
              sp = CALC.termParse(list[i].label);
              if (sp && CALC.termSpecHit(sp, M)) pick = list[i];
            }
          }
          if (pick) return { row: { p: p, total: Math.round(A * pick.pct / 100), rate: null, pct: pick.pct, basis: "upfront", freq: null } };
          return { reason: "term" };
        }
        if (r.state === "pctvalue") return { row: { p: p, total: r.total, rate: r.rate, basis: "pctvalue", freq: null } };
        if (r.state === "maturity") return { row: { p: p, total: r.total, rate: r.rate, basis: "maturity", freq: null } };
        if (r.state === "single") return { row: { p: p, total: Math.round(A * r.rate * (M / 12) / 100), rate: r.rate, basis: "ok", freq: null } };
        if (r.state === "nointerest") return { reason: "zero" };
        if (r.state === "below" || r.state === "belowcalc" || r.state === "tiermin") return { reason: "below" };
        if (r.state === "na" || r.state === "freqna" || r.state === "basisunknown" || r.state === "bandna") return { reason: "na" };
        if (r.state === "pickterm") return { reason: "term" };
        if (r.state === "tier") return { reason: "pick" };
        return { reason: "other" };
      }

      var years = M / 12;
      if (r.tier && r.tier.kind === "tenor") {
        years = r.tier.fracLo !== undefined ? r.tier.fracLo
          : (r.tier.days ? r.tier.days / 365 : (r.tier.months || M) / 12);
      }
      var total;
      if (r.total !== null && r.total !== undefined) total = r.total;
      else if (r.termX && r.termX.total !== undefined) total = r.termX.total;
      else total = Math.round(r.base * r.rate * years / 100);

      var po = CALC.payOptions(p);
      return { row: { p: p, total: total, rate: r.rate, basis: "ok", freq: r.freq, freqOptions: (po.list || []).length } };
    }

    // 20 Dec 2026 (Mohamed, via main): the ranking is for the fixed / published rate only. A variable
    // product (corridor-linked, daily variable, mudaraba or a projected profit) is listed separately below
    // the ranking and never heads it.
    function isVariable(p) {
      if (p.rateType === "variable") return true;
      return /كوريدور|متغير|مضارب|متوقع/.test(String(p.rateTypeLabel || "") + " " + String(p.rateDisplay || ""));
    }

    function rank(products, A, M, cat) {
      var rows = [], reasons = {}, i, res;
      for (i = 0; i < products.length; i++) {
        res = resolve(products[i], A, M, cat);
        if (res.skip) continue;
        if (res.reason) { reasons[res.reason] = (reasons[res.reason] || 0) + 1; continue; }
        res.row.variable = isVariable(res.row.p);
        rows.push(res.row);
      }
      rows.sort(function (a, b) {
        if (b.total !== a.total) return b.total - a.total;
        var ra = a.rate === null ? -1 : a.rate, rb = b.rate === null ? -1 : b.rate;
        if (rb !== ra) return rb - ra;
        return String(a.p.name).localeCompare(String(b.p.name), "ar");
      });
      return {
        fixed: rows.filter(function (r) { return !r.variable; }),
        variable: rows.filter(function (r) { return r.variable; }),
        reasons: reasons
      };
    }

    return { resolve: resolve, rank: rank, isVariable: isVariable };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { make: make };
  else root.RANK = make(root.CALC);
})(typeof window !== "undefined" ? window : globalThis);
