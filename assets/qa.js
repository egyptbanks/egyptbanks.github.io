/*! qa.js — «اسأل الموقع»: the widget's client. It asks the bot Worker and shows the answer.
 *
 *  19 Dec 2026 (Mohamed, via main): one engine only. This file used to carry the site's own answer engine -
 *  a parser, product matching, ranking, comparison and fallback builders reading the page's data files in
 *  the browser. That engine is deleted, not switched off: the only way an answer can appear now is the bot
 *  Worker's reply. If the Worker cannot answer, the panel says so in one honest line and shows nothing else.
 *
 *  Contract (verified live 19 Dec 2026):
 *    POST <worker>/ask  {"q": "<question>", "page": "<pathname>", "lang": "ar"|"en"}
 *    200 {"answer": "<text>", "suggestions": ["..."], "sources": [...], "scope": {...}, "mode": "...", "ms": n}
 *  A 200 that carries answer text is displayed as it is, even when the Worker flags error:timeout. Network
 *  failure, a non-2xx reply, a reply with no answer, or no reply within 25 seconds shows the one line below.
 *
 *  The UI (button, panel, question log) is kept from the previous file; nothing else is.
 */
(function (root) {
  "use strict";

  var VERSION = "rag-1";
  var WORKER = root.QA_RAG_URL || "https://egyptbanks-rag.egyptbanks.workers.dev";
  var TIMEOUT_MS = 25000;

  // 31 Dec 2026 (Mohamed, via main): the widget never sent a session id, so the Worker treated every question
  // as the first one - a follow-up like «والشهرية؟» after a certificate question came back «no matching
  // product». One random id per tab, kept in sessionStorage: no account, no identity, gone when the tab closes.
  function sessionId() {
    try {
      var s = root.sessionStorage;
      if (!s) return null;
      var v = s.getItem("qb_session");
      if (!v) {
        v = (root.crypto && typeof root.crypto.randomUUID === "function")
          ? root.crypto.randomUUID()
          : "qb-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
        s.setItem("qb_session", v);
      }
      return v;
    } catch (e) {
      return null;
    }
  }

  // 19 Dec 2026 (Mohamed, via main): when the assistant cannot answer, the one line it shows also points at
  // the calculator - the same anchor and the same wording the site's own product pages use for it, so a
  // visitor reaches the same figures without the assistant. #cb-section is the calculator section that is
  // on screen when the home page opens (the product pages' «احسب العائد المتوقع…» button points at
  // #plan-section, which starts hidden, so it lands at the top of the page - see the note in task_state).
  var CALC = {
    ar: { href: "/#cb-section", label: "احسب العائد المتوقع على مبلغك في الموقع", word: "الحاسبة" },
    en: { href: "/?lang=en#cb-section", label: "Calculate the expected return on your amount on the site", word: "calculator" }
  };

  var T = {
    ar: {
      wait: "جارٍ إعداد الإجابة…",
      down: "المساعد غير متاح حالياً. يُرجى المحاولة مرة أخرى بعد قليل.",
      more: 'ويمكنك في الوقت نفسه استخدام <a href="{HREF}" title="{LABEL}" aria-label="{LABEL}">{WORD}</a> للحصول على النتائج.',
      empty: "يُرجى كتابة سؤالك عن أي وعاء ادخاري في الموقع."
    },
    en: {
      wait: "Preparing the answer…",
      down: "The assistant is not available at the moment. Please try again shortly.",
      more: 'In the meantime, you can use the <a href="{HREF}" title="{LABEL}" aria-label="{LABEL}">{WORD}</a> to get the results.',
      empty: "Please type your question about any savings product on the site."
    }
  };

  function isEN() {
    try {
      if (typeof document === "undefined") return false;
      if (/^\/en(\/|$)/.test(root.location.pathname)) return true;
      var q = new URLSearchParams(root.location.search).get("lang");
      if (q === "en") return true;
      if (q === "ar") return false;
      var l = document.documentElement && document.documentElement.getAttribute("lang");
      if (l && /^en/i.test(l)) return true;
      return root.localStorage.getItem("eb_lang") === "en";
    } catch (e) { return false; }
  }

  function t() { return isEN() ? T.en : T.ar; }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  // الجواب نص عادي: نهرّبه أولًا ثم نحوّل الروابط لروابط قابلة للضغط، والسطور لأسطر.
  // 20 Dec 2026 (Mohamed, via main): the bot now answers with markdown links ([**text**](url)); the widget
  // escaped the text and turned raw URLs into links, so the markdown showed up raw. Escape first, then render
  // [**label**](url) as a bold link, **label** as bold, and keep one raw-URL fallback. No model HTML gets through.
  function renderAnswer(text) {
    var safe = esc(text);
    return safe.split("\n").map(function (line) {
      line = line.replace(/\[\*\*([^*]+)\*\*\]\((https?:\/\/[^\s)]+)\)/g, function (_, label, url) {
        return '<a href="' + url + '" target="_blank" rel="noopener noreferrer"><strong>' + label + "</strong></a>";
      });
      line = line.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
      line = line.replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, function (_, pre, url) {
        return pre + '<a href="' + url + '" target="_blank" rel="noopener noreferrer">' + url + "</a>";
      });
      return line;
    }).join("<br>");
  }

  // رسالة التعذّر: سطر واحد أمين، وسطر تاني بيوصّل للحاسبة. اللينك من نص الصفحة، من أي عمق.
  function downHtml() {
    var x = isEN() ? T.en : T.ar, c = isEN() ? CALC.en : CALC.ar;
    var more = String(x.more)
      .replace(/\{HREF\}/g, esc(c.href))
      .replace(/\{LABEL\}/g, esc(c.label))
      .replace(/\{WORD\}/g, esc(c.word));
    return esc(x.down) + "<br>" + more;
  }

  function suggestionsOf(d) {
    var list = (d && (d.suggestions || d.chips)) || [];
    if (!Array.isArray(list)) return [];
    return list.map(function (x) {
      return typeof x === "string" ? x : (x && (x.label || x.q)) || "";
    }).filter(Boolean).slice(0, 4);
  }

  /* السؤال يروح للـWorker فقط. مفيش أي مسار بيرجّع جواب من الموقع نفسه. */
  function answer(q, done) {
    done = done || function () {};
    var raw = String(q == null ? "" : q).trim();
    if (!raw) return done({ html: esc(t().empty), suggestions: [], kind: "empty" });

    var body = {
      q: raw,
      page: (root.location && root.location.pathname) || "/",
      lang: isEN() ? "en" : "ar"
    };
    var sid = sessionId();
    if (sid) body.session_id = sid;
    var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, TIMEOUT_MS);
    var down = function () {
      clearTimeout(timer);
      done({ html: downHtml(), suggestions: [], kind: "offline" });
    };
    if (typeof fetch !== "function") return down();

    fetch(WORKER + "/ask", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
      signal: ctrl ? ctrl.signal : undefined
    })
      .then(function (r) {
        if (!r.ok) throw new Error("http " + r.status);
        return r.json();
      })
      .then(function (d) {
        clearTimeout(timer);
        var text = d && typeof d.answer === "string" ? d.answer.trim() : "";
        if (!text) throw new Error("empty");
        done({ html: renderAnswer(text), suggestions: suggestionsOf(d), kind: d.mode || "rag", scope: d.scope || null });
      })
      .catch(down);
  }

  /* سجل الأسئلة: أحداث GoatCounter فقط، بلا أي بيانات جواب. */
  var PENDING = [];
  function flushLog() {
    var gc = root.goatcounter;
    if (!gc || typeof gc.count !== "function") return;
    while (PENDING.length) {
      var r = PENDING.shift();
      try {
        gc.count({ path: "qa/q/" + encodeURIComponent(r.q).slice(0, 160), title: r.q, event: true });
        gc.count({ path: "qa/ans/" + r.kind, event: true });
      } catch (e) {}
    }
  }
  function logAsk(q, res) {
    PENDING.push({ q: String(q || "").replace(/\s+/g, " ").trim().slice(0, 140), kind: (res && res.kind) || "unknown" });
    flushLog();
  }

  function wire() {
    try {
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
          ".qa-wait{opacity:.85}.qa-dots{font-size:12px;color:var(--eb-muted,#6b6657)}";
        document.head.appendChild(st);
      }

      function push(role, html) {
        var d = document.createElement("div");
        d.className = "qa-msg " + (role === "user" ? "qa-user" : "qa-bot");
        d.innerHTML = html;
        log.appendChild(d);
        log.scrollTop = log.scrollHeight;
        return d;
      }

      // اقتراحات المتابعة من الـWorker؛ لو مفيش اقتراحات مفيش سطر.
      function pushChips(list) {
        if (!list || !list.length) return;
        var wrap = document.createElement("div");
        wrap.className = "qa-chips";
        list.forEach(function (label) {
          if (!label) return;
          var b = document.createElement("button");
          b.type = "button";
          b.className = "qa-chip";
          b.textContent = label;
          b.addEventListener("click", function () { wrap.remove(); ask(label); });
          wrap.appendChild(b);
        });
        if (!wrap.children.length) return;
        log.appendChild(wrap);
        log.scrollTop = log.scrollHeight;
      }

      function ask(q) {
        q = String(q || "").trim();
        if (!q) return;
        push("user", esc(q));
        var holder = push("bot", "<span class='qa-dots'>" + esc(t().wait) + "</span>");
        holder.classList.add("qa-wait");
        answer(q, function (res) {
          holder.classList.remove("qa-wait");
          holder.innerHTML = res.html;
          pushChips(res.suggestions);
          logAsk(q, res);
          log.scrollTop = log.scrollHeight;
        });
      }

      fab.classList.add("qa-ready");
      fab.addEventListener("click", function () { panel.classList.add("open"); fab.style.display = "none"; inp.focus(); });
      if (close) close.addEventListener("click", function () { panel.classList.remove("open"); fab.style.display = ""; });
      form.addEventListener("submit", function (e) { e.preventDefault(); var q = inp.value; inp.value = ""; ask(q); });
      root.addEventListener("load", function () { setTimeout(flushLog, 1200); });
    } catch (e) {}
  }

  var API = { version: VERSION, answer: answer, renderAnswer: renderAnswer, suggestions: suggestionsOf,
    isEN: isEN, setWorker: function (u) { WORKER = u; return WORKER; }, currentWorker: function () { return WORKER; } };
  root.QA = API;
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wire);
    else wire();
  }
})(typeof window !== "undefined" ? window : globalThis);
