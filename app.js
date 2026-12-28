
        let KNOWLEDGE_BASE = {
            meta: {
                lastUpdated: "الأحد 29 نوفمبر 2026",
                buildMarker: "EGYPT_BANKS_V2_2026_11_28_VERIFIED_REAL",
                owner: "Mohamed Gamal"
            },
            cbeNote: {
                decisionDate: "17 ديسمبر 2026",
                changeSummary: "قرار 17 ديسمبر 2026 أبقي الأسعار دون تغيير، وهي سارية من 1 نوفمبر 2026.",
                depositRate: "20.00%",
                lendingRate: "21.00%",
                mainOperationRate: "20.50%",
                discountRate: "20.50%",
                sourceUrl: "https://www.cbe.org.eg/ar/monetary-policy/mpc-meetings-schedule"
            },
            banks: {
                BM: { id: "BM", nameAr: "بنك مصر", nameEn: "Banque Misr", logoUrl: "https://www.banquemisr.com/Assets/Images/logo.png", fallbackInitials: "BM", color: "#8A1538" },
                NBE: { id: "NBE", nameAr: "البنك الأهلي المصري", nameEn: "National Bank of Egypt", logoUrl: "https://www.nbe.com.eg/NBE/E/Content/Images/logo.png", fallbackInitials: "NBE", color: "#006341" },
                ALEX: { id: "ALEX", nameAr: "بنك الإسكندرية", nameEn: "Bank of Alexandria", logoUrl: "https://www.alexbank.com/etc.clientlibs/alexbank/clientlibs/clientlib-site/resources/images/logo.svg", fallbackInitials: "ALEX", color: "#005596" },
                QNB: { id: "QNB", nameAr: "بنك قطر الوطني", nameEn: "QNB Egypt", logoUrl: "https://www.qnb.com.eg/sites/qnb/qnbegypt/images/logo.png", fallbackInitials: "QNB", color: "#6B132B" }
            },
            products: [],
            funds: [],
            unverifiedProducts: [],
            fxRates: { BM: { entityName: "بنك مصر", timestamp: "", sourceUrl: "#", currencies: [] } },
            swiftEntities: []
        };

        /* ===== English layer (staged preview): translates rendered text; Arabic stays the source ===== */
        let EN_MAP = null, LANG = "ar", EN_OBS = null, EN_BUSY = false, EN_AGAIN = false;
        const AR_RE = /[\u0600-\u06FF]/;
        const NUM_RE = /\d+(?:[.,]\d+)*/g;
        const EN_SUFFIX = [["حسب المدة والشريحة","by term and tier"],["حسب مدة الادخار","by savings term"],["بحسب دورية الصرف","by payout frequency"],["حسب دورية الصرف","by payout frequency"],["حسب المدة","by term"]];
        const MONTHS = {"يناير":"January","فبراير":"February","مارس":"March","أبريل":"April","مايو":"May","يونيو":"June","يوليو":"July","أغسطس":"August","سبتمبر":"September","أكتوبر":"October","نوفمبر":"November","ديسمبر":"December"};
        const DAYS = {"الأحد":"Sunday","الاثنين":"Monday","الإثنين":"Monday","الثلاثاء":"Tuesday","الأربعاء":"Wednesday","الخميس":"Thursday","الجمعة":"Friday","السبت":"Saturday"};
        function enFill(tpl, nums) { let i = 0; return tpl.replace(/#/g, () => nums[i++] !== undefined ? nums[i - 1] : "#"); }
        function trEn(s) {
            if (!s || !AR_RE.test(s)) return s;
            const lead = s.match(/^\s*/)[0], trail = s.match(/\s*$/)[0];
            let core = s.trim();
            if (core.length > 2 && core.slice(-1) === "↗" && EN_MAP[core] === undefined) return lead + trEn(core.slice(0, -1).trim()) + " ↗" + trail;
            if (EN_MAP[core] !== undefined) return lead + EN_MAP[core] + trail;
            const nums = core.match(NUM_RE) || [];
            const masked = core.replace(NUM_RE, "#");
            if (EN_MAP[masked] !== undefined) return lead + enFill(EN_MAP[masked], nums) + trail;
            for (const [arSuf, enSuf] of EN_SUFFIX) {
                if (core.length > arSuf.length && core.endsWith(arSuf)) {
                    const head = trEn(core.slice(0, core.length - arSuf.length).trim());
                    if (!AR_RE.test(head)) return lead + head + " " + enSuf + trail;
                }
            }
            // label prefixes: "المصدر: ... ↗", "مراجعة: ..."
            const pm = core.match(/^([^:]{2,40}):\s*(.*?)(\s*↗)?$/);
            if (pm && EN_MAP.__prefix && EN_MAP.__prefix[pm[1]] !== undefined && pm[2]) return lead + EN_MAP.__prefix[pm[1]] + ": " + trEn(pm[2]) + (pm[3] ? " ↗" : "") + trail;
            const lm = core.match(/^(شعار|علم)\s+(.+)$/);
            if (lm) return lead + trEn(lm[2]) + (lm[1] === "شعار" ? " logo" : " flag") + trail;
            // generic: split on separators and translate pieces
            const parts = core.split(/(\s[—•|·]\s|\s\/\s|،\s?)/);
            if (parts.length > 1) {
                const out = parts.map(p => (/^(\s[—•|]\s|\s\/\s|،\s?)$/.test(p) ? (p.trim() === "،" ? ", " : p) : trEn(p)));
                return lead + out.join("") + trail;
            }
            // dates like "29 نوفمبر 2026" and weekday dates
            let t = core;
            for (const k in DAYS) t = t.replace(new RegExp(k, "g"), DAYS[k]);
            for (const k in MONTHS) t = t.replace(new RegExp(k, "g"), MONTHS[k]);
            const g = enGlossary(t);
            // 21 Dec 2026 (review team): a tanween ending («ًا») survived after the word before it was
            // translated, leaving a stray Arabic mark on an English page. It is dropped only when nothing
            // else in the string is still Arabic.
            const _g2 = g.replace(/\u064b\u0627/g, "").replace(/\u064b/g, "").replace(/\s{2,}/g, " ").trim();
            return lead + (AR_RE.test(_g2) ? g : _g2) + trail;
        }
        function enGlossary(t) { // longest-first word/phrase replacements from EN_MAP.__glossary
            const G = EN_MAP.__glossary || {};
            const keys = Object.keys(G).sort((a, b) => b.length - a.length);
            for (const k of keys) if (t.indexOf(k) >= 0) t = t.split(k).join(G[k]);
            return t;
        }
        const EN_ATTRS = ["placeholder", "title", "aria-label", "alt", "content"];
        // One attribute, with the same "keep the Arabic original, remember what we wrote" bookkeeping the
        // text nodes use, so a script that rewrites a title later (a new price, a new date) is picked up
        // again instead of being overwritten with an old translation.
        function enAttr(n, a) {
            if (a === "content" && n.tagName !== "META") return;
            if (!n.hasAttribute(a)) return;
            const key = "__ar_" + a, out = "__out_" + a;
            const cur = n.getAttribute(a);
            if (n[key] === undefined) { if (!AR_RE.test(cur)) return; n[key] = cur; }
            else if (cur !== n[out] && cur !== n[key]) { if (AR_RE.test(cur)) n[key] = cur; else { n[key] = undefined; n[out] = undefined; return; } }
            const v = LANG === "en" ? trEn(n[key]) : n[key];
            n[out] = v;
            if (cur !== v) n.setAttribute(a, v);
        }
        function enNode(n) {
            if (n.nodeType === 1 && (n.id === "lang-bar" || n.id === "lang-toggle")) return;
            if (n.nodeType === 3) {
                if (n.__ar === undefined) { if (!AR_RE.test(n.nodeValue)) return; n.__ar = n.nodeValue; }
                else if (n.nodeValue !== n.__out && n.nodeValue !== n.__ar) { if (!AR_RE.test(n.nodeValue)) { n.__ar = undefined; return; } n.__ar = n.nodeValue; }
                const v = LANG === "en" ? trEn(n.__ar) : n.__ar;
                n.__out = v;
                if (n.nodeValue !== v) n.nodeValue = v;
                return;
            }
            if (n.nodeType !== 1) return;
            const tag = n.tagName;
            if (tag === "SCRIPT" || tag === "STYLE") return;
            if (n.hasAttribute("data-href-en")) { const h = n.getAttribute(LANG === "en" ? "data-href-en" : "data-href-ar"); if (h && n.getAttribute("href") !== h) n.setAttribute("href", h); }
            for (const a of EN_ATTRS) enAttr(n, a);
            for (let c = n.firstChild; c; c = c.nextSibling) enNode(c);
        }
        function enApply() {
            if (EN_BUSY) return; EN_BUSY = true;
            try {
                document.documentElement.lang = LANG; document.documentElement.dir = LANG === "en" ? "ltr" : "rtl";
                document.documentElement.classList.toggle("lang-en", LANG === "en");
                enNode(document.documentElement);
                const t = document.querySelector("title"); if (t) enNode(t);
                document.querySelectorAll("#lang-toggle").forEach(b => { b.dataset.lang = LANG === "en" ? "ar" : "en"; b.textContent = LANG === "en" ? "\u0639" : "EN"; b.setAttribute("lang", LANG === "en" ? "ar" : "en"); /* 22 Dec 2026 (via main): the visible label flips with the language, so the spoken name has to flip with it, or a screen reader announces a button that says EN while the screen shows \u0639. */ b.setAttribute("aria-label", LANG === "en" ? "\u0639 \u2014 \u0627\u0644\u0639\u0631\u0628\u064a\u0629" : "EN \u2014 English"); });
            } finally { EN_BUSY = false; if (EN_AGAIN) { EN_AGAIN = false; requestAnimationFrame(enApply); } }
        }
        // 14 Dec 2026 (Mohamed, via main): en.json is 202 KB and news_en.json 4 KB. A visitor reading the Arabic
        // site never needs either, so they are out of the critical path: an English visitor waits for them at
        // load, everyone else gets them 5 seconds later (or the moment they press EN, whichever comes first).
        // setLang waits for the map before translating, so the toggle behaves exactly as before.
        let EN_PROMISE = null;
        function ensureEn() {
            if (!EN_PROMISE) EN_PROMISE = (async () => {
                try { const r = await fetch("./data/en.json", { cache: "no-cache" }); if (r.ok) EN_MAP = await r.json(); } catch (e) { console.error("EN map", e); }
                if (!EN_MAP) EN_MAP = {};
                Object.keys(EN_MAP).forEach(k => { if (k.indexOf("\u060c") >= 0) { const k2 = k.split("\u060c").join(","); if (EN_MAP[k2] === undefined) EN_MAP[k2] = EN_MAP[k]; } else if (k.indexOf(",") >= 0 && !/\d,\d/.test(k)) { const k2 = k.split(",").join("\u060c"); if (EN_MAP[k2] === undefined) EN_MAP[k2] = EN_MAP[k]; } });
                try { const r2 = await fetch("./data/news_en.json", { cache: "no-cache" }); if (r2.ok) { const nj = await r2.json(); Object.assign(EN_MAP, nj.items || {}); } } catch (e) {}
            })();
            return EN_PROMISE;
        }
        window.ensureEn = ensureEn;
        async function initLang() {
            let _stored = null;
            try { _stored = new URLSearchParams(location.search).get("lang") || localStorage.getItem("eb_lang"); } catch (e) {}
            if (_stored === "en") { try { await ensureEn(); } catch (e) {} }
            else { setTimeout(() => { ensureEn().catch(() => {}); }, 5000); }
            try { if (new URLSearchParams(location.search).get("chips") === "gold") document.documentElement.classList.add("chips-gold"); } catch (e) {}
            const q = new URLSearchParams(location.search).get("lang");
            let want = q || (function () { try { return localStorage.getItem("eb_lang"); } catch (e) { return null; } })() || "ar";
            LANG = want === "en" ? "en" : "ar";
            document.querySelectorAll(".lang-btn").forEach(b => b.addEventListener("click", () => setLang(b.dataset.lang)));
            let pend = false;
            EN_OBS = new MutationObserver(muts => {
                if (LANG !== "en") return;
                // A change that lands while a pass is running would be lost, so remember it and run once more.
                if (EN_BUSY) { EN_AGAIN = true; return; }
                let full = false;
                for (const m of muts) {
                    // A title, placeholder or aria label rewritten by the page (a new price, a new date) changes
                    // no text node, so the walk never saw it; translate that attribute in place instead.
                    if (m.type === "attributes" && m.target && m.target.nodeType === 1) { EN_BUSY = true; try { enAttr(m.target, m.attributeName); } finally { EN_BUSY = false; } }
                    else full = true;
                }
                if (full && !pend) { pend = true; requestAnimationFrame(() => { pend = false; enApply(); }); }
            });
            EN_OBS.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: EN_ATTRS });
            enApply();
            if (typeof cbRender === "function") cbRender();
            // 15 Dec 2026 (Mohamed): a ?lang=en load builds the explainer box before the language flips, and this
            // path never called the swap, so the poster kept the Arabic alt. Same call as setLang makes.
            if (LANG === "en" && typeof peLangSwap === "function") peLangSwap();
        }
        async function setLang(l) {
            LANG = l === "en" ? "en" : "ar";
            try { localStorage.setItem("eb_lang", LANG); } catch (e) {}
            const u = new URL(location.href); u.searchParams.set("lang", LANG); history.replaceState(null, "", u);
            // the English map loads off the critical path now, so wait for it before translating
            if (LANG === "en") { try { await ensureEn(); } catch (e) {} }
            enApply();
            if (typeof peLangSwap === "function") peLangSwap();
            // 11 Dec 2026: a panel built while the page was still Arabic keeps its Arabic strings - the DOM
            // translator has no key for every one of them - so the calculator card is rebuilt in the language
            // now in force. Same reason for the call at the end of initLang (the ?lang=en load).
            if (typeof cbRender === "function") cbRender();
        }

        /* ===== Currency layer (staged preview). Strings live in one table so more currencies and languages can be added. ===== */
        const CURRENCIES = {
            egp: { code: "egp", label: "جنيه مصري", flag: "https://flagcdn.com/w40/eg.png", unit: "جم", unitTag: "ج.م", placeholder: "مثال: 250,000",
                   amountHint: "اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.",
                   note: "الأرقام بالجنيه المصري كما تنشرها البنوك." },
            usd: { code: "usd", label: "دولار أمريكي", flag: "https://flagcdn.com/w40/us.png", unit: "دولار", unitTag: "$", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالدولار الأمريكي، ويظهر العائد المتوقع بالدولار على كل بطاقة.",
                   note: "الأرقام بالدولار الأمريكي كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه." },
            eur: { code: "eur", label: "يورو", flag: "https://flagcdn.com/w40/eu.png", unit: "يورو", unitTag: "€", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ باليورو، ويظهر العائد المتوقع باليورو على كل بطاقة.",
                   note: "الأرقام باليورو كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه." },
            gbp: { code: "gbp", label: "جنيه إسترليني", flag: "https://flagcdn.com/w40/gb.png", unit: "إسترليني", unitTag: "£", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالجنيه الإسترليني، ويظهر العائد المتوقع بالإسترليني على كل بطاقة.",
                   note: "الأرقام بالجنيه الإسترليني كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه المصري." },
            aud: { code: "aud", label: "دولار أسترالي", flag: "https://flagcdn.com/w40/au.png", unit: "دولار أسترالي", unitTag: "A$", placeholder: "مثال: 1,000",
                   amountHint: "اكتب المبلغ بالدولار الأسترالي، ويظهر العائد المتوقع بالدولار الأسترالي على كل بطاقة.",
                   note: "الأرقام بالدولار الأسترالي كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه المصري." },
            aed: { code: "aed", label: "درهم إماراتي", flag: "https://flagcdn.com/w40/ae.png", unit: "درهم", unitTag: "د.إ", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالدرهم الإماراتي، ويظهر العائد المتوقع بالدرهم على كل بطاقة.",
                   note: "الأرقام بالدرهم الإماراتي كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه المصري." },
            sar: { code: "sar", label: "ريال سعودي", flag: "https://flagcdn.com/w40/sa.png", unit: "ريال", unitTag: "ر.س", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالريال السعودي، ويظهر العائد المتوقع بالريال على كل بطاقة.",
                   note: "الأرقام بالريال السعودي كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه المصري." },
            qar: { code: "qar", label: "ريال قطري", flag: "https://flagcdn.com/w40/qa.png", unit: "ريال", unitTag: "ر.ق", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالريال القطري، ويظهر العائد المتوقع بالريال على كل بطاقة.",
                   note: "الأرقام بالريال القطري كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه المصري." }
        };
        const CUR_TEXT = { title: "اختر العملة", hint: "يعرض الموقع أوعية العملة المختارة فقط." };
        let KB_EGP = null, USD_DATA = null, FX_DATA = null, EGP_BANK_OPTIONS = null;
        var state_currency = "egp";
        function S(key) { return (CURRENCIES[state_currency] || CURRENCIES.egp)[key]; }
        // 9 Dec 2026: every non-EGP currency reads its own product list. usd.json stays as it is; fx.json carries
        // the remaining currencies with a currency code on each product.
        function curData(code) {
            if (code === "egp") return null;
            if (code === "usd") return USD_DATA;
            return FX_DATA ? (FX_DATA[code] || null) : null;
        }

        function fixPaths(kb) {
            const fix = (u) => (u && !/^(https?:)?\/\//.test(u) && !u.startsWith("../") ? u.replace(/^assets\/logos\/([^\/]+)\.[a-z0-9]+$/i, "assets/logos/v2/$1.png") : u);
            Object.values(kb.banks || {}).forEach(b => { b.logoDark = false; if (b.logoUrl) b.logoUrl = fix(b.logoUrl); });
            (kb.swiftEntities || []).forEach(e => { e.logoDark = false; if (e.logo) e.logo = fix(e.logo); });
        }
        // 18 Dec 2026: one slow or dead data request used to hang the whole page on «جاري تحميل المنتجات...»
        // forever, because the init chain awaited it. Each file now loads on its own, with a timeout and two
        // retries, so a missing file cannot stop the merge or the render.
        async function fetchJson(url, tries){
            tries = tries || 3;
            for (let i = 0; i < tries; i++){
                const ctl = (typeof AbortController === 'function') ? new AbortController() : null;
                const to = ctl ? setTimeout(function(){ ctl.abort(); }, 30000) : null;   // a 1.5 MB file on a slow link needs room
                try {
                    const r = await fetch(url, ctl ? { cache: "no-cache", signal: ctl.signal } : { cache: "no-cache" });
                    if (to) clearTimeout(to);
                    if (r.ok) return await r.json();
                    console.warn("[data] " + url + " -> HTTP " + r.status + " (attempt " + (i + 1) + ")");
                } catch (e) {
                    if (to) clearTimeout(to);
                    console.warn("[data] " + url + " slow or failed (attempt " + (i + 1) + ")", e && e.message);
                }
                await new Promise(function(res){ setTimeout(res, 400 * (i + 1)); });
            }
            try { (window.__dataFailed = window.__dataFailed || []).push(url); } catch (e) {}
            return null;
        }
        // 18 Dec 2026 (round 2, via main): usd.json and fx.json (491 KB together) are not needed to draw a
        // single Egyptian-pound card, so they left the first load. They are fetched once the page is idle, or
        // straight away when the visitor opens a currency that needs them. The count line waits for them, so
        // the numbers it shows are exactly the ones it shows today.
        let CURRENCY_DATA_READY = false, CURRENCY_PROMISE = null;
        function ensureCurrencyData() {
            if (CURRENCY_PROMISE) return CURRENCY_PROMISE;
            CURRENCY_PROMISE = (async function () {
                try {
                    const both = await Promise.all([fetchJson("./data/usd.json"), fetchJson("./data/fx.json")]);
                    const usd = both[0], x = both[1];
                    if (usd) USD_DATA = usd;
                    if (x) {
                        FX_DATA = {};
                        (x.products || []).forEach(p => { const c = String(p.currency || "").toLowerCase(); if (!c) return; (FX_DATA[c] = FX_DATA[c] || { products: [], funds: [] }).products.push(p); });
                    }
                } catch (e) { console.error("currency data", e); }
                CURRENCY_DATA_READY = true;
                try { if (typeof updateCompareLine === "function") updateCompareLine(); } catch (e) {}
                // counters inside the calculator were drawn before these files landed; redraw them
                try { if (typeof renderProducts === "function") renderProducts(); } catch (e) {}
                try { if (typeof peSyncLabels === "function") peSyncLabels(); } catch (e) {}
            })();
            return CURRENCY_PROMISE;
        }
        // 19 Dec 2026 (via main): the daily file is about 1.16 MB, and a visitor who has already picked a bank
        // needs only that bank's rows before the first card. Every publish writes one slice per bank
        // (data/egp_extra/<BANK>.json) next to the full file; the full file stays the source for «جميع البنوك»,
        // for the calculator (it ranks across every bank, not only the chosen one) and for the site totals, so
        // it is still fetched - in parallel with the slice, not before it.
        let EGP_FULL_LOADED = false, EGP_FULL_PROMISE = null;
        const EGP_SLICES = {}, EGP_SLICE_PENDING = {};
        function egpSliceUrl(bank) { return "./data/egp_extra/" + encodeURIComponent(bank) + ".json"; }
        function egpWantedBank() { const b = window.__pendingBank || state.selectedBank; return (b && b !== "ALL") ? b : null; }
        function egpRankingReady() { return EGP_FULL_LOADED; }
        function ensureEgpFull() {
            if (EGP_FULL_LOADED) return Promise.resolve();
            if (EGP_FULL_PROMISE) return EGP_FULL_PROMISE;
            EGP_FULL_PROMISE = (async function () {
                const x = await fetchJson("./data/egp_extra.json");
                if (!x) { EGP_FULL_PROMISE = null; return; }
                await loadEgpExtra(Promise.resolve(x), null);
                // the banks and their counts are complete only now
                try { cbFillBanks(); renderProducts(); } catch (e) {}
                // 19 Dec 2026 (caught in the live check): the poster's alt and the video's aria-label were
                // written when only knowledge_base was in memory, so they kept saying «335 منتج في 32 بنك»
                // while the page counted 1,134. They are rewritten now, together with the compare line.
                try { if (typeof peSyncLabels === "function") peSyncLabels(); } catch (e) {}
                try { if (typeof updateCompareLine === "function") updateCompareLine(); } catch (e) {}
            })();
            return EGP_FULL_PROMISE;
        }
        function ensureBankSlice(bank) {
            if (!bank || bank === "ALL" || EGP_FULL_LOADED || EGP_SLICES[bank] || EGP_SLICE_PENDING[bank]) return EGP_SLICE_PENDING[bank] || null;
            EGP_SLICE_PENDING[bank] = (async function () {
                const x = await fetchJson(egpSliceUrl(bank));
                delete EGP_SLICE_PENDING[bank];
                if (!x) { egpSliceFailed(bank); return; }
                await loadEgpExtra(Promise.resolve(x), bank);
            })();
            return EGP_SLICE_PENDING[bank];
        }
        // the same honest sentence the page already shows when a file will not come, in the grid itself
        function egpSliceFailed(bank) {
            const grid = document.getElementById("products-grid");
            if (!grid) return;
            PAINT_TOKEN++;
            if (PAINT_IO) { try { window.removeEventListener("scroll", PAINT_IO); } catch (e) {} PAINT_IO = null; }
            const _en = (typeof isEN === "function") && isEN();
            const msg = _en ? "Could not load the data" : "مش قادر أجيب البيانات — جرّب تاني";
            const btn = _en ? "Try again" : "إعادة المحاولة";
            grid.classList.remove("hidden");
            grid.innerHTML = '<div class="col-span-full" style="margin:12px 0;padding:12px 14px;border:1px solid #C0392B;border-radius:12px;background:#FFF5F5;color:#262A30;font-weight:800;display:flex;flex-wrap:wrap;align-items:center;gap:10px"><span>' + msg + '</span><button type="button" id="egp-slice-retry" style="background:#262A30;color:#fff;border:0;border-radius:8px;padding:8px 14px;font-weight:800;cursor:pointer">' + btn + '</button></div>';
            const b = document.getElementById("egp-slice-retry");
            if (b) b.onclick = function () { ensureBankSlice(bank); };
        }
        async function loadEgpExtra(pExtra, bank) {
            let merged = false;
            try {
                const x = pExtra ? await pExtra : await fetchJson("./data/egp_extra.json");
                if (x) { if (x.products && x.products.length) { const xids = new Set(x.products.map(p => p.id)); KNOWLEDGE_BASE.products = KNOWLEDGE_BASE.products.filter(p => !xids.has(p.id)).concat(x.products); }; if (x.funds && x.funds.length) KNOWLEDGE_BASE.funds = KNOWLEDGE_BASE.funds.concat(x.funds); if (x.banks) Object.keys(x.banks).forEach(b => { if (KNOWLEDGE_BASE.banks[b]) Object.assign(KNOWLEDGE_BASE.banks[b], x.banks[b]); else KNOWLEDGE_BASE.banks[b] = x.banks[b]; }); fixPaths(KNOWLEDGE_BASE); if (x.swiftOverrides) (KNOWLEDGE_BASE.swiftEntities||[]).forEach(e => { if (x.swiftOverrides[e.abbr]) Object.assign(e, x.swiftOverrides[e.abbr]); }); if (x.swiftExtra) { const have = new Set((KNOWLEDGE_BASE.swiftEntities||[]).map(e => e.abbr)); x.swiftExtra.forEach(e => { if (!have.has(e.abbr)) KNOWLEDGE_BASE.swiftEntities.push(e); }); } if (x.overrides) KNOWLEDGE_BASE.products.forEach(p => { if (x.overrides[p.id]) Object.assign(p, x.overrides[p.id]); }); merged = true; }
            } catch (e) { console.error("EGP extra", e); }
            // what is in memory now: a bank's slice, or the whole file
            if (merged) { if (bank) EGP_SLICES[bank] = true; else EGP_FULL_LOADED = true; }
            try { if (typeof updateCompareLine === "function") updateCompareLine(); } catch (e) {}
            // 19 Dec 2026 (via main): the full file adds the other banks' rows. With a bank chosen the cards on
            // screen do not change - same cards, same order, same count - so the grid is left untouched (a
            // repaint would send the visitor back to the top of the list). Everything else catches up.
            const _quiet = !bank && merged && state.selectedBank && state.selectedBank !== "ALL";
            if (_quiet) {
                try { if (typeof cbRender === "function") cbRender(); } catch (e) {}
                try { if (typeof peSyncLabels === "function") peSyncLabels(); } catch (e) {}
            } else {
                try { if (typeof renderProducts === "function" && document.getElementById("products-grid")) { window.__keepPaint = true; renderProducts(); } } catch (e) { window.__keepPaint = false; }
            }
        }
        function initCurrency() {
            const sel = document.getElementById("bank-select");
            EGP_BANK_OPTIONS = [...sel.options].map(o => ({ value: o.value, text: o.textContent }));
            document.getElementById("cur-title").textContent = CUR_TEXT.title;
            const box = document.getElementById("cur-buttons");
            // 9 Dec 2026 (Mohamed): the first button is the Egyptian pound, the second opens the rest of the
            // currencies as a list with their flags - the separate buttons for every currency are gone.
            const CUR_LIST = Object.values(CURRENCIES);
            const EGP_CUR = CUR_LIST.find(c => c.code === "egp") || CUR_LIST[0];
            const OTHER_CUR = CUR_LIST.filter(c => c.code !== EGP_CUR.code);
            const idleCls = "cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition bg-gray-50 text-gray-700 hover:bg-gray-100 border-gray-200";
            const onCls = "cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition bg-bordeaux text-white border-bordeaux shadow-sm";
            box.innerHTML = `
                <button type="button" data-cur="${EGP_CUR.code}" aria-pressed="false" class="${idleCls}">
                    <img src="${flagSrc(EGP_CUR.flag)}" alt="" loading="lazy" class="w-6 h-4 object-cover rounded-sm border border-gray-200"><span>${EGP_CUR.label}</span>
                </button>
                <div class="cur-more" id="cur-more" role="presentation">
                    <button type="button" id="cur-more-btn" class="${idleCls}" aria-haspopup="true" aria-expanded="false" aria-controls="cur-more-menu">
                        <img id="cur-more-flag" src="${flagSrc(OTHER_CUR[0].flag)}" alt="" loading="lazy" class="w-6 h-4 object-cover rounded-sm border border-gray-200" style="display:none"><span id="cur-more-label">عملات أخرى</span>
                        <svg class="cur-more-chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4.5 6 8.5 10 4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
                    </button>
                    <div id="cur-more-menu" class="cur-more-menu hidden" role="menu">
                        ${OTHER_CUR.map(c => `<button type="button" role="menuitemradio" aria-checked="false" data-cur="${c.code}" class="cur-opt"><img src="${flagSrc(c.flag)}" alt="" loading="lazy" class="w-6 h-4 object-cover rounded-sm border border-gray-200"><span>${c.label}</span><span class="cur-opt-tick" aria-hidden="true">✓</span></button>`).join("")}
                    </div>
                </div>`;
            box.querySelectorAll(".cur-btn[data-cur]").forEach(b => b.addEventListener("click", () => applyCurrency(b.dataset.cur)));
            (function wireCurMenu() {
                const wrap = document.getElementById("cur-more");
                const btn = document.getElementById("cur-more-btn");
                const menu = document.getElementById("cur-more-menu");
                if (!wrap || !btn || !menu) return;
                const setOpen = (open) => {
                    menu.classList.toggle("hidden", !open);
                    btn.setAttribute("aria-expanded", String(open));
                    wrap.dataset.open = open ? "1" : "0";
                };
                btn.addEventListener("click", (e) => { e.stopPropagation(); setOpen(menu.classList.contains("hidden")); });
                menu.querySelectorAll(".cur-opt").forEach(b => b.addEventListener("click", () => { applyCurrency(b.dataset.cur); setOpen(false); btn.focus(); }));
                document.addEventListener("click", (e) => { if (!menu.classList.contains("hidden") && !wrap.contains(e.target)) setOpen(false); });
                document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !menu.classList.contains("hidden")) { setOpen(false); btn.focus(); } });
            })();
            let q = new URLSearchParams(location.search).get("cur");
            if (!q) { try { q = sessionStorage.getItem("eb_cur"); } catch (e) {} }
            applyCurrency(q && CURRENCIES[q] && (q === "egp" || curData(q)) ? q : "egp", true);
            const amt = Number(new URLSearchParams(location.search).get("amt"));
            if (amt > 0) { state.amount = amt; document.getElementById("amount-input").value = fmtEgp(amt); }
            const bk = new URLSearchParams(location.search).get("bank");
            if (bk) { state.selectedBank = bk; document.getElementById("bank-select").value = bk; }
        }
        function applyCurrency(code, initial) {
            const CD = curData(code);
            if (code !== "egp" && !CD) {
                // 18 Dec 2026: the other-currency files may still be on their way; wait for them, then switch.
                ensureCurrencyData().then(function () { if (curData(code)) applyCurrency(code, initial); }).catch(function () {});
                return;
            }
            state_currency = code;
            try { if (typeof resetPaintShown === "function") resetPaintShown(); } catch (e) {}
            try { sessionStorage.setItem("eb_cur", code); } catch (e) {}
            KNOWLEDGE_BASE = code === "egp"
                ? KB_EGP
                : Object.assign({}, KB_EGP, { products: CD.products, funds: CD.funds || [], unverifiedProducts: [], otherFunds: null });
            const _onCls = "cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition bg-bordeaux text-white border-bordeaux shadow-sm";
            const _idleCls = "cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition bg-gray-50 text-gray-700 hover:bg-gray-100 border-gray-200";
            document.querySelectorAll(".cur-btn[data-cur]").forEach(b => {
                const on = b.dataset.cur === code;
                b.setAttribute("aria-pressed", on);
                b.className = on ? _onCls : _idleCls;
            });
            // the second button carries whichever of the other currencies is on screen, and goes back to the
            // plain label when the Egyptian pound is the one selected.
            const _more = document.getElementById("cur-more-btn");
            if (_more) {
                const other = code !== "egp";
                _more.className = other ? _onCls : _idleCls;
                
                const _flag = document.getElementById("cur-more-flag");
                const _lbl = document.getElementById("cur-more-label");
                if (_flag) { _flag.style.display = other ? "" : "none"; if (other) _flag.src = flagSrc(CURRENCIES[code].flag); }
                if (_lbl) _lbl.textContent = other ? CURRENCIES[code].label : "عملات أخرى";
            }
            document.querySelectorAll(".cur-opt").forEach(b => {
                const on = b.dataset.cur === code;
                b.setAttribute("aria-checked", on);
                b.classList.toggle("cur-opt-on", on);
            });
            document.getElementById("cur-hint").textContent = S("note");
            document.getElementById("amount-hint").textContent = S("amountHint");
            document.getElementById("amount-unit").textContent = S("unitTag");
            const inp = document.getElementById("amount-input");
            inp.placeholder = S("placeholder"); inp.value = ""; state.amount = 0;
            document.getElementById("unverified-section").classList.toggle("hidden", code !== "egp");
            // bank list: only banks that have products in this currency
            const sel = document.getElementById("bank-select");
            let opts = EGP_BANK_OPTIONS;
            if (code !== "egp") {
                const ids = new Set(KNOWLEDGE_BASE.products.map(p => p.bankId).concat(KNOWLEDGE_BASE.funds.map(f => f.bankId)));
                opts = EGP_BANK_OPTIONS.filter(o => o.value === "ALL" || ids.has(o.value));
            }
            // 5 Dec 2026 (Mohamed): the bank list opens on a title, not on a bank. Order: the title, then
            // جميع البنوك, then بنك مصر, then the remaining banks by how many products they carry (most first).
            const cntBank = {};
            KNOWLEDGE_BASE.products.forEach(p => { cntBank[p.bankId] = (cntBank[p.bankId] || 0) + 1; });
            const allOpt = opts.find(o => o.value === "ALL");
            const restOpts = opts.filter(o => o.value !== "ALL")
                .sort((a, b) => (cntBank[b.value] || 0) - (cntBank[a.value] || 0));
            // 13 Dec 2026 (Mohamed, via main): Banque Misr used to be placed right after «جميع البنوك».
            // The banks are listed by how many products they carry and nothing else.
            const ordered = [allOpt].filter(Boolean).concat(restOpts);
            // 13 Dec 2026 (Mohamed, via main): the opening entry names what to do, the same wording the
            // calculator's list uses.
            sel.innerHTML = `<option value="">اختر البنك من هنا</option>` + ordered.map(o => `<option value="${o.value}">${o.text}</option>`).join("");
            const _prevBank = state.selectedBank;
            state.selectedBank = "ALL"; state.selectedMode = "all";
            sel.value = "";
            const _hintEl = document.getElementById("cur-hint");
            if (_prevBank && _prevBank !== "ALL" && ordered.some(o => o.value === _prevBank)) {
                state.selectedBank = _prevBank; sel.value = _prevBank;
                if (_hintEl) _hintEl.textContent = "";
            } else if (_prevBank && _prevBank !== "ALL") {
                if (_hintEl) _hintEl.textContent = "البنك المختار لا يقدم منتجات في هذه العملة، لذلك تم اختيار كل البنوك.";
            }
            // filter buttons: show only choices that exist in this currency
            const cnt = { certificates: 0, accounts: 0, deposits: 0, funds: KNOWLEDGE_BASE.funds.length, fixed: 0, variable: 0 };
            KNOWLEDGE_BASE.products.forEach(p => { cnt[p.category]++; cnt[p.rateType]++; });
            document.querySelectorAll(".filter-type-btn").forEach(b => { b.classList.toggle("hidden", b.dataset.type !== "all" && !cnt[b.dataset.type]); });
            document.querySelectorAll(".filter-rate-btn").forEach(b => { b.classList.toggle("hidden", b.dataset.rate !== "all" && !cnt[b.dataset.rate]); });
            // 13 Dec 2026 (Mohamed): changing the currency keeps the choices. A product type or a rate nature that
            // the new currency still carries stays selected; one that has nothing there falls back to «الكل».
            const _prevType = state.selectedType, _prevRate = state.selectedRate;
            const _keepType = (_prevType && _prevType !== "all" && cnt[_prevType] > 0) ? _prevType : "all";
            const _keepRate = (_prevRate && _prevRate !== "all" && cnt[_prevRate] > 0) ? _prevRate : "all";
            state.selectedType = _keepType; state.selectedRate = _keepRate;
            document.querySelectorAll(".filter-type-btn,.filter-rate-btn").forEach(b => {
                const on = b.dataset.type ? b.dataset.type === _keepType : b.dataset.rate === _keepRate;
                b.classList.toggle("active", on); b.classList.toggle("bg-bordeaux", on); b.classList.toggle("text-white", on);
                b.classList.toggle("border-bordeaux", on); b.classList.toggle("shadow-sm", on);
                b.classList.toggle("bg-gray-50", !on); b.classList.toggle("text-gray-700", !on); b.classList.toggle("border-gray-200", !on);
            });
            if (!initial) { renderProducts(); renderFunds(); renderOtherFunds(); renderUnverified(); }
        }

        const state = {
            selectedType: "all",
            selectedRate: "all",
            // 13 Dec 2026 (Mohamed, via main): the page opens on no bank at all - the list shows
            // «اختر البنك من هنا» and the walkthrough box holds the area until a bank is chosen.
            selectedBank: "ALL",
            selectedMode: "all",
            amount: 0
        };

        // 6 Dec 2026 (Mohamed): Arabic-Indic (٠١٢٣٤٥٦٧٨٩) and Extended Arabic-Indic (۰۱۲۳۴۵۶۷۸۹) digits are read
        // like Latin ones, and so are the Arabic thousands and decimal separators. Typing an amount on an
        // Arabic keyboard used to read as zero.
        function arDigits(raw) {
            return String(raw == null ? "" : raw)
                .replace(/[\u0660-\u0669]/g, ch => String(ch.charCodeAt(0) - 0x0660))
                .replace(/[\u06F0-\u06F9]/g, ch => String(ch.charCodeAt(0) - 0x06F0))
                .replace(/[\u066B]/g, ".")
                .replace(/[\u066C]/g, ",");
        }
        window.arDigits = arDigits;

        function parseAmount(raw) {
            // 21 Dec 2026 (correction 16): the old version kept digits only, so «100.50» was read as
            // 10050. One decimal point now survives; a point that groups thousands («100.000») is dropped.
            let s = arDigits(raw).replace(/[^\d.,]/g, "");
            const dots = (s.match(/\./g) || []).length;
            if (dots > 1) {
                const last = s.lastIndexOf(".");
                s = s.slice(0, last).replace(/\./g, "") + s.slice(last);
            } else if (dots === 1 && s.indexOf(",") < 0 && /^\d{1,3}(\.\d{3})+$/.test(s)) {
                s = s.replace(/\./g, "");
            }
            const n = Number(s.replace(/,/g, ""));
            return Number.isFinite(n) ? n : 0;
        }

        function fmtEgp(n) {
            return Number(n).toLocaleString("en-US");
        }

        // 9 Dec 2026: a minimum written in words ("مليون جم", "2.5 مليون", "10 آلاف") carried no digits,
        // so productMinimum returned null and those products sorted as if they had no minimum at all —
        // a 1,000,000-minimum certificate showed up first when the visitor typed 100,000. Read minValue
        // (the numeric restatement stored next to minAmount) and fall back to reading the words.
        const MIN_UNIT = { "مليون": 1000000, "ملايين": 1000000, "ألف": 1000, "آلاف": 1000 };
        function wordsMinimum(raw) {
            const t = String(raw || "");
            if (/بدون\s+حد\s+أدنى|لا\s+يوجد\s+حد\s+أدنى/.test(t)) return 0;
            const m = t.match(/([\d.,]+)?\s*(مليون|ملايين|ألف|آلاف)/);
            if (!m) return null;
            const mult = m[1] ? Number(m[1].replace(/,/g, "")) : 1;
            const v = mult * MIN_UNIT[m[2]];
            return Number.isFinite(v) ? v : null;
        }
        function productMinimum(item) {
            const nv = item.minValue;
            if (nv !== null && nv !== undefined && nv !== "" && Number.isFinite(Number(nv))) return Number(nv);
            const m = String(item.minAmount || "").match(/\d[\d,]{2,}/);
            if (m) {
                const n = Number(m[0].replace(/,/g, ""));
                if (Number.isFinite(n)) return n;
            }
            return wordsMinimum(item.minAmount);
        }

        function modeCounts() {
            // 18 Dec 2026 (Mohamed, via main): this row sits beside the site total, so it counts the same
            // products the site counts (every currency), never just the ones on screen. Same source as
            // kbTotals(): the union of the loaded data, so the two numbers cannot drift apart again.
            const c = { all: 0, conv: 0, isl: 0 };
            const seen = new Set();
            const add = kb => {
                if (!kb) return;
                (kb.products || []).forEach(p => {
                    if (!p || !p.id || p.unverified || p.discontinued || seen.has(p.id)) return;
                    seen.add(p.id);
                    if (state.selectedBank !== "ALL" && p.bankId !== state.selectedBank) return;
                    c.all++; if (p.islamic) c.isl++; else c.conv++;
                });
            };
            add(KB_EGP); add(USD_DATA); if (FX_DATA) Object.values(FX_DATA).forEach(add); add(KNOWLEDGE_BASE);
            return c;
        }
        function syncModeUI() {
            const wrap = document.getElementById("mode-wrap"); if (!wrap) return;
            const c = modeCounts(), both = c.conv > 0 && c.isl > 0;
            if (!both) state.selectedMode = "all";
            wrap.classList.toggle("hidden", !both);
            if (!both) return;
            const ml = document.getElementById("mode-label"); if (ml) ml.textContent = state.selectedBank === "ALL" ? "نوع المعاملات (في كل البنوك):" : "نوع المعاملات لدى هذا البنك:";
            const opts = [["all", "الكل", c.all], ["conventional", "نمطي", c.conv], ["islamic", "إسلامي", c.isl]];
            document.getElementById("mode-buttons").innerHTML = opts.map(o => `<button type="button" data-mode="${o[0]}" aria-pressed="${state.selectedMode === o[0]}" style="min-width:0;overflow-wrap:anywhere;letter-spacing:-0.2px" class="mode-btn text-xs sm:text-xs font-extrabold py-2 px-2 rounded-xl border transition ${state.selectedMode === o[0] ? "bg-bordeaux text-white border-bordeaux shadow-sm" : "bg-gray-50 text-gray-700 border-gray-200 hover:bg-gray-100"}"><span>${o[1]}</span> <bdi class="opacity-80">(${o[2]})</bdi></button>`).join("");
            document.querySelectorAll(".mode-btn").forEach(b => b.addEventListener("click", () => { resetPaintShown(); state.selectedMode = b.dataset.mode; renderProducts(); }));
        }
        // 21 Dec 2026 (main, on Mezo's re-check - item 2): a certificate that pays 22% then 17% then 12% must rank
        // by the average the card itself shows (17.00%), not by its first-year headline - the /certificates list
        // already does this from termAvgRate, but the client data carries no termAvgRate, so the grid fell back to
        // the headline and put it above flat 21% products. Only year-labelled tiers count; balance bands do not.
        function tierYearAverage(item) {
            const a = Number(item.termAvgRate);
            if (item.termAvgRate !== null && item.termAvgRate !== undefined && Number.isFinite(a)) return a;
            const ts = item.tiers || [];
            if (ts.length < 2) return null;
            const vals = [];
            for (const t of ts) {
                if (!/السنة|^\s*year/i.test(String(t.label || ''))) return null;
                const m = String(t.rate || '').match(/\d+(?:\.\d+)?/);
                if (!m) return null;
                vals.push(parseFloat(m[0]));
            }
            return vals.reduce((x, y) => x + y, 0) / vals.length;
        }
        function rankRate(item) {
            { const h = termHitRate(item); if (h !== null) return h; }
            if (item.headlineRate === null || item.headlineRate === undefined || !Number.isFinite(Number(item.headlineRate))) return -1;
            const a = tierYearAverage(item);
            return a !== null ? a : Number(item.headlineRate);
        }

        // 21 Dec 2026 (Mohamed, via main): the grid is ordered by the rate of the amount band the visitor
        // typed, not by the product's top published rate, and the gold frame marks the same basis - so the
        // card that looks best is the one that actually pays best for that amount. With no amount typed the
        // order stays the top published rate, and the counter says so.
        let RANK_AT = { amt: null, map: {} };
        // 21 Dec 2026 (main, on Mezo's re-check - item 1): a product whose band at the typed amount pays 0.00% or
        // publishes no figure for it has no basis to rank on, so it leaves the ranked list the same way a product
        // with no published basis does - instead of sitting in the 18% zone because it fell back to its headline.
        function rankNoBasisAt(item) {
            if (!state.amount) return false;
            const BL = bandList(item);
            if (!BL || !BL.list || !BL.list.length) return false;
            const hit = pickBand(BL.list, state.amount);
            if (!hit || !hit.t) return false;
            const txt = String(hit.t.rate == null ? '' : hit.t.rate).trim();
            if (!txt) return true;
            const r = singleRate(hit.t);
            if (r === null || r === undefined || !Number.isFinite(Number(r))) return true;
            return Number(r) === 0;
        }
        function rankRateAt(item) {
            if (rankNoBasisAt(item)) return -1;
            if (!state.amount) return rankRate(item);
            if (RANK_AT.amt !== state.amount) RANK_AT = { amt: state.amount, map: {} };
            if (Object.prototype.hasOwnProperty.call(RANK_AT.map, item.id)) return RANK_AT.map[item.id];
            let v = null;
            try {
                const e = expectedReturn(item, state.amount);
                if (e && e.rate !== null && e.rate !== undefined && Number.isFinite(Number(e.rate))) v = Number(e.rate);
            } catch (err) { v = null; }
            if (v === null) {
                // 21 Dec 2026 (main, round 2): a savings account whose return the calculator cannot compute still
                // has a published rate for the band the amount falls in - that is the figure the card shows, so it
                // is the figure the grid sorts on.
                const _BL = bandList(item);
                const _hit = (_BL && state.amount) ? pickBand(_BL.list, state.amount) : null;
                // 22 Dec 2026 (Mohamed, via main, on Mezo's third pass): an amount below the first published band
                // is ranked at 0 when the bank itself says so - SAIB prints «أقل من 1,500,000 جم: 0.00% (لا يُحتسب
                // عائد)» - and at the first band's rate when the bank prints no such rule (CIB WellSavers pays its
                // base 8.00% from the first band). Either way the top published figure is never used: that floated
                // SAIB EXCELLENCE DAILY to row 17 at an amount it earns nothing on.
                let _band = _hit && _hit.t ? _hit.t : null;
                if (!_band && _BL && state.amount) {
                    const _sorted = _BL.list.slice().sort((x, y) => x.lo - y.lo);
                    if (_sorted.length && state.amount < _sorted[0].lo) {
                        // 22 Dec 2026 (Mohamed, via main, on Mezo's fourth pass): an amount below the first
                        // published band earns nothing, so it goes to the very end of the list - below the
                        // products that publish no figure at all. -2 keeps that group last; the card prints
                        // «لا عائد على هذا المبلغ» from its own band check, not from this number.
                        v = -2;
                    }
                }
                const _m = _band ? String(_band.rate || "").match(/\d+(?:\.\d+)?/) : null;
                if (v === null && _m) v = parseFloat(_m[0]);
            }
            if (v === null) v = rankRate(item);
            RANK_AT.map[item.id] = v;
            return v;
        }
        function rankCompare(a, b) {
            if (state.amount) {
                const an = rankNoBasisAt(a), bn = rankNoBasisAt(b);
                if (an !== bn) return an ? 1 : -1;
                const am = productMinimum(a), bm = productMinimum(b);
                const aBelow = am !== null && state.amount < am;
                const bBelow = bm !== null && state.amount < bm;
                if (aBelow !== bBelow) return aBelow ? 1 : -1;
            }
            return rankRateAt(b) - rankRateAt(a);
        }

        function rankBasisText(item) {
            if (item.rankNote) return item.rankNote;
            // 21 Dec 2026 (Mohamed, via main): with an amount typed the basis is the band that amount falls in.
            if (state.amount) {
                const BLb = bandList(item);
                const hitb = BLb ? pickBand(BLb.list, state.amount) : null;
                if (hitb && hitb.t && /\d/.test(String(hitb.t.rate))) return `أساس الترتيب: معدل الشريحة التي يقع فيها مبلغك (${hitb.t.label})`;
            }
            if (item.basisUnknown) return "أساس الترتيب: النسبة المعلنة كما وردت في المصدر — البنك لا يحدد هل هي سنوية أم عن كامل المدة";
            // 21 Dec 2026 (main): one source for the number. The card and the ranking both read
            // tierYearAverage, so the figure the reader sees is the figure the grid sorts on.
            const _avg = tierYearAverage(item);
            if (_avg !== null) {
                return `أساس الترتيب: متوسط العائد على مدة الشهادة = ${Number(_avg).toFixed(2)}% (متوسط معدلات السنوات ${item.tiers ? item.tiers.length : ""})`;
            }
            if (item.rateType === "variable" && item.category === "certificates") {
                return "أساس الترتيب: العائد الحالي (متغير). متوسط العائد على المدة: غير متاح في المصدر";
            }
            if (item.tiers && item.tiers.length > 1) {
                return "أساس الترتيب: أعلى معدل معلن (يختلف حسب الشريحة أو المدة). متوسط العائد: غير متاح في المصدر";
            }
            if (item.rateType === "variable") {
                return "أساس الترتيب: أعلى معدل معلن (متغير). متوسط العائد: غير متاح في المصدر";
            }
            return "أساس الترتيب: عائد ثابت طوال المدة";
        }

        function rate0(item) { return Number(item.headlineRate); }
        function investStep(item, min) {
            const t = String(item.minAmount || "");
            if (/مضاعفات(?:ها)?\s*(?:ال)?ألف/.test(t)) return 1000;
            if (/مضاعفات\s*مليون/.test(t)) return 1000000;
            let m = t.match(/مضاعفات(?:ها)?\s*([\d,]{3,})/);
            if (m) return Number(m[1].replace(/,/g, ""));
            if (/ومضاعفاتها/.test(t) && min) return min;
            return null;
        }
        const TIER_SEL = {}, TIER_OPEN = {};
        // 23 Dec 2026 (Mohamed, via main): every render re-read the same tier labels - 585 products x ~5 rows,
        // each row running a dozen regexes. The verdict for a row never changes, so it is worked out once.
        const TIER_KIND_CACHE = new WeakMap();
        function tierKind(t) {
            if (!t || typeof t !== "object") return tierKindRaw(t);
            const hit = TIER_KIND_CACHE.get(t);
            if (hit !== undefined) return hit;
            const k = tierKindRaw(t);
            TIER_KIND_CACHE.set(t, k);
            return k;
        }
        function tierKindRaw(t) {
            const l = String(t.label || "").trim();
            if (/السنة (الأولى|الثانية|الثالثة)/.test(l)) return "year";
            // 23 Dec 2026 (Mohamed, via main): «صرف شهري — شهادة الوكالة (حد أدنى 100,000 جم)» opens with a
            // payout frequency; the parenthetical minimum made it read as an amount band, so the card asked for
            // a term it had already published. A leading frequency word decides the row, before the band tests.
            if (/^(?:صرف |عائد )?(يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)(?=\s|—|\(|$)/.test(l)) return "payout";
            if (/جم|شريحة|أكثر من|فأكثر|دولار/.test(l)) return "band";
            // 28 Dec 2026 (Mohamed, via main): a band printed as a bare dash range («100,001 – 1,000,000») has no
            // amount word and no four-digit run, so it came out with no kind at all and the card lost its bands
            // while its own table listed them. A pure dash range of amounts is a band.
            if (/^\s*(?:من\s+)?[\d.,]+\s*(?:جم|جنيه|دولار)?\s*[–—−-]\s*[\d.,]+\s*(?:جم|جنيه|دولار)?\s*$/.test(l)) return "band";
            // 5 Dec 2026: any label the band reader can parse is a band, whatever its wording
            // ("فوق 10 آلاف حتى 50 ألف", "من 1,000 حتى 49,999", "3 أشهر (أقل من مليون)").
            // Guard: the label must carry a real amount word or a 4+ digit number, so tenor ranges
            // like "من 6 إلى 12 شهراً" stay tenors.
            if (/(ألف|آلاف|مليون|ملايين|جم|جنيه|دولار|\d{4,})/.test(l)) { try { if (bandRange(l)) return "band"; } catch (e) {} }
            if (/^من\s+(?:[\d.,]{4,}|[\d.,]+\s*(?:ألف|آلاف|مليون)|مليون|ألف)\s*(?:جم|جنيه|دولار)?\s*(?:إلى|حتى)/.test(l)) return "band";
            // 22 Dec 2026 (Mohamed, via main): «أسبوعي» is a payout frequency. It used to fall through to the
            // tenor reader below (it contains «أسبوع»), so a weekly certificate was computed as a 7-day term.
            if (/^(صرف )?(يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي|عند الاستحقاق)$/.test(l)) return "payout";
            // 13 Dec 2026 (Mohamed, on «شهادة القمة»): the certificate publishes its two payout choices as
            // «عائد شهري» and «عائد ربع سنوي». The first was read as a tenor (it contains «شهر») and the second
            // as nothing at all, so only one row reached the card. Both are payout frequencies.
            if (/^(?:صرف |عائد )(يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)$/.test(l)) return "payout";
            if (/^عائد (يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)\s*\([^)]*\)$/.test(l)) return "payout";
            // 15 Dec 2026 (Mohamed): AAIB prints its payout choices as «صرف شهري (سعر الكوريدور + 0.50%)».
            // The parenthesis made it read as a tenor, so the row never became a payout pick.
            if (/^(?:صرف|عائد) (يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)\s*\([^)]*\)$/.test(l)) return "payout";
            // 14 Dec 2026 (Mohamed, on the NBK variable certificate): the bank publishes the row as
            // «3 سنوات — صرف شهري», a term followed by the payout cycle. It was read as a tenor, so the card
            // showed one row per term and dropped the quarterly and semi-annual choices.
            if (/(?:^|[—–\-\/])\s*(?:صرف|عائد)?\s*(يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)\s*$/.test(l)) return "payout";
            // 28 Dec 2026 (Mohamed, via main): «3 أسابيع» carries the plural «أسابيع», which the tenor test did not
            // list, so the row fell out of the term list and the calculator never offered a three-week term.
            if (/أسبوع|أسابيع|شهر|شهور|شهرًا|سنة/.test(l)) return "tenor";
            if (/^\s*\d+\s*(يوم|أيام|يوماً)(?!.*\(من)/.test(l)) return "tenor";
            return null;
        }
        // 5 Dec 2026 (Mohamed): CIB publishes its savings rate per customer segment, not per amount band.
        // The reader picks the segment, and the amount band stays automatic (the row the amount qualifies
        // for keeps its «شريحتك» mark). Everything else about the card is unchanged.
        // 13 Dec 2026 (Mohamed, via main): Banque Misr writes its customer segments as
        // «عملاء Private — حد أدنى 500,000 جم», so the segment name is not at the start of the label.
        function segTier(item, t) {
            if (!item.segmentPick) return false;
            // 19 Dec 2026 (Mohamed): CIB publishes the same segments as «شريحة Prime». Without stripping that
            // prefix those rows stayed amount bands, so the card decided the segment from the amount instead of
            // asking the visitor. The segment name is what the bank publishes; nothing else about it changes.
            const l = String((t && t.label) || "").trim().replace(/^عملاء\s+/, "").replace(/^شريحة\s+/, "");
            return /^(myCIB|Prime|Plus|Wealth|Exclusive Wealth|Private|Elite|VIP|Individual)\b/.test(l);
        }
        function segFloor(t) { try { const r = bandRange(String((t && t.label) || "")); return r ? r.lo : null; } catch (e) { return null; } }
        // 19 Dec 2026 (Mohamed, via main): the customer segment is the visitor's own, so the card asks for it
        // instead of fixing one segment's rate on everyone. The name shown is the bank's own published name
        // (Prime / Plus / Wealth / Exclusive Wealth / Private / Elite / VIP / myCIB), with the prefix and the
        // minimum-balance tail trimmed; the full published label stays in the table below the box.
        function segRowsOf(item) { return (item.tiers || []).map((t, i) => ({ t: t, i: i })).filter(x => segTier(item, x.t)); }
        function segName(t) {
            return String((t && t.label) || "").trim()
                .replace(/^عملاء\s+/, "").replace(/^شريحة\s+/, "")
                .replace(/\s*\((?:من|حد أدنى)[^)]*\)\s*$/, "")
                .split(/\s+[—–-]\s+/)[0].trim();
        }
        // 19 Dec 2026 (main, on Mohamed's instruction): no segment is assumed. A figure printed on one segment
        // would read as "this is your return" when we do not know the visitor's segment, so the box asks first
        // and shows a number only after the pick.
        function segSelIdx(item) { return TIER_SEL[item.id]; }
        // 15 Dec 2026 (Mohamed): a rate the bank publishes as a corridor formula is computed from the
        // announced corridor rate plus/minus the published margin. A number the bank prints itself always
        // wins over any arithmetic here. The card keeps the formula exactly as the bank wrote it.
        function corridorOf(text) {
            const t = String(text || "");
            if (!/كوريدور|سعر\s*ال?إيداع|إيداع\s*ال?مركزي/.test(t)) return null;
            if (/SOFR|CONIA|لليلة واحدة|overnight/i.test(t)) return null;   // different reference rate
            const cr = (typeof KNOWLEDGE_BASE !== "undefined" && KNOWLEDGE_BASE && KNOWLEDGE_BASE.cbeRates) ? KNOWLEDGE_BASE.cbeRates : null;
            const base = cr ? Number(cr.deposit) : NaN;
            if (!Number.isFinite(base) || base <= 0) return null;
            const mm = t.match(/([+\-\u2212])\s*(\d+(?:\.\d+)?)\s*%/);
            const margin = mm ? (mm[1] === "+" ? 1 : -1) * parseFloat(mm[2]) : 0;
            const rate = Math.round((base + margin) * 100) / 100;
            if (!(rate > 0)) return null;
            const asOf = (cr && cr.asOf) || "";
            const formula = (mm ? base.toFixed(2) + "% " + (margin > 0 ? "+" : "\u2212") + " " + Math.abs(margin).toFixed(2) + "%"
                                : base.toFixed(2) + "%") + (asOf ? " \u00b7 \u0643\u0648\u0631\u064a\u062f\u0648\u0631 \u0627\u0644\u0625\u064a\u062f\u0627\u0639 \u0627\u0644\u0645\u0639\u0644\u0646 " + asOf : "");
            return { rate: rate, base: base, margin: margin, asOf: asOf, formula: formula };
        }
        // A number the bank prints (a leading "X%" or "= X%") is used as printed; only a pure formula is computed.
        function rateFromText(text) {
            const t = String(text || "");
            let m = t.match(/=\s*(\d+(?:\.\d+)?)\s*%/);
            if (m) return { rate: parseFloat(m[1]), printed: true };
            m = t.match(/^\s*(\d+(?:\.\d+)?)\s*%/);
            if (m) return { rate: parseFloat(m[1]), printed: true };
            const c = corridorOf(t);
            if (c) return { rate: c.rate, printed: false, corridor: c };
            return null;
        }
        // 16 Dec 2026 (Mohamed): the calculator works in the product's own currency, so every card needs the
        // currency it is priced in. The data carries `currency` for the fx sets; for a card whose name states it,
        // the name decides.
        const CUR_BY_NAME = [[/أسترالي|استرالي/, "aud"], [/إسترليني|استرليني/, "gbp"], [/يورو/, "eur"], [/درهم/, "aed"], [/ريال/, "sar"], [/دولار/, "usd"]];
        function fmtRate(r) {
            const n = Number(r);
            if (!Number.isFinite(n)) return String(r);
            return String(parseFloat(n.toFixed(5)));
        }
        function prodCur(item) {
            const c = String((item && item.currency) || "").toLowerCase();
            if (c && CURRENCIES[c]) return c;
            const n = String((item && item.name) || "") + " " + String((item && item.subtitle) || "");
            // 16 Dec 2026: an account that takes both pounds and a foreign currency (BM Hewalty, QNB short
            // deposits) is a pound product that also accepts the other currency - it is not priced in dollars.
            if (/جنيه مصري|بالجنيه المصري/.test(n) && /دولار|يورو|إسترليني|استرليني/.test(n)) return "egp";
            for (const [re, code] of CUR_BY_NAME) if (re.test(n)) return code;
            return "";
        }
        function isFxProduct(item) {
            const n = String((item && item.name) || "");
            if (/بالدولار|باليورو|بالجنيه الإسترليني|بالاسترليني|بالجنيه الاسترليني/.test(n)) return true;
            // 15 Dec 2026 (Mohamed): a name that simply says «اليورو» or «الدولار» is a foreign-currency product
            // too ("حساب استثمار اليورو", "شهادة اليورو Exclusive") and must not be computed in EGP.
            return /(?:^|[\s(—-])(?:ال)?(?:دولار|يورو|إسترليني|استرليني|دولار أمريكي|جنيه إسترليني)(?:[\s)—-]|$)/.test(n);
        }
        // 16 Dec 2026 (Mohamed): the calculator asks which payout frequency the visitor wants and computes on
        // that frequency's published rate. PAY_SEL keeps the choice per product. The default is the frequency
        // the bank's own headline number belongs to; if that is ambiguous, the first frequency the bank prints.
        const PAY_SEL = {};
        // 22 Dec 2026 (Mohamed, via main): a weekly payout was not in the code table, so «أسبوعي» fell through
        // to the tenor reader and became a 7-day term - a 3-year 21% certificate printed one week's money as
        // the whole-term total (100,000 -> 403 instead of 63,000). Weekly is a payout frequency like the rest.
        const PAY_CODE = { "يومي": "d", "أسبوعي": "w", "شهري": "m", "ربع سنوي": "q", "نصف سنوي": "s", "سنوي": "y" };
        const PAY_AR = { d: "يومي", w: "أسبوعي", m: "شهري", q: "ربع سنوي", s: "نصف سنوي", y: "سنوي" };
        const PAY_ENW = { d: "Daily", w: "Weekly", m: "Monthly", q: "Quarterly", s: "Semi-annual", y: "Annual" };
        const PAY_ORDER = ["d", "w", "m", "q", "s", "y"];
        function payCodeOfRow(t) {
            const l = String((t && t.label) || "").replace(/^(?:صرف|عائد)\s+/, "").replace(/\s*\([^)]*\)\s*$/, "").trim();
            if (PAY_CODE[l]) return PAY_CODE[l];
            // 23 Dec 2026 (Mohamed, via main): the row names its family after the frequency («شهري — شهادة
            // الوكالة»), so the code is the first published frequency word, not the whole label.
            const m = l.match(/^(يومي|أسبوعي|شهري|ربع سنوي|نصف سنوي|سنوي)(?=\s|—|\(|$)/);
            return m ? (PAY_CODE[m[1]] || null) : null;
        }
        // Highest published rate per frequency across every row of the card: the bank's own numbers, nothing added.
        // 16 Dec 2026: some cards print only part of their published frequency table on the card itself. The
        // bank's full table lives in payTable (same bands, every frequency it prints) and is used by the
        // calculator only, so the card keeps exactly the wording it had.
        function payTableRate(item, tierLabel, F) {
            const pt = item.payTable; if (!pt || !pt.length || !F) return null;
            const i = (item.tiers || []).findIndex(t => String(t.label) === String(tierLabel));
            const row = (i >= 0 && pt[i]) ? pt[i] : (pt.find(r => String(r.label) === String(tierLabel)) || null);
            if (!row || !row.rates) return null;
            const v = row.rates[F];
            return (v === undefined || v === null) ? null : Number(v);
        }
        function payRateMap(item) {
            const out = {};
            (item.tiers || []).forEach(t => {
                const rs = tierRates(t); if (!rs) return;
                rs.forEach(x => { const c = PAY_CODE[x.k]; if (c && (out[c] === undefined || x.r > out[c])) out[c] = x.r; });
            });
            (item.payTable || []).forEach(r => Object.keys(r.rates || {}).forEach(c => {
                const v = Number(r.rates[c]);
                if (Number.isFinite(v) && (out[c] === undefined || v > out[c])) out[c] = v;
            }));
            return out;
        }
        // rows  = the card publishes one row per payout frequency (the row itself is the choice)
        // rates = one row carries a rate per frequency; same = one published rate, several payout cycles
        function payOptions(item) {
            const payRows = (item.tiers || []).map((t, i) => ({ t: t, i: i })).filter(x => tierKind(x.t) === "payout" && payCodeOfRow(x.t));
            if (payRows.length >= 2) {
                // 23 Dec 2026 (Mohamed, via main): a card can publish the same frequency twice for two families
                // (Wakala from 100,000 / Prosper from 1,000). The row that applies to the amount is the one with
                // the highest published minimum the amount still reaches.
                const amt = Number(state.amount) || 0;
                const byCode = {};
                payRows.forEach(x => {
                    const c = payCodeOfRow(x.t); if (!c) return;
                    const mn = Number((item.tierMin || {})[x.t.label]) || 0;
                    const cur = byCode[c];
                    const fits = !mn || !amt || amt >= mn;
                    if (!cur) { byCode[c] = { code: c, i: x.i, mn: mn, fits: fits }; return; }
                    if (fits && (!cur.fits || mn > cur.mn)) byCode[c] = { code: c, i: x.i, mn: mn, fits: fits };
                    else if (!cur.fits && !fits && mn < cur.mn) byCode[c] = { code: c, i: x.i, mn: mn, fits: fits };
                });
                const ordered = PAY_ORDER.filter(c => byCode[c]).map(c => ({ code: c, i: byCode[c].i }));
                if (ordered.length >= 2) return { mode: "rows", list: ordered };
                if (ordered.length === 1) return { mode: "rows", list: ordered };
            }
            const map = payRateMap(item);
            const codes = PAY_ORDER.filter(c => map[c] !== undefined);
            if (codes.length) return { mode: "rates", list: codes.map(c => ({ code: c })) };
            const pi = payoutInfo(item);
            return { mode: "same", list: PAY_ORDER.filter(c => pi.per.indexOf(c) >= 0).map(c => ({ code: c })) };
        }
        function payDefault(item) {
            const o = payOptions(item), map = payRateMap(item), h = Number(item.headlineRate);
            if (!o.list.length) return "y";
            // 23 Dec 2026 (Mohamed, via main): when the rows ARE the choices, the default is the row the card
            // computes on, so the selector and the figure can never disagree.
            if (o.mode === "rows" && o.list.length) return o.list[0].code;
            if (Number.isFinite(h) && h > 0) {
                const hits = o.list.filter(x => map[x.code] !== undefined && Math.abs(map[x.code] - h) < 1e-9);
                if (hits.length === 1) return hits[0].code;
            }
            const pi = payoutInfo(item);
            const first = PAY_ORDER.find(c => pi.per.indexOf(c) >= 0);
            if (first && o.list.some(x => x.code === first)) return first;
            return o.list[0].code;
        }
        function paySel(item) { return PAY_SEL[item.id] || payDefault(item); }
        function payLabelOf(code) { return isEN() ? PAY_ENW[code] : PAY_AR[code]; }
        // 16 Dec 2026 (main): on the English page a rate string must not carry an Arabic frequency word.
        function enRateText(t) {
            if (!isEN()) return t;
            return String(t == null ? "" : t)
                .replace(/ربع\s*سنوي/g, "quarterly")
                .replace(/نصف\s*سنوي/g, "semi-annual")
                .replace(/شهرياً|شهريا|شهري/g, "monthly")
                .replace(/سنوياً|سنويا|سنوي/g, "annual")
                .replace(/يومياً|يوميا|يومي/g, "daily")
                .replace(/عند الاستحقاق/g, "at maturity");
        }
        // 16 Dec 2026 (main): where the frequency is chosen decides what the card's «دورية الصرف» row says.
        // A card whose only choice is the payout frequency now points at the dropdown above the box; a card
        // that still picks a term (or a customer segment) in the table below keeps pointing at the table.
        function payPickWhere(item) {
            // 19 Dec 2026 (Mohamed, via main): a deposit whose payout is at maturity says so, even when the card
            // also asks the visitor to pick a term from the table - the frequency does not change with the term,
            // so pointing at the table hides the one fact the card knows.
            if (item && item.atMaturity) return isEN() ? "At maturity" : "عند الاستحقاق";
            const ts = item.tiers || [];
            const hasTermOrSeg = ts.some(t => tierKind(t) === "tenor" || segTier(item, t));
            const hasPay = ts.some(t => tierKind(t) === "payout");
            // A card that publishes payout rows always takes its frequency from the dropdown, even when it also
            // asks for a term in the table below.
            if (hasPay) return isEN() ? "chosen from the list above the expected-return box" : "حسب اختيارك من القائمة أعلى صندوق العائد";
            return isEN() ? "according to your pick in the table" : "حسب اختيارك من الجدول";
        }
        // 16 Dec 2026 (Mohamed): one line inside the expected-return box - «دورية الصرف» and a native dropdown
        // next to it. Only the frequencies the bank publishes for this card are offered.
        function paySelect(item) {
            const o = payOptions(item);
            if (o.list.length < 2) return "";
            const F = paySel(item);
            const opts = o.list.map(x => `<option value="${x.code}"${x.code === F ? " selected" : ""}>${payLabelOf(x.code)}</option>`).join("");
            return `<div class="pay-row"><label class="pay-lbl" for="pay-sel-${item.id}">${isEN() ? "Payout frequency" : "دورية الصرف"}</label><select id="pay-sel-${item.id}" class="pay-sel" onchange="payPick('${item.id}', this.value)">${opts}</select></div>`;
        }
        function payPick(id, code) {
            const item = (KNOWLEDGE_BASE.products || []).find(p => p.id === id);
            if (!item) return;
            PAY_SEL[id] = code;
            const o = payOptions(item);
            if (o.mode === "rows") { const hit = o.list.find(x => x.code === code); if (hit) { TIER_SEL[id] = hit.i; delete TERM_AUTO[id]; } }
            // 28 Dec 2026 (Mohamed, via main, «أخطاء الحاسبة كلها تصلحها وتنشرها بشكل مباشر»): switching the payout
            // used to replace only the expected-return box, so the «العائد على مبلغك» badge above it kept printing
            // the previous frequency's rate (BM Al-Qimma showed 18.75% with quarterly selected). The whole card is
            // repainted now, exactly the way termPick repaints one card instead of rebuilding the list.
            if (window.repaintCard && window.repaintCard(id)) return;
            const box = document.querySelector('[data-er="' + id + '"]');
            if (box) {
                const html = erBoxHtml(item);
                if (html) { const tmp = document.createElement("div"); tmp.innerHTML = html; const node = tmp.firstElementChild; if (node) box.replaceWith(node); }
            }
        }
        window.payPick = payPick;
        function selTier(item, i0) {
            let i = (i0 === undefined) ? TIER_SEL[item.id] : i0;
            if (i === undefined && item.tiers && item.tiers.length === 1 && !item.cumTotalPct && tierKind(item.tiers[0]) === "tenor") i = 0;
            // 22 Dec 2026 (Mezo item 15, approved by Mohamed via main): a product whose tiers are payout periods
            // (شهادة القمة: شهري 18.75 / ربع سنوي 18.85) defaulted to no selection, so the card asked the reader to
            // pick one and the big figure fell back to the top published rate. The first payout is the default and
            // the figure is computed for it as soon as an amount is typed; the picker still switches it.
            if (i === undefined && item.pickPayout && item.tiers && item.tiers.length) i = 0;
            // 23 Dec 2026 (Mohamed, via main): a card whose rows ARE the payout choices starts on the first one
            // that applies to the amount, so the box shows a figure instead of asking for a pick it can make.
            if (i === undefined && item.tiers && item.tiers.length) {
                try { const _o = payOptions(item); if (_o.mode === "rows" && _o.list.length) i = _o.list[0].i; } catch (e) {}
            }
            if (i === undefined || !item.tiers || !item.tiers[i]) return null;
            const t = item.tiers[i], kind = tierKind(t), m = String(t.rate || "").match(/\d+(?:\.\d+)?/);
            if (!kind) return null;
            const _rt = rateFromText(String(t.rate || "") + " " + String(t.label || ""));
            const r = { auto: TIER_SEL[item.id] === undefined, kind: kind, label: t.label, rateText: t.rate, rate: m ? parseFloat(m[0]) : null, per: null, months: null, days: null };
            if (_rt && (_rt.corridor || !m)) { r.rate = _rt.rate; if (_rt.corridor) r.corridor = _rt.corridor; }
            else {
                const _bm = String(t.rate || "").match(/^\s*([+\-\u2212])\s*(\d+(?:\.\d+)?)\s*%/);
                const _pc = _bm ? corridorOf(item.rateDisplay) : null;
                if (_pc) {
                    const _mg = (_bm[1] === "+" ? 1 : -1) * parseFloat(_bm[2]);
                    r.rate = Math.round((_pc.base + _mg) * 100) / 100;
                    r.corridor = { base: _pc.base, margin: _mg, asOf: _pc.asOf,
                        formula: _pc.base.toFixed(2) + "% " + (_mg > 0 ? "+" : "\u2212") + " " + Math.abs(_mg).toFixed(2) + "%" + (_pc.asOf ? " \u00b7 \u0643\u0648\u0631\u064a\u062f\u0648\u0631 \u0627\u0644\u0625\u064a\u062f\u0627\u0639 \u0627\u0644\u0645\u0639\u0644\u0646 " + _pc.asOf : "") };
                }
            }
            // 28 Dec 2026 (Mohamed, via main): some banks write the term in Arabic-Indic digits («٣ سنوات»).
            // The readers below only know 0-9, so such a row fell through to the month reader and read as one month.
            const l = String(t.label).replace(/[\u0660-\u0669]/g, function (d) { return String(d.charCodeAt(0) - 0x0660); });
            if (kind === "tenor") {
                if (/^\s*\d+\s*(يوم|أيام|يوماً)/.test(l)) r.days = parseInt(l.match(/\d+/)[0], 10);
                // 28 Dec 2026 (Mohamed, via main): every label containing «أسبوع» was read as ONE week, so
                // «أسبوعان» (14 days) and «3 أسابيع» (21 days) both collapsed to 7 days and «3 أسابيع» fell through
                // to the number reader as 3 months.
                else if (/أسبوعين|أسبوعان/.test(l)) r.days = 14;
                else if (/(\d+)\s*أسابيع/.test(l)) r.days = 7 * parseInt(l.match(/(\d+)\s*أسابيع/)[1], 10);
                else if (/أسبوع/.test(l)) r.days = 7;
                else if (/سنتان|سنتين/.test(l)) r.months = 24;
                else if (/(\d+)\s*سنوات/.test(l)) r.months = 12 * parseInt(l.match(/(\d+)\s*سنوات/)[1], 10);
                else if (/شهرين|شهران/.test(l)) r.months = 2;
                else if (/سنة/.test(l)) r.months = 12;
                else { const n = l.match(/(\d+)/); r.months = /^\s*شهر/.test(l) && !n ? 1 : (n ? parseInt(n[1], 10) : (/شهر/.test(l) ? 1 : null)); }
                if (/آخر المدة/.test(l)) r.per = []; else if (/\(شهري\)/.test(l)) r.per = ["m"];
            }
            if (kind === "payout") {
                // 15 Dec 2026 (Mohamed): «صرف شهري (سعر الكوريدور + 0.50%)» must map to the monthly frequency,
                // so the parenthetical is stripped before the lookup.
                const _pk = l.replace(/^(?:صرف|عائد)\s+/, "").replace(/\s*\([^)]*\)\s*$/, "").trim();
                r.per = {"يومي": ["d"], "شهري": ["m"], "ربع سنوي": ["q"], "نصف سنوي": ["s"], "سنوي": []}[_pk];
            }
            if (kind === "tenor") {
                const pc = (String(t.rate || "").match(/\d+(?:\.\d+)?\s*%/g) || []).length, tb = item.tenorBands;
                if (tb && pc === tb.length) {
                    const a = state.amount, bi = a ? tb.findIndex(b => (b.loIn ? a >= b.lo : a > b.lo) && a <= b.hi) : -1;
                    if (bi < 0) { r.rate = null; r.naWhy = !a ? "multi" : (a < tb[0].lo ? "below" : "above"); }
                    else r.rate = parseFloat(String(t.rate).match(/\d+(?:\.\d+)?/g)[bi]);
                } else if (pc > 1) { r.rate = null; r.naWhy = "multi"; }
                const rg = l.match(/^(.*?)\s*(وأقل من|و أقل من|حتى أقل من|حتى)\s*(.*)$/);
                if (rg) { const lo = durFrac(rg[1]), hi = durFrac(rg[3]); if (lo !== null && hi !== null) { r.fracLo = lo; r.fracHi = hi; r.hiExcl = /أقل/.test(rg[2]); } }
            }
            return r;
        }
        function durFrac(s) {
            s = String(s).trim(); let m;
            if ((m = s.match(/(\d+)\s*(يوم|أيام|يوماً)/))) return parseInt(m[1], 10) / 365;
            if (/أسبوعين|أسبوعان/.test(s)) return 14 / 365;
            if ((m = s.match(/(\d+)\s*أسابيع/))) return 7 * parseInt(m[1], 10) / 365;
            if (/أسبوع/.test(s)) return 7 / 365;
            if ((m = s.match(/(\d+)\s*(سنوات|سنة)/))) return parseInt(m[1], 10);
            if (/سنتين|سنتان/.test(s)) return 2;
            if (/سنة/.test(s)) return 1;
            if ((m = s.match(/(\d+)\s*(شهور|شهرًا|شهر)/))) return parseInt(m[1], 10) / 12;
            if (/شهرين/.test(s)) return 2 / 12;
            if (/شهر/.test(s)) return 1 / 12;
            return null;
        }
        function termMonths(item) {
            const d = String(item.duration || "").trim(); let m;
            if ((m = d.match(/^(\d+)\s*(سنوات|سنة)$/))) return 12 * parseInt(m[1], 10);
            if (/^سنة$/.test(d)) return 12;
            if (/^سنتان$|^سنتين$/.test(d)) return 24;
            if ((m = d.match(/^(\d+)\s*(شهور|شهرًا|شهر)$/))) return parseInt(m[1], 10);
            return null;
        }
        // 19 Dec 2026 (Mohamed): a deposit the bank publishes without a payout frequency pays at maturity, so the
        // card must show the money for the whole term. The published duration is written in many forms ("أسبوع",
        // "شهر", "شهرين", "ثلاثة أشهر", "6 أشهر"), so this reader understands them; it is only used for a card
        // marked atMaturity, which keeps every other card's figure exactly as it is.
        function termMonthsWide(item) {
            const d = String(item.duration || "").trim().replace(/\s+/g, " ");
            const W = { "أسبوع": 7 / 30, "أسبوعان": 14 / 30, "شهر": 1, "شهران": 2, "شهرين": 2,
                        "ثلاثة أشهر": 3, "أربعة أشهر": 4, "خمسة أشهر": 5, "ستة أشهر": 6, "تسعة أشهر": 9 };
            if (W[d] !== undefined) return W[d];
            let m;
            if ((m = d.match(/^(\d+)\s*(أيام|يوم)$/))) return parseInt(m[1], 10) / 30;
            if ((m = d.match(/^(\d+)\s*(أسابيع|أسبوع)$/))) return 7 * parseInt(m[1], 10) / 30;
            // both spellings of the tanween appear in the data: "شهرًا" and "شهراً"
            if ((m = d.match(/^(\d+)\s*(أشهر|شهور|شهرًا|شهراً|شهر)$/))) return parseInt(m[1], 10);
            return termMonths(item);
        }
        function termTierCount(item) {
            return (item.tiers || []).filter(t => { const k = tierKind(t); return k !== "year" && k !== "payout" && /أسبوع|يوم|أيام|شهر|شهور|شهرين|سنة|سنوات|سنتان/.test(String(t.label || "")); }).length;
        }
        function termExtra(item, T, base, rate, per) {
            const TM = termMonths(item);
            if (!TM || TM <= 12 || item.cumTotalPct || (T && (T.kind === "tenor" || T.kind === "year"))) return null;
            // 22 Dec 2026 (Mohamed, via main): the label was empty on products that carry only rateType, so a
            // fixed 3-year weekly certificate showed no total over its term. rateType is the source field.
            const yrs = TM / 12, lab = String(item.rateTypeLabel || (item.rateType === "fixed" ? "ثابت" : item.rateType === "variable" ? "متغير" : ""));
            const yt = (item.tiers || []).filter(t => tierKind(t) === "year");
            if (yt.length >= 2 && !T) { const rs = yt.map(t => (String(t.rate).match(/\d+(?:\.\d+)?/) || [null])[0]); if (rs.some(x => x === null)) return null; return { kind: "total", years: yrs, total: Math.round(base * rs.reduce((a, x) => a + parseFloat(x), 0) / 100), grad: true }; }
            if (!/^ثابت/.test(lab)) return /متغير/.test(lab) ? { kind: "var", years: yrs } : null;
            if (per.length || /يومي/.test(String(item.payout || ""))) return { kind: "total", years: yrs, total: Math.round(base * rate * yrs / 100) };
            return { kind: "na", years: yrs };
        }
        function selectTier(id, i) { termPick(id, i); }
        function payoutInfo(item) {
            const pay = String(item.payout || ""), all = pay + " " + String(item.rateTypeLabel || "");
            const per = [];
            if (/يومي/.test(pay)) per.push("d");
            if (/أسبوعي/.test(pay)) per.push("w");
            if (/شهري/.test(pay)) per.push("m");
            if (/ربع سنوي/.test(pay)) per.push("q");
            if (/نصف سنوي/.test(pay)) per.push("s");
            return { per: per, end: !per.length && /نهاية المدة|الاستحقاق|تراكمي/.test(all), prepaid: /مقدم/.test(all) };
        }
        function amtNum(s) { s = String(s).trim(); const m = s.match(/^([\d.,]+)?\s*(مليون|ملايين|ألف)?/); if (!m || (!m[1] && !m[2])) return null; let n = m[1] ? parseFloat(m[1].replace(/,/g, "")) : 1; if (m[2] === "ألف") n *= 1e3; else if (m[2]) n *= 1e6; return Number.isFinite(n) ? n : null; }
        const BAND_RANGE_CACHE = new Map();
        function bandRange(label) {
            const ck = String(label || "");
            if (BAND_RANGE_CACHE.has(ck)) return BAND_RANGE_CACHE.get(ck);
            const v = bandRangeRaw(ck);
            if (BAND_RANGE_CACHE.size < 20000) BAND_RANGE_CACHE.set(ck, v);
            return v;
        }
        function bandRangeRaw(label) {
            let l = String(label).trim(), m;
            const N = "([\\d.,]+(?:\\s*(?:مليون|ملايين|ألف|آلاف))?|مليون|ملايين|ألف|آلاف)";
            if ((m = l.match(new RegExp("شريحة\\s+" + N)))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true }; }
            l = l.split(" — ")[0];
            // 28 Dec 2026 (Mohamed, via main): «100,001 – 1,000,000», «500,000-1,000,000»,
            // «من 100,001 – 1,000,000» - a dash is the bank's "to". Both ends are inclusive, as the table reads.
            if ((m = l.match(new RegExp("^(?:من\\s+)?" + N + "\\s*" + K + "\\s*[–—−-]\\s*" + N + "\\s*" + K + "$")))) {
                const p = pair(m[1], m[2]);
                return p ? { lo: p.lo, hi: p.hi, loIn: true, hiIn: true } : null;
            }
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "\\s*(?:إلى|حتى)\\s+(أقل من\\s+)?" + N)))) { const lo = amtNum(m[1]), hi = amtNum(m[3]); return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: true, hiIn: !m[2] }; }
            if ((m = l.match(new RegExp("^أكثر من\\s+" + N + "\\s+حتى\\s+" + N)))) { const lo = amtNum(m[1]), hi = amtNum(m[2]); return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: false, hiIn: true }; }
            if ((m = l.match(new RegExp("^أكثر من\\s+" + N)))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: false, hiIn: false }; }
            if ((m = l.match(new RegExp("^" + N + "\\s*(?:جم|دولار)?\\s*(?:فأكثر|وأكثر)")))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false }; }
            return null;
        }
        // 5 Dec 2026 (Mohamed's rule, calculator only — card wording stays exactly as the bank writes it):
        // a band written "حتى Y" includes Y; a band written "أقل من Y" excludes it and Y belongs to the band
        // above; "أكثر من X" keeps an exclusive floor. When both bands include the boundary, the lower wins
        // because the caller scans the bands in ascending order and takes the first match.
        function inBand(b, a) { return (b.loIn ? a >= b.lo : a > b.lo) && (b.hiIn ? a <= b.hi : a < b.hi); }
        // 5 Dec 2026: the band an amount belongs to is always picked from the bands in ascending order, so a
        // boundary shared by two bands always lands on the lower one (Mohamed's rule). Every pick site uses it.
        function pickBand(list, a) {
            const s = (list || []).slice().sort((x, y) => x.lo - y.lo);
            const hits = s.filter(b => inBand(b, a));
            if (hits.length <= 1) return hits[0] || null;
            // 5 Dec 2026: several published segments can share the same floor and all run open-ended
            // (CIB Savers: Plus/Wealth/Exclusive/Private all start at 50,000). The customer qualifies for
            // the best one, so take the highest published rate. Contiguous ranges ("من X إلى Y") keep the
            // lower band on a shared boundary — that is the boundary rule from 3faadd81, untouched here.
            if (!hits.every(b => !Number.isFinite(b.hi))) return hits[0];
            const rateOf = b => { const m = String((b.t && b.t.rate) || "").match(/\d+(?:\.\d+)?/); return m ? parseFloat(m[0]) : -1; };
            return hits.reduce((best, b) => (rateOf(b) > rateOf(best) ? b : best), hits[0]);
        }
        const BAND_LIST_CACHE = new WeakMap();
        function bandList(item) {
            if (!item || typeof item !== "object") return bandListRaw(item);
            const hit = BAND_LIST_CACHE.get(item);
            if (hit !== undefined) return hit;
            const v = bandListRaw(item);
            BAND_LIST_CACHE.set(item, v);
            return v;
        }
        function bandListRaw(item) {
            const out = [], tiers = item.tiers || []; let mixed = false;
            tiers.forEach((t, i) => { const k = tierKind(t); if (k === "band") { const r = bandRange(t.label); if (r) out.push(Object.assign({ i: i, t: t }, r)); } else if (k) mixed = true; if (k === "band" && /—\s*(أسبوع|شهر|شهرين|\d+\s*شهور|سنة)/.test(String(t.label))) mixed = true; });
            const op = out.filter(b => b.open).sort((a, b) => a.lo - b.lo); if (!item.segmentPick) op.forEach((b, k) => { if (op[k + 1] && op[k + 1].lo > b.lo) b.hi = op[k + 1].lo; });
            // 5 Dec 2026 (Mohamed): an open-ended last band ("100 million and above") used to switch the
            // automatic band pick off entirely, so those cards showed a band instead of a figure. Only a real
            // mix of tier kinds makes the band pick ambiguous; open bands are already resolved above.
            if (!out.length) return null;
            return { list: out, mixed: mixed || out.some(b => b.open), mixedTypes: mixed, openBand: out.some(b => b.open) };
        }
        const SINGLE_RATE_CACHE = new WeakMap();
        function singleRate(t) {
            if (!t || typeof t !== "object") return singleRateRaw(t);
            const hit = SINGLE_RATE_CACHE.get(t);
            if (hit !== undefined) return hit;
            const v = singleRateRaw(t);
            SINGLE_RATE_CACHE.set(t, v);
            return v;
        }
        function singleRateRaw(t) { const m = String(t.rate || "").match(/\d+(?:\.\d+)?\s*%/g); return m && m.length === 1 ? parseFloat(m[0]) : null; }
        // 28 Dec 2026 (Mohamed, via main): a selectable row can print its own minimum in its label
        // («6 شهور (من 750,000 جم)»). Without it the calculator applied that row's rate to an amount below
        // the row's own published floor. A balance-band label («من X لأقل من Y») is not a floor for a pick.
        const ROW_FLOOR_CACHE = new WeakMap();
        function rowFloor(item, t) {
            if (!item || !t || !t.label) return null;
            const hit = ROW_FLOOR_CACHE.get(t);
            if (hit !== undefined) return hit;
            let v = null;
            const m0 = Number((item.tierMin || {})[t.label]);
            if (Number.isFinite(m0) && m0 > 0) v = m0;
            if (v === null) {
                const s = String(t.label);
                if (!/لأقل\s*من|إلى\s*أقل|حتى\s*أقل|^\s*أقل\s*من/.test(s)) {
                    const m = s.match(/(?:بحد\s*أدنى|من)\s*([\d,]{4,})\s*(?:جم|جنيه)/);
                    if (m) { const n = Number(m[1].replace(/,/g, "")); if (Number.isFinite(n) && n > 0) v = n; }
                }
            }
            ROW_FLOOR_CACHE.set(t, v);
            return v;
        }
        const TIER_RATES_CACHE = new WeakMap();
        function tierRates(t) {
            if (!t || typeof t !== "object") return tierRatesRaw(t);
            const hit = TIER_RATES_CACHE.get(t);
            if (hit !== undefined) return hit;
            const v = tierRatesRaw(t);
            TIER_RATES_CACHE.set(t, v);
            return v;
        }
        function tierRatesRaw(t) {
            const txt = String(t.rate || ""), lab = String(t.label || ""), W = "(يومي|شهري|ربع سنوي|نصف سنوي|سنوي)", out = []; let m;
            const re1 = new RegExp("(\\d+(?:\\.\\d+)?)\\s*%\\s*" + W, "g"); while ((m = re1.exec(txt))) out.push({ k: m[2], r: parseFloat(m[1]) });
            if (out.length) return out;
            const re2 = new RegExp(W + "\\s*(\\d+(?:\\.\\d+)?)\\s*%", "g"); while ((m = re2.exec(txt))) out.push({ k: m[1], r: parseFloat(m[2]) });
            if (out.length) return out;
            const nums = txt.match(/\d+(?:\.\d+)?(?=\s*%)/g), pl = lab.match(/\(([^)]*\/[^)]*)\)/);
            if (nums && pl) { const ks = pl[1].split("/").map(x => x.trim()); if (ks.length === nums.length) return ks.map((k, i) => ({ k: k, r: parseFloat(nums[i]) })); }
            return null;
        }
        // 21 Dec 2026 (main, on Mezo's re-check - item 3b): a tier row must never print «undefined». When a
        // tier carries no rate text the computed rate is used, and when there is none either the row says so
        // in the page's own language instead of leaking a JavaScript value onto the card.
        function tierRateText(t) {
            const raw = (t && t.rate !== null && t.rate !== undefined) ? String(t.rate).trim() : "";
            if (raw && raw !== "undefined" && raw !== "null") return raw;
            let r = null;
            try { r = t ? singleRate(t) : null; } catch (e) { r = null; }
            if (r !== null && r !== undefined && Number.isFinite(Number(r))) return Number(r).toFixed(2) + "%";
            return isEN() ? "Not available in the source" : "غير متاح في المصدر";
        }
        function linkedTiersHtml(item) {
            if (!item.excessRef || !item.calcMax) return "";
            const ref = (KNOWLEDGE_BASE.products || []).find(p => p.id === item.excessRef); if (!ref || !ref.tiers) return "";
            const BI = bandList(ref), a = state.amount;
            const hit = (BI && a > item.calcMax) ? (pickBand(BI.list, a) || {}).i : undefined;
            const rows = ref.tiers.map((t, i) => `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0 ${hit === i ? "bg-bordeaux-soft/70 rounded-lg px-1.5" : ""}"><span class="font-bold text-gray-700">${hit === i ? "<span class='text-bordeaux'>✓</span> " : ""}${t.label}${hit === i ? " <span class='text-[10px] font-extrabold text-bordeaux'>شريحتك</span>" : ""}</span><span class="font-extrabold text-bordeaux text-left">${tierRateText(t)}</span></div>`).join("");
            return `<div class="mt-2"><span class="text-[10px] font-extrabold text-gray-600 block mb-1">الجزء الزائد عن حد الاحتساب يُحتسب وفق شرائح التوفير المعلنة:</span><div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-200 text-xs">${rows}</div></div>`;
        }
        function excessOf(item, amount, base, F) {
            const ref = (KNOWLEDGE_BASE.products || []).find(p => p.id === item.excessRef); if (!ref) return null;
            const BI = bandList(ref); if (!BI) return null;
            const hit = pickBand(BI.list, amount); if (!hit) return null;
            const rs = tierRates(hit.t); let rate = null;
            // 16 Dec 2026 (Mohamed): the excess follows the same payout frequency the visitor picked. If the
            // reference account does not publish that frequency, no number is shown.
            if (F) {
                const pt = payTableRate(ref, hit.t.label, F);
                if (rs) { const x = rs.find(y => PAY_CODE[y.k] === F); if (x) rate = x.r; else if (pt !== null) rate = pt; }
                else if (pt !== null) rate = pt;
                if (rate === null) return { na: true, freq: F, label: hit.t.label, refName: ref.name };
            } else if (rs) { const y = rs.find(x => x.k === "سنوي") || rs[0]; rate = y.r; } else rate = singleRate(hit.t);
            if (rate === null || rate === undefined) return { na: true, freq: F, label: hit.t.label, refName: ref.name };
            const ex = Math.round((amount - base) * 100) / 100;
            return { amount: ex, rate: rate, annual: Math.round(ex * rate / 100), label: hit.t.label, refName: ref.name, freq: F };
        }
        // 23 Dec 2026 (Mohamed, via main): the same product at the same amount was recomputed on every render -
        // 838 products per keystroke. The answer is cached per product object (so a data reload starts clean) and
        // keyed by everything it depends on: the amount, the row the visitor chose, the term filter, the language.
        const ER_CACHE = new WeakMap();
        function expectedReturn(item, amount) {
            if (!amount || !item || typeof item !== "object" || !item.id) return expectedReturnRaw(item, amount);
            // 28 Dec 2026 (Mohamed, via main): the payout choice was missing from the cache key, so a product whose
            // payout is a separate dimension could hand back the previous frequency's figure from the cache.
            const k = String(amount) + "|" + (TIER_SEL[item.id] === undefined ? "-" : TIER_SEL[item.id]) + "|" + (TERM_M || 0) + "|" + (PAY_SEL[item.id] || paySel(item)) + "|" + (isEN() ? "e" : "a");
            let m = ER_CACHE.get(item);
            if (!m) { m = new Map(); ER_CACHE.set(item, m); }
            const hit = m.get(k);
            if (hit !== undefined) return hit;
            const v = expectedReturnRaw(item, amount);
            if (m.size < 40) m.set(k, v);
            return v;
        }
        function expectedReturnRaw(item, amount) {
            if (!amount) return { state: "need" };
            // 19 Dec 2026 (Mohamed): a switched-off calculator says «غير متاح في المصدر» - except an account whose published
            // rate is a real zero, where the honest line is «لا يوجد عائد على هذا الحساب».
            if (item.calcNA) {
                const _zero = (item.headlineRate !== null && item.headlineRate !== undefined && Number(item.headlineRate) === 0);
                if (_zero) return { state: "nointerest" };
                // 20 Dec 2026 (Mohamed, via main): the calculator was switched off for a product whose accrual
                // basis is not published - not for one whose bank prints a rate for each term. A term deposit
                // with a published rate per term computes from the chosen term; everything else keeps «na».
                // 20 Dec 2026 (Mohamed, via main): the calculator was switched off for a product whose accrual
                // basis is not published - not for one whose bank prints a fixed rate the visitor can select.
                // Rule: turn it on only when the rate is published and fixed for the row the visitor picks (a
                // term, an amount band, a payout frequency, or one published rate with no rows at all). Anything
                // that floats (corridor), is projected, is a ceiling with no ladder, is net of a premium, or
                // leaves the payout convention open keeps the honest «na».
                const _txt = (String(item.rateDisplay || "") + " " + JSON.stringify(item.tiers || []) + " " + (item.notes || []).join(" ")).replace(/\s+/g, " ");
                // 23 Dec 2026 (Mohamed, via main): one «يصل إلى» row used to switch the whole card off, so a
                // visitor who picked «سنة» at a published 6.50% was told «غير متاح في المصدر». The ambiguity now
                // belongs to the row: a selected row with a plain published number computes.
                const _selRow = (function () { try { return selTier(item); } catch (e) { return null; } })();
                const _rowTxt = _selRow ? (String(_selRow.label || "") + " " + String(_selRow.rateText || "")) : "";
                const _rowClear = !!_selRow && !/يصل إلى|كوريدور|استرشادي|غير منشورة|تصاعدي/.test(_rowTxt);
                const _amb = _rowClear ? false : /كوريدور|استرشادي|متوقع|يُخصم منه قسط|تحت الحساب حتى التسويات|غير منشورة|يصل إلى|تصاعدي/.test(_txt)
                    || item.basisUnknown
                    || (item.tiers || []).some(function (t) { return /يصل إلى/.test(String(t.label || "")); })
                    || (/حتى/.test(String(item.rateDisplay || "")) && !/من\s/.test(String(item.rateDisplay || "")));
            // 28 Dec 2026 (Mohamed, via main): the CBE corridor is an announced, official rate, not a guess.
            // When the knowledge base carries the overnight deposit rate, a row written as «سعر الكوريدور + 0.25%»
            // computes from it and the figure is shown with its definition.
            if (/كوريدور/.test(_txt)) {
                const _cr = (typeof KNOWLEDGE_BASE !== "undefined" && KNOWLEDGE_BASE && KNOWLEDGE_BASE.cbeRates) ? KNOWLEDGE_BASE.cbeRates : null;
                const _base = (_cr && _cr.deposit !== undefined && _cr.deposit !== null) ? Number(_cr.deposit) : null;
                const _row = (item.tiers || []).map(function (t) { return String((t && t.rate) || ""); }).find(function (x) { return /كوريدور/.test(x); }) || String(item.rateDisplay || "");
                const _mg = String(_row).match(/([+\-\u2212])\s*(\d+(?:\.\d+)?)\s*%/);
                if (_base !== null && isFinite(_base) && _base > 0) {
                    const margin = _mg ? (_mg[1] === "+" ? 1 : -1) * parseFloat(_mg[2]) : 0;
                    const rate = Math.round((_base + margin) * 100) / 100;
                    return { state: "single", rate: rate, corridor: { base: _base, margin: margin, asOf: _cr.asOf || "" } };
                }
                return { state: "na" };
            }
                if (_amb) {
                    // 29 Dec 2026 (Mohamed, via main): the corridor is announced, and some cards print the resulting
                    // annual figure beside the formula. Those compute; anything else keeps the honest «na».
                    const _rd2 = String(item.rateDisplay || "");
                    const _pm = /يصل إلى|موزع|يزيد|يُخصم/.test(_rd2) ? null : _rd2.match(/(\d+(?:\.\d+)?)\s*%/);
                    const _rc2 = /كوريدور/.test(_rd2) ? corridorOf(_rd2) : null;
                    const _mg2 = /[+\-\u2212]\s*\d/.test(_rd2);
                    if (_rc2 && Number.isFinite(_rc2.rate) && _rc2.rate > 0 && _mg2) return { state: "single", rate: _rc2.rate, corridor: _rc2 };
                    if (_pm && /سنوياً|سنويا/.test(_rd2)) {
                        const _pv = parseFloat(_pm[1]);
                        if (_pv === 0) return { state: "nointerest" };
                        return { state: "single", rate: _pv };
                    }
                    if (_rc2 && Number.isFinite(_rc2.rate) && _rc2.rate > 0) return { state: "single", rate: _rc2.rate, corridor: _rc2 };
                    return { state: "na" };
                }
                const _pubRow = (item.tiers || []).some(function (t) {
                    const k = tierKind(t);
                    if (k !== "tenor" && k !== "band" && k !== "payout") return false;
                    const m = String(t.rate || "").match(/\d+(?:\.\d+)?/);
                    return !!m && parseFloat(m[0]) > 0;
                });
                if (!_pubRow) {
                    if (!(item.tiers || []).length && Number(item.headlineRate) > 0) return { state: "single", rate: Number(item.headlineRate) };
                    return { state: "na" };
                }
            }
            const min = productMinimum(item);
            if (min && amount < min) return { state: "below", min: min };
            // 6 Dec 2026 (Mohamed): NSB writes its cumulative certificates as "18.5% تراكمي تُصرف عند
            // الاستحقاق" without saying whether that is annual or for the whole term, so any pound figure
            // would be a guess. The published rate stays; the calculation does not happen.
            if (item.basisUnknown) return { state: "basisunknown", rate: Number(item.headlineRate) };
            // 13 Dec 2026 (Mohamed, via main): a customer segment is the bank's classification of the customer,
            // not something the amount decides. Until the visitor picks one, the card shows no figure and marks
            // no row as theirs.
            // 19 Dec 2026 (Mohamed, via main): the card starts on the segment it already shows (segDefault), so
            // no figure changes before the visitor picks; the dropdown inside the box then switches it. Only a
            // product that carries no segment row at all still asks.
            // 5 Dec 2026 (Mohamed): the chosen customer segment carries its own published rate. If the balance
            // is below that segment's published floor, the official wording says the bank applies the lower
            // segment's rate automatically — so the figure stays the automatic band and the box says why.
            let SEGT = null;
            if (item.segmentPick) {
                const _si = segSelIdx(item);
                if (_si === undefined) return { state: "pickseg" };
                const st = item.tiers[_si], sm = String(st.rate || "").match(/\d+(?:\.\d+)?/), fl = segFloor(st);
                if (sm && segTier(item, st)) SEGT = { auto: false, kind: "segment", label: st.label, rateText: st.rate, rate: parseFloat(sm[0]), rates: tierRates(st), per: null, months: null, days: null, floor: fl, below: fl !== null && amount < fl };
            }
            { const ti = TIER_SEL[item.id], tt = ti !== undefined && item.tiers ? item.tiers[ti] : null, pm = tt && String(tt.rate || "").match(/(\d+(?:\.\d+)?)\s*%\s*(?:من قيمة (?:الصك|الشهادة)|عن كامل مدة الوديعة$)/); if (pm) { const fl = flatOverTerm(tt); return { state: "pctvalue", label: tt.label, pct: parseFloat(pm[1]), total: Math.round(amount * parseFloat(pm[1]) / 100), rate: fl ? fl.annual : parseFloat(pm[1]), annualized: !!fl, flat: fl }; } }
            if (item.upfrontPct) return { state: "upfront", list: item.upfrontPct.map(x => ({ label: x.label, pct: x.pct, total: Math.round(amount * x.pct / 100) })) };
            let FT = null;
            { const BI = bandList(item);
              if (BI && item.returnBy !== "maturity" && !(SEGT && !SEGT.below)) {
                const BL = BI.list, sel = TIER_SEL[item.id];
                if (sel !== undefined && !item.segmentPick) { const sb = BL.find(b => b.i === sel); if (sb && !inBand(sb, amount)) return { state: "mismatch", tier: { label: sb.t.label, rateText: sb.t.rate } }; }
                if (sel !== undefined && item.tiers[sel]) { const _fl1 = rowFloor(item, item.tiers[sel]); if (_fl1 && _fl1 > amount) return { state: "tiermin", min: _fl1 }; }
                // 5 Dec 2026: a product that publishes a single balance band (e.g. BDC Waffar "حتى 1,000,000")
                // used to compute its headline rate above that band. Same rule as the multi-band case below:
                // no published rate above the top band means no number, not the last band reused.
                if (!BI.mixedTypes && BL.length === 1 && item.returnBy !== "maturity") {
                  const only = BL[0];
                  if (!inBand(only, amount) && amount > only.hi) {
                    if (item.maxBalance) return { state: "abovemax", max: item.maxBalance };
                    if (!(item.calcMax && amount > item.calcMax)) return { state: "abovetop", top: only.hi };
                  }
                }
                if (!BI.mixedTypes && BL.length > 1) {
                  const sorted = BL.slice().sort((a, b) => a.lo - b.lo), cur = pickBand(BL, amount);
                  if (!cur && amount < sorted[0].lo && item.calcMin) return { state: "belowcalc", min: item.calcMin };
                  if (!cur && amount > sorted[sorted.length - 1].hi && item.maxBalance) return { state: "abovemax", max: item.maxBalance };
                  if (!cur && amount > sorted[sorted.length - 1].hi) return { state: "abovetop", top: sorted[sorted.length - 1].hi };
                  if (!cur) return { state: "bandna", gap: true, between: amount > sorted[0].lo };
                  const use = cur;
                  if (use) {
                    const r = singleRate(use.t), rs = r === null ? tierRates(use.t) : null;
                    // 6 Dec 2026: a band the bank publishes at 0.00% (BDC Mega Saving under 100,000) is a real
                    // published zero, not an unverified band. Say "بدون عائد" instead of "غير متاح لهذه الشريحة".
                    if (r === null && !rs && /بدون عائد|0\.00\s*%/.test(String(use.t.rate || ""))) return { state: "zero", tier: { label: use.t.label, rateText: use.t.rate, kind: "band" } };
                    // 12 Dec 2026: a band the bank publishes at 0.00% parses to a real zero (singleRate returns 0,
                    // not null), and the zero used to fall through to "غير متاح". It is a published zero.
                    if (r === 0) return { state: "zero", tier: { label: use.t.label, rateText: use.t.rate, kind: "band" } };
                    if (r !== null || rs) FT = { auto: true, kind: "bandc", label: use.t.label, rateText: use.t.rate, rate: r !== null ? r : rs[0].r, rates: rs, assumed: use !== sorted[0], per: rs ? [] : null, months: null, days: null };
                    else return { state: "bandna", auto: true, capped: !cur, tier: { label: use.t.label, rateText: use.t.rate, kind: "band" } };
                  }
                }
              } }
            if (TIER_SEL[item.id] !== undefined && item.tiers[TIER_SEL[item.id]]) { const _fl2 = rowFloor(item, item.tiers[TIER_SEL[item.id]]); if (_fl2 && _fl2 > amount) return { state: "tiermin", min: _fl2 }; }
            if (!FT && !selTier(item) && (termTierCount(item) >= 2 || item.pickPayout) && payOptions(item).mode !== "rows") return { state: "pickterm" };
            // 5 Dec 2026: a product flagged "tier" that carries no tier table (single published rate, e.g. BM
            // Kenana Momken, SCB Islamic investment quarterly) has nothing to pick; fall back to its headline.
            // 19 Dec 2026: a card that starts on a customer segment already has its tier (SEGT), so the
            // "ask for a tier" branch must not fire ahead of it.
            if (item.returnBy === "tier" && !selTier(item) && !FT && !(SEGT && !SEGT.below) && (item.tiers || []).length > 0) return { state: "tier" };
            { const T0 = (SEGT && !SEGT.below) ? SEGT : (FT || selTier(item)); if (T0 && T0.naWhy) return { state: "tenorna", tier: T0, why: T0.naWhy }; if (T0 && (T0.kind === "band" || T0.rate === null || (T0.kind === "tenor" && !T0.months && !T0.days))) return { state: "bandna", tier: T0 }; }
            if (item.returnBy === "maturity") { const u = Math.floor(amount / item.purchasePrice); if (u < 1) return { state: "below", min: item.purchasePrice }; return { state: "maturity", years: item.maturityYears, rate: rate0(item), price: item.purchasePrice, units: u, cost: u * item.purchasePrice, left: Math.round((amount - u * item.purchasePrice) * 100) / 100, total: u * (1000 - item.purchasePrice) }; }
            if (item.calcMin && amount < item.calcMin) return { state: "belowcalc", min: item.calcMin };
            // 16 Dec 2026 (Mohamed): the frequency the visitor picks decides which published rate is used, so
            // every card is computed on one and the same basis instead of whichever frequency happened to print first.
            const _PO = payOptions(item), F = paySel(item);
            let T = (SEGT && !SEGT.below) ? SEGT : (FT || selTier(item));
            if (!T && _PO.mode === "rows") { const _hit = _PO.list.find(x => x.code === F); if (_hit) T = selTier(item, _hit.i); }
            // 28 Dec 2026 (Mohamed, via main): the row that applies can carry its own published minimum; an
            // amount below it gets no rate from that row, it gets the minimum stated instead.
            if (T && (T.kind === "tenor" || T.kind === "payout")) { const _tf = rowFloor(item, (item.tiers || []).find(x => x.label === T.label)); if (_tf && amount < _tf) return { state: "tiermin", min: _tf, tier: { label: T.label, rateText: T.rateText } }; }
            // A capped account (youth savings: the youth band ends at 20,000) still computes its first part on
            // that band's published rate for the chosen frequency, even when the amount is far above it.
            if (!T && item.calcMax) {
                const _BI = bandList(item);
                if (_BI && _BI.list.length) {
                    const _top = _BI.list.slice().sort((a, b) => a.lo - b.lo).pop();
                    T = { auto: true, kind: "bandc", label: _top.t.label, rateText: _top.t.rate, rate: singleRate(_top.t), rates: tierRates(_top.t), per: null, months: null, days: null };
                }
            }
            let rate = T ? T.rate : Number(item.headlineRate);
            // 28 Dec 2026 (Mohamed, via main): a card whose single row IS the announced corridor formula has no
            // tier to select, so the figure fell back to headlineRate (null) and the card said «غير متاح في المصدر».
            // The corridor is official: it computes from the CBE overnight deposit rate in the knowledge base.
            let _corrAuto = null;
            if (!Number.isFinite(rate) || rate <= 0) {
                const _prow = (item.tiers || []).find(function (t) { return /كوريدور/.test(String((t && t.rate) || "")); });
                if (_prow) {
                    const _r2 = rateFromText(String(_prow.rate || "") + " " + String(_prow.label || ""));
                    if (_r2 && Number.isFinite(_r2.rate) && _r2.rate > 0) { rate = _r2.rate; _corrAuto = _r2.corridor || null; }
                }
            }
            // 29 Dec 2026 (Mohamed, via main): some cards publish the formula only in rateDisplay, with no tier
            // carrying it («سعر الكوريدور − 0.20% سنوياً»), and some print the resulting figure beside it
            // («20.50% (سعر الكوريدور 20.00% + 0.50%)»). Both are published bases: the corridor form computes from
            // the announced CBE rate, and a printed annual figure is used as printed.
            if (!Number.isFinite(rate) || rate <= 0) {
                const _rd = String(item.rateDisplay || "");
                const _printed = /يصل إلى|موزع|يزيد|يُخصم/.test(_rd) ? null : _rd.match(/(\d+(?:\.\d+)?)\s*%/);
                const _rc = /كوريدور/.test(_rd) ? corridorOf(_rd) : null;
                const _margin = /[+\-\u2212]\s*\d/.test(_rd);
                if (_rc && Number.isFinite(_rc.rate) && _rc.rate > 0 && _margin) { rate = _rc.rate; _corrAuto = _rc; }
                else if (_printed && /سنوياً|سنويا/.test(_rd)) {
                    const _pv2 = parseFloat(_printed[1]);
                    if (_pv2 === 0) return { state: "nointerest" };
                    rate = _pv2;
                } else if (_rc && Number.isFinite(_rc.rate) && _rc.rate > 0) { rate = _rc.rate; _corrAuto = _rc; }
            }
            if (T && F) {
                const _pt = payTableRate(item, T.label, F);
                if (T.rates && T.rates.length) {
                    const _fr = T.rates.find(x => PAY_CODE[x.k] === F);
                    if (_fr) rate = _fr.r;
                    else if (_pt !== null) rate = _pt;
                    else return { state: "freqna", tier: T, freq: F };
                } else if (_pt !== null) rate = _pt;
            }
            const _corr = (T && T.corridor) ? T.corridor : _corrAuto;
            if (!Number.isFinite(rate) || rate <= 0) {
                // 15 Dec 2026 (Mohamed): no published rate of its own but several payout rows - ask for the pick
                // instead of saying "غير متاح"; each row carries the corridor formula.
                if (!T && (item.tiers || []).filter(t => tierKind(t) === "payout").length >= 2) return { state: "pickterm" };
                return { state: "na" };
            }
            const stp = investStep(item, min); let base = amount; let why = "";
            if (stp && min) { base = min + Math.floor((amount - min) / stp) * stp; why = "step"; }
            if (item.calcMax && base > item.calcMax) { base = item.calcMax; why = "cap"; }
            if (base === amount) why = "";
            const EX = (why === "cap" && item.excessRef) ? excessOf(item, amount, base, F) : null;
            if (EX && EX.na) return { state: "freqna", tier: T, freq: F, excessNa: EX };
            return {
                segNote: SEGT ? (SEGT.below ? "" : `القطاع المختار: ${SEGT.label} (${SEGT.rateText})`) : "",
                segBelow: (SEGT && SEGT.below && T) ? `الشريحة المطبقة: ${T.label} ${Number(rate).toFixed(2)}% — ${SEGT.auto ? "شريحة" : "اختيارك"} ${segName(SEGT)} يبدأ من ${fmtEgp(SEGT.floor)} جم` : "",
                corridor: _corr, excess: EX, firstAnnual: Math.round(base * rate / 100), state: "ok", base: base, left: Math.round((amount - base) * 100) / 100, why: why, step: stp,
                rate: rate,
                annual: Math.round(base * rate / 100) + (EX ? EX.annual : 0),
                monthly: Math.round(base * rate / 1200),
                daily: EX ? null : (T && T.per ? T.per.indexOf("d") >= 0 : String(item.payout || "").indexOf("يومي") >= 0) ? (base * rate / 36500) : null,
                per: EX ? [] : ((_PO.list.length > 1 && F) ? (F === "y" ? [] : [F]) : ((T && T.per) ? T.per : payoutInfo(item).per)),
                termX: termExtra(item, T, base, rate, (T && T.per) ? T.per : payoutInfo(item).per),
                multi: null, freq: F, freqRate: rate,
                tier: T, total: T && T.kind === "tenor" ? Math.round(base * rate * (T.fracLo !== undefined ? T.fracLo : (T.days ? T.days / 365 : T.months / 12)) / 100) : null, totalHi: (T && T.kind === "tenor" && T.fracHi !== undefined) ? Math.round(base * rate * T.fracHi / 100) : null,
                cum: (!T && item.cumTotalPct) ? Math.round(base * item.cumTotalPct / 100) : null,
                cumPct: T ? null : (item.cumTotalPct || null), cumNote: item.cumNote || ""
            };
        }

        function returnCaveat(item) {
            const label = String(item.rateTypeLabel || "");
            { const T1 = selTier(item); if (T1) return T1.kind === "year" ? "عن السنة المختارة فقط" : "قبل الضرائب والمصاريف"; }
            if (item.category === "deposits" && item.tiers && item.tiers.length > 1) return "حسب المدة أو الشريحة المختارة";
            if (label.indexOf("شريحة") >= 0) return "العائد يختلف حسب الشريحة";
            if (label.indexOf("متدرج") >= 0) return "السنة الأولى فقط، وينخفض بعدها";
            if (label.indexOf("متغير") >= 0) return state_currency !== "egp" ? "المعدل متغير ويحدده البنك" : "بسعر اليوم، ويتغير مع قرار البنك المركزي";
            if (label.indexOf("تراكمي") >= 0) return "يُصرف مجمّعاً في نهاية المدة";
            { const pi = payoutInfo(item); if (pi.prepaid) return "يُدفع العائد مقدمًا"; if (pi.end) return "يُصرف في نهاية المدة"; }
            return "قبل الضرائب والمصاريف";
        }

        function filterByBank(list, nameOf) {
            if (state.selectedBank === "ALL") return list;
            const bank = KNOWLEDGE_BASE.banks[state.selectedBank];
            if (!bank) return list;
            const core = String(bank.nameAr || "").replace(/\s*\(.*\)\s*/g, "").trim();
            const idLower = String(bank.id || "").toLowerCase();
            const enLower = String(bank.nameEn || "").toLowerCase();
            return list.filter(item => {
                const n = String(nameOf(item) || "").trim();
                if (!n) return false;
                if (n === bank.nameAr) return true;
                if (core && (n.indexOf(core) >= 0 || core.indexOf(n) >= 0)) return true;
                const nl = n.toLowerCase();
                if (idLower && idLower.length > 2 && nl.indexOf(idLower) >= 0) return true;
                if (enLower && enLower.length > 3 && nl.indexOf(enLower) >= 0) return true;
                return false;
            });
        }

        function syncCbeBox() {
            if (!KNOWLEDGE_BASE.cbeNote) return;
            const cbe = KNOWLEDGE_BASE.cbeNote;
            const decisionEl = document.getElementById("cbe-decision-line");
            const nextEl = document.getElementById("cbe-next-meeting");
            const linkEl = document.getElementById("cbe-source-link");
            if (decisionEl) {
                const set = (id, v) => { const e = document.getElementById(id); if (e && v) e.textContent = v; };
                set("cbe-dec-date", "اجتماع " + cbe.decisionDate);
                set("cbe-dec-sum", cbe.changeSummary);
                set("cbe-r-dep", cbe.depositRate); set("cbe-r-len", cbe.lendingRate);
                set("cbe-r-main", cbe.mainOperationRate); set("cbe-r-disc", cbe.discountRate);
            }
            if (nextEl && cbe.nextMeeting) { nextEl.textContent = cbe.nextMeeting; nextEl.style.visibility = "visible"; }
            if (linkEl && cbe.sourceUrl) { linkEl.href = cbe.sourceUrl; linkEl.style.visibility = "visible"; }
        }

        function copySwift(btn, code) {
            const done = () => { const old = btn.textContent; btn.textContent = "تم النسخ ✓"; setTimeout(() => { btn.textContent = old; }, 1500); };
            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
            } else {
                fallbackCopy(code, done);
            }
        }
        function fallbackCopy(code, done) {
            const t = document.createElement("textarea");
            t.value = code; t.style.position = "fixed"; t.style.opacity = "0";
            document.body.appendChild(t); t.select();
            try { document.execCommand("copy"); done(); } catch (err) {}
            document.body.removeChild(t);
        }
        window.copySwift = copySwift;

        function thumbLogo(u) { return u ? u.replace(/assets\/logos\/(?:v2\/)?([^\/]+)\.[a-z0-9]+$/i, "assets/logos/t/$1.webp") : u; }
        function renderBankLogo(bank, small) {
            const tileSize = small ? "w-20 h-10" : "w-28 h-14";
            if (!bank || !bank.logoUrl) {
                return `
                <div class="${small ? 'w-16 h-10' : 'w-14 h-14'} rounded-xl border border-gray-200 flex items-center justify-center shrink-0 overflow-hidden shadow-xs" style="background-color:${bank && bank.color ? bank.color : '#262A30'};">
                    <span class="text-white font-black text-xs">${bank && bank.fallbackInitials ? bank.fallbackInitials : ''}</span>
                </div>
            `;
            }
            const tileClass = bank.logoDark
                ? "bg-gray-900 border-gray-700"
                : "bg-white border-gray-200";
            return `
                <div class="${tileSize} rounded-xl border ${tileClass} flex items-center justify-center p-1.5 shrink-0 overflow-hidden shadow-xs">
                    <img src="${thumbLogo(bank.logoUrl)}" alt="شعار ${bank.nameAr}" loading="lazy" decoding="async" class="w-full h-full object-contain"
                         onerror="if(this.src.indexOf('/logos/t/')>0&amp;&amp;!this.dataset.r){this.dataset.r=1;this.src='${bank.logoUrl}';return;}this.style.display='none'; this.nextElementSibling.style.display='flex';">
                    <span style="display:none; background-color:${bank.color};" class="w-full h-full rounded-lg text-white font-black text-xs items-center justify-center">
                        ${bank.fallbackInitials}
                    </span>
                </div>
            `;
        }

                // ---- 3 Dec: expected investment term filter (certificates and deposits; open-ended accounts fit any term)
        let TERM_M = 0; const TERM_STAT = { unk: 0 };
        const TERM_MAIN = [3, 6, 12, 36, 60];
        const TERM_CHIPS = [[3, "3 شهور"], [6, "6 شهور"], [9, "9 شهور"], [12, "سنة"], [24, "سنتان"], [36, "3 سنوات"], [60, "5 سنوات"], [84, "7 سنوات فأكثر"]];
        function termQty(n, u) {
            if (/سنتين|سنتان/.test(u)) return 24;
            if (/شهرين|شهران/.test(u)) return 2;
            if (/سنوات|سنة|عام/.test(u)) return n * 12;
            if (/شهر|شهور|أشهر/.test(u)) return n;
            if (/أسبوع|أسابيع/.test(u)) return n * 7 / 30;
            if (/يوم|أيام/.test(u)) return n / 30;
            return null;
        }
        const TERM_PARSE_CACHE = new Map();
        function termParse(s) {
            const ck = String(s || "");
            if (TERM_PARSE_CACHE.has(ck)) return TERM_PARSE_CACHE.get(ck);
            const out = termParseRaw(ck);
            TERM_PARSE_CACHE.set(ck, out);
            return out;
        }
        function termParseRaw(s) {
            s = String(s || "").replace(/[\u064B-\u065F]/g, "");
            // 28 Dec 2026 (Mohamed, via main): a label that mixes the payout frequency with the term
            // («صرف شهري — 3 سنوات») was read as a month plus the years, so the row carried a spurious
            // one-month option beside its real term. The leading payout phrase is stripped; the term stands.
            s = s.replace(/^\s*(?:صرف|عائد)\s+(?:يومي|أسبوعي|شهري|ربع\s*سنوي|نصف\s*سنوي|سنوي)\s*[—–\-:]?\s*/, "");
            // 6 Dec 2026 (review): some banks write the tenor in words ("ثلاثة أشهر", "اثنا عشر شهراً").
            // The parser only read digits, so those rows read as one month and the product disappeared
            // from the list whenever a term was chosen.
            [["أحد عشر",11],["احد عشر",11],["اثنا عشر",12],["اثني عشر",12],["اثنى عشر",12],["واحدة",1],["واحد",1],["اثنان",2],["اثنين",2],["اثنتان",2],["اثنتين",2],["ثلاثة",3],["ثلاث",3],["أربعة",4],["اربعة",4],["خمسة",5],["ستة",6],["سبعة",7],["ثمانية",8],["تسعة",9],["عشرة",10]].forEach(w => { s = s.split(w[0]).join(" " + w[1] + " "); });
            const re = /(\d+(?:\.\d+)?)|(سنوات|سنتين|سنتان|سنة|عام|أشهر|شهور|شهرين|شهران|شهرا|شهر|أسابيع|أسبوع|أيام|يوما|يوم)/g; let m, pend = [], vals = [];
            while ((m = re.exec(s))) {
                if (m[1] !== undefined) pend.push(parseFloat(m[1]));
                else { if (pend.length) { pend.forEach(n => vals.push(termQty(n, m[2]))); pend = []; } else vals.push(termQty(1, m[2])); }
            }
            vals = vals.filter(v => v !== null && !isNaN(v));
            if (!vals.length) return null;
            const inf = /فأكثر|فاكثر/.test(s);
            if (vals.length >= 2 && /إلى|حتى/.test(s)) return { lo: vals[0], hi: inf ? Infinity : vals[vals.length - 1], hiEx: /أقل من/.test(s) };
            return { set: vals };
        }
        function termSpecHit(sp, M) {
            const min = M >= 84;
            if (sp.set) return sp.set.some(v => min ? v >= M - 0.01 : Math.abs(v - M) < 0.01);
            if (min) return sp.hi >= M;
            return M >= sp.lo - 0.01 && (sp.hi === Infinity || (sp.hiEx ? M < sp.hi - 0.01 : M <= sp.hi + 0.01));
        }
        function termTierSpecs(item) {
            return (item.tiers || []).filter(t => tierKind(t) === "tenor").map(t => ({ t: t, sp: termParse(t.label) })).filter(x => x.sp);
        }
        function termMatch(item, M) {
            // 6 Dec 2026 (review): "مدد مختلفة" means the product is offered in several tenors, so any
            // chosen term is possible; it used to parse to nothing and the product was hidden.
            if (/مدد مختلفة|مدد متعددة|مدد متنوعة/.test(String(item.duration || ""))) return true;
            // 18 Dec 2026 (Mohamed, via main): the build derives term_months_min/max from the product's own
            // wording, so the filter compares numbers instead of re-reading 121 different phrasings.
            if (typeof item.term_months_min === "number" && item.term_months_min > 0 && typeof item.term_months_max === "number") {
                return M >= item.term_months_min && M <= item.term_months_max;
            }
            const sp = termParse(item.duration);
            if (sp) return termSpecHit(sp, M);
            const ts = termTierSpecs(item);
            return ts.length ? ts.some(x => termSpecHit(x.sp, M)) : null;
        }
        function termOk(item) {
            if (!TERM_M || item.category === "accounts") return true;
            const r = termMatch(item, TERM_M);
            // 6 Dec 2026 (review): a product whose official source does not state a term is shown with a
            // "المدة غير متاحة" note instead of being hidden. Hiding it made it invisible for every term.
            if (r === null) { TERM_STAT.unk++; return true; }
            return r;
        }
        function termUnknown(item) {
            return !!TERM_M && item.category !== "accounts" && termMatch(item, TERM_M) === null;
        }
        function termLine(item) {
            if (!TERM_M || item.category === "accounts") return "";
            if (termUnknown(item)) return `<span class="block text-[11px] font-extrabold text-gray-600 mt-1">المدة غير متاحة في المصدر — راجع البنك قبل الحجز</span>`
                + (item.durationNote ? `<span class="block text-[10px] font-bold text-gray-500 mt-0.5">${isEN() ? (item.durationNoteEn || item.durationNote) : item.durationNote}</span>` : "");
            const sp = termParse(item.duration), multi = !sp || sp.lo !== undefined || sp.set.length > 1;
            if (!multi) return "";
            const hit = termTierSpecs(item).find(x => termSpecHit(x.sp, TERM_M));
            const t = hit ? `<span class="block text-[11px] font-extrabold text-bordeaux mt-1"><span>العائد لهذه المدة:</span> <span>${hit.t.rate}</span></span>` : "";
            return `<span class="block text-[11px] font-bold text-gray-500 mt-1">المدة التي اخترتها ضمن مدد هذا الوعاء</span>` + t;
        }
        function termBase(item) {
            const matchMode = state.selectedMode === "all" || (state.selectedMode === "islamic") === !!item.islamic;
            return matchMode && (state.selectedBank === "ALL" || item.bankId === state.selectedBank) && (state.selectedType === "all" || item.category === state.selectedType) && (state.selectedRate === "all" || item.rateType === state.selectedRate);
        }
        function termAvail() {
            return TERM_CHIPS.filter(c => KNOWLEDGE_BASE.products.some(p => p.category !== "accounts" && termBase(p) && termMatch(p, c[0]) === true));
        }
        const TERM_AUTO = {}; let TERM_CHG = false;
        function termLabel(m) {
            if (m === 1) return "شهر"; if (m === 2) return "شهرين"; if (m < 12) return m + " شهور";
            if (m % 12 === 0) { const y = m / 12; return y === 1 ? "سنة" : y === 2 ? "سنتان" : y + " سنوات"; }
            return m + " شهراً";
        }
        function termHit(item) {
            if (!TERM_M || item.category === "accounts") return null;
            return termTierSpecs(item).find(x => termSpecHit(x.sp, TERM_M)) || null;
        }
        // 7 Dec 2026 (Mohamed): UB publishes the 12/18-month deposit rates as "العائد عن كامل مدة الوديعة",
        // not as an annual rate. Ranking it at 21.50% put it first in the list at 18 months, although the
        // annualised figure is 14.33%. The published percentage stays on the card; the ranking uses the
        // annualised one and says so.
        function flatOverTerm(tier) {
            if (!tier) return null;
            const txt = String(tier.rate || "");
            if (!/كامل مدة/.test(txt)) return null;
            const pm = txt.match(/\d+(?:\.\d+)?/); if (!pm) return null;
            const pct = parseFloat(pm[0]);
            const lab = String(tier.label || "");
            let months = 0;
            const m1 = lab.match(/(\d+)\s*(?:شهر|أشهر|شهور)/); if (m1) months = parseInt(m1[1], 10);
            if (!months) { const y1 = lab.match(/(\d+)\s*(?:سنة|سنوات|عام)/); if (y1) months = parseInt(y1[1], 10) * 12; }
            if (!months && Number(TERM_M) > 0) months = Number(TERM_M);
            if (!months || !Number.isFinite(pct)) return null;
            return { pct: pct, months: months, annual: Math.round(pct * 12 / months * 100) / 100 };
        }
        function termHitRate(item) {
            const h = termHit(item); if (!h) return null;
            const flat = flatOverTerm(h.t); if (flat) return flat.annual;
            const m = String(h.t.rate || "").match(/\d+(?:\.\d+)?/); return m ? parseFloat(m[0]) : null;
        }
        function tierAsk(item) {
            const ts = item.tiers || [];
            if (ts.some(t => tierKind(t) === "tenor")) return "اختر المدة من الجدول أدناه";
            if (ts.some(t => tierKind(t) === "payout")) return "اختر دورية الصرف من الجدول أدناه";
            return "اختر من الجدول أدناه";
        }
        // 23 Dec 2026 (main, English matrix): termHeadline composes Arabic phrases («حسب المدة والشريحة»),
        // and the English card fell back to the Arabic sentence when trEn could not split it. On an English
        // card a headline that is still Arabic now falls back to the product's own English rate text.
        function termHeadline(item) {
            const s = _termHeadlineAr(item);
            if (typeof isEN === "function" && isEN() && /[\u0600-\u06FF]/.test(String(s))) {
                const t = (typeof trEn === "function") ? trEn(s) : s;
                if (!/[\u0600-\u06FF]/.test(t)) return t;
                return item.rateDisplayEn || t;
            }
            return s;
        }
        function _termHeadlineAr(item) {
            if (item.basisUnknown) return item.rateDisplay;
            const si = TIER_SEL[item.id];
            if (si !== undefined && item.tiers && item.tiers[si]) { const f0 = flatOverTerm(item.tiers[si]); if (f0) return `${f0.pct}% عن كامل مدة الوديعة (يعادل ${f0.annual}% سنوياً)`; const r0 = String(item.tiers[si].rate || ""); return /سنو/.test(r0) ? r0 : r0 + " سنويًا"; }
            // 8 Dec 2026 (Mohamed): a product with more than one payout frequency must not name one
            // frequency in the headline nor let one number look like it applies to every tier.
            const fh = freqHeadline(item); if (fh) return fh;
            const picks = (item.tiers || []).some(t => tierKind(t) === "tenor" || tierKind(t) === "payout");
            if (picks && !termHit(item)) {
                const isT = (item.tiers || []).some(t => tierKind(t) === "tenor");
                const suffix = isT ? " حسب المدة والشريحة" : " حسب دورية الصرف";
                const base = String(item.rateDisplay || "").replace(/\s*\([^)]*\)\s*$/, "").trim();
                // 6 Dec 2026 (Mohamed): same rule as the EGP fix, applied to any basis phrase the data already carries.
                // The old test only caught a suffix sitting at the very end, so texts that named the basis mid-string
                // ("... حسب المدة وشريحة العميل", "حسب المدة: ...", "... حسب دورية الصرف" on a tenor product) got a
                // second basis phrase appended. Skip the suffix whenever the text already names a basis at all.
                const tail = isT ? /(?:حسب\s+المدة(?:\s+(?:والشريحة|ودورية\s+الصرف))?|حسب\s+مدة\s+الادخار)$/ : /(?:ب?حسب)\s+دورية\s+الصرف$/;
                const hasBasis = /(?:ب?حسب)\s+(?:المدة|الشريحة|دورية\s+الصرف)|حسب\s+مدة\s+الادخار/.test(base);
                return (hasBasis || tail.test(base)) ? base : base + suffix;
            }
            const h = termHit(item); if (!h) return item.rateDisplay;
            const flat = flatOverTerm(h.t);
            if (flat) return `${flat.pct}% عن كامل مدة الوديعة (يعادل ${flat.annual}% سنوياً)`;
            const r = String(h.t.rate || ""); return /سنو/.test(r) ? r : r + " سنويًا";
        }
        // 8 Dec 2026 (Mohamed): one compact line in the rate area that lists every payout frequency
        // the product actually publishes, each with its top-tier rate. Multi-frequency products only;
        // a frequency the product does not have is not written at all.
        function payoutFreq(label) {
            const m = /^(?:صرف\s+)?(يومي|شهري|ربع\s+سنوي|نصف\s+سنوي|سنوي)$/.exec(String(label || "").trim());
            return m ? m[1].replace(/\s+/g, " ") : null;
        }
        // 10 Dec 2026 (Mohamed): a declining certificate shows one clean line per year in the rate box -
        // no "declines to", no "paid monthly": the type chip above and the payout row below already say it.
        function yearLine(item) {
            const ys = yearTiers(item); if (!ys.length) return "";
            const lab = isEN() ? "Annual rate by year" : "معدل العائد السنوي حسب السنة";
            const rows = ys.map(y => {
                const pv = Number.isInteger(y.pct) ? String(y.pct) : y.pct.toFixed(2);
                return `<span class="po-i"><b>${isEN() ? trEn(y.label) : y.label}</b>: <bdi dir="ltr">${pv}%</bdi> ${isEN() ? "per year" : "سنوياً"}</span>`;
            }).join("");
            return `<span class="po-line po-col" aria-label="${lab}">${rows}</span>`;
        }
        function payoutData(item) {
            const order = ["يومي", "شهري", "ربع سنوي", "نصف سنوي", "سنوي"];
            const best = {};
            let maturity = null;
            (item.tiers || []).forEach(t => {
                const f = payoutFreq(t.label);
                if (!f) {
                    // 8 Dec 2026 (Mohamed): a payout at maturity quoted as a total over the term is not an
                    // annual rate, so it never joins the frequency line; it gets its own labelled note.
                    const r = String(t.rate || "");
                    if (!maturity && /نهاية المدة|عند الاستحقاق|الاستحقاق/.test(String(t.label || "")) && /إجمالي/.test(r)) {
                        const mm = /(\d+(?:\.\d+)?)\s*%/.exec(r);
                        if (mm) maturity = { s: mm[1] + "%", label: String(t.label || "").trim() };
                    }
                    return;
                }
                const m = /(\d+(?:\.\d+)?)\s*%/.exec(String(t.rate || "")); if (!m) return;
                const v = Number(m[1]); if (!isFinite(v)) return;
                if (best[f] === undefined || v > best[f].v) best[f] = { v: v, s: m[1] + "%" };
            });
            let have = order.filter(f => best[f] !== undefined);
            const fv = (item.formula && Array.isArray(item.formula.variants)) ? item.formula.variants : null;
            if (fv && fv.length) {
                const idx = f => { const i = fv.findIndex(v => String(v.labelAr || "").replace(/\s+/g, " ") === f); return i < 0 ? 99 : i; };
                have = have.slice().sort((a, b) => idx(a) - idx(b));
            }
            return { order: order, best: best, have: have, maturity: maturity };
        }
        // 10 Dec 2026 (Mohamed): a rate the bank builds from the CBE deposit rate says so on its own line:
        // "20.50% (عائد البنك المركزي 20.00% + 0.50%)". A frequency with no margin over the CBE rate has no
        // definition and shows the number alone. The definition is read from the product's own formula data.
        function computedDef(item, f) {
            const cf = item && item.computedFrom, fo = item && item.formula;
            if (!cf || !fo || !Array.isArray(fo.variants)) return "";
            const base = Number(cf.rate); if (!Number.isFinite(base)) return "";
            const key = String(f || "").replace(/\s+/g, " ");
            const v = fo.variants.find(x => String(x.labelAr || "").replace(/\s+/g, " ") === key || String(x.labelEn || "").toLowerCase() === key.toLowerCase());
            if (!v) return "";
            const sp = Number(v.spread) || 0;
            // 10 Dec 2026 (Mohamed): a frequency with zero margin over the CBE rate still has to say where
            // the number comes from - "(CBE rate)" - not stand alone.
            if (!sp) return isEN()
                ? ` <span class="po-def">(CBE deposit rate)</span>`
                : ` <span class="po-def">(عائد البنك المركزي)</span>`;
            return isEN()
                ? ` <span class="po-def">(${base.toFixed(2)}% CBE deposit rate + ${sp.toFixed(2)}%)</span>`
                : ` <span class="po-def">(عائد البنك المركزي ${base.toFixed(2)}% + ${sp.toFixed(2)}%)</span>`;
        }
        function payoutLine(item) {
            const d = payoutData(item), have = d.have, best = d.best;
            if (have.length < 2) return "";
            const en = { "يومي": "Daily", "شهري": "Monthly", "ربع سنوي": "Quarterly", "نصف سنوي": "Semi-annual", "سنوي": "Annual" };
            const line = `<span class="po-line po-col" aria-label="${isEN() ? "Rate by payout frequency" : "العائد حسب دورية الصرف"}">${have.map(f => `<span class="po-i"><b>${isEN() ? en[f] : f}</b>: <bdi dir="ltr">${best[f].s}</bdi>${computedDef(item, f)}</span>`).join("")}</span>`;
            const mt = d.maturity ? (isEN()
                ? `<span class="po-mt">At maturity: <bdi dir="ltr">${d.maturity.s}</bdi> total over the term (not an annual rate)</span>`
                : `<span class="po-mt">صرف في نهاية المدة: <bdi dir="ltr">${d.maturity.s}</bdi> إجمالي المدة (ليس معدلاً سنوياً)</span>`) : "";
            return line + mt;
        }
        // Headline for the same products: the range across the frequency rates, never one frequency's number.
        function freqHeadline(item) {
            const d = payoutData(item);
            if (d.have.length < 2) return "";
            let mn = d.best[d.have[0]], mx = d.best[d.have[0]];
            d.have.forEach(f => { const c = d.best[f]; if (c.v < mn.v) mn = c; if (c.v > mx.v) mx = c; });
            const nums = mn.v === mx.v ? mn.s : `${mn.s} – ${mx.s}`;
            return isEN()
                ? `<bdi dir="ltr">${nums}</bdi> per year by payout frequency`
                : `<bdi dir="ltr">${nums}</bdi> سنوياً حسب دورية الصرف`;
        }
        // 10 Dec 2026 (Mohamed): a declining certificate publishes a different rate for every year, so the
        // expected-return box shows one line per year with that year's figure instead of one figure built from
        // the first year's rate.
        // 10 Dec 2026: how many payouts a year this product makes, from its own payout field.
        function payoutPerYear(item) {
            const p = String((item && (item.payout || item.freq || item.freqAr || "")) || "");
            if (/يومي/.test(p)) return 365;
            if (/أسبوعي/.test(p)) return 52;
            if (/ربع/.test(p)) return 4;
            if (/نصف/.test(p)) return 2;
            if (/شهر/.test(p)) return 12;
            return 1;
        }
        function yearTiers(item) {
            const out = [];
            (item.tiers || []).forEach(t => {
                const lab = String(t.label || "").trim();
                if (!/^السنة\s/.test(lab)) return;
                const rs = String(t.rate || "");
                const m = /(\d+(?:\.\d+)?)\s*%/.exec(rs);
                if (!m || !/سنو/.test(rs)) return;
                out.push({ label: lab, pct: Number(m[1]) });
            });
            return out.length >= 2 ? out : [];
        }
        function termAutoSel() {
            KNOWLEDGE_BASE.products.forEach(p => {
                if (!p.tiers || p.tiers.length < 2) return;
                const h = termHit(p), i = h ? p.tiers.indexOf(h.t) : -1;
                if (i >= 0) { TIER_SEL[p.id] = i; TERM_AUTO[p.id] = 1; }
                else if (TERM_AUTO[p.id]) { delete TIER_SEL[p.id]; delete TERM_AUTO[p.id]; }
            });
        }
        // 5 Dec 2026 (Mohamed): the fixed duration chips are gone. The reader types a duration in days, months
        // or years, so products that run in days (a 7-day or 30-day deposit) can be matched exactly. Internally
        // the term stays in months (days / 30), which is what every matcher already reads.
        function termUI() {
            document.querySelectorAll(".term-btn[data-m]").forEach(b => { const on = parseInt(b.dataset.m, 10) === TERM_M; b.classList.toggle("active", on); b.setAttribute("aria-pressed", on ? "true" : "false"); });
            if (window.__tc) return;
            const y = document.getElementById("term-y"), mo = document.getElementById("term-mo"), d = document.getElementById("term-d");
            const put = (el, v) => { if (el && document.activeElement !== el) el.value = v ? String(v) : ""; };
            const M = Number(TERM_M) || 0;
            if (!M) { put(y, 0); put(mo, 0); put(d, 0); return; }
            if (M >= 1 - 1e-9) {
                let yy = Math.floor((M + 1e-9) / 12), mm = Math.round(M - yy * 12);
                if (mm >= 12) { yy += 1; mm = 0; }
                put(y, yy); put(mo, mm); put(d, 0);
            } else { put(y, 0); put(mo, 0); put(d, Math.round(M * 30)); }
        }
        function termClear() {
            ["term-d", "term-mo", "term-y"].forEach(id => { const el = document.getElementById(id); if (el) el.value = ""; });
            termSet(0);
        }
        window.termClear = termClear;
        function termInitOther() {
            const o = document.getElementById("term-other"); if (!o || o.dataset.ready || !KNOWLEDGE_BASE.products || !KNOWLEDGE_BASE.products.length) return;
            const vals = new Set([9, 24, 84]);
            KNOWLEDGE_BASE.products.forEach(p => {
                if (p.category === "accounts") return;
                const sps = [termParse(p.duration)].concat(termTierSpecs(p).map(x => x.sp));
                sps.forEach(sp => { if (sp && sp.set) sp.set.forEach(v => { const r = Math.round(v); if (Math.abs(v - r) < 0.01 && r >= 1 && r < 84 && !(r > 12 && r % 12 === 1) && TERM_MAIN.indexOf(r) < 0) vals.add(r); }); });
            });
            o.innerHTML = '<option value="">مدد أخرى</option>' + [...vals].sort((a, b) => a - b).map(v => `<option value="${v}">${(TERM_CHIPS.find(c => c[0] === v) || [0, termLabel(v)])[1]}</option>`).join("");
            if (vals.size) o.dataset.ready = "1";
        }
        function termSet(m) {
            TERM_M = m; TERM_CHG = false;
            termAutoSel(); termUI();
            renderProducts();
        }
        function termCustom() {
            const gv = id => { const el = document.getElementById(id); const n = el ? parseInt(arDigits(el.value), 10) : 0; return Number.isFinite(n) && n > 0 ? n : 0; };
            let M = Math.min(360, Math.max(0, gv("term-y") * 12 + gv("term-mo") + gv("term-d") / 30));
            window.__tc = 1; try { termSet(M); } finally { window.__tc = 0; }
        }
        window.termCustom = termCustom;
        function termOther(v) { const m = parseInt(v, 10); if (m) termSet(m); else termSet(0); }
        window.termOther = termOther;
        function termPick(id, i) {
            const _termBefore = TERM_M;
            const was = TIER_SEL[id];
            TIER_SEL[id] = was === i ? undefined : i; delete TERM_AUTO[id];
            if (TIER_SEL[id] !== undefined && TERM_M) {
                const it = KNOWLEDGE_BASE.products.find(p => p.id === id), t = it && it.tiers[TIER_SEL[id]];
                const sp = t && tierKind(t) === "tenor" ? termParse(t.label) : null;
                if (sp && sp.set && sp.set.length === 1 && !termSpecHit(sp, TERM_M)) {
                    TERM_M = Math.round(sp.set[0]); TERM_CHG = true; termAutoSel(); TIER_SEL[id] = i; termUI();
                }
            } else if (TIER_SEL[id] === undefined && TERM_M) termAutoSel();
            // 23 Dec 2026 (Mohamed, via main): a tap on a row used to rebuild all 500+ cards (~2 s). Only a
            // change to the term filter itself changes the list; otherwise that one card is rebuilt in place.
            if (TERM_M === _termBefore || !window.repaintCard || !window.repaintCard(id)) renderProducts();
        }
        window.termPick = termPick;
        window.termSet = termSet;
        function termNote(filtered) {
            termInitOther(); const el = document.getElementById("term-note"); if (!el) return;
            if (!TERM_M) { el.classList.add("hidden"); el.innerHTML = ""; return; }
            el.classList.remove("hidden");
            el.innerHTML = `<span class="block">يظهر الشهادات والودائع التي تناسب هذه المدة، والحسابات المفتوحة تناسب أي مدة.</span>` + (TERM_CHG ? `<span class="block">غيّرنا مدة الاستثمار لتوافق الشريحة التي اخترتها.</span>` : "") + (TERM_STAT.unk ? `<span class="block">${TERM_STAT.unk} من الأوعية مصدرها الرسمي لا يحدد مدة واضحة، فبنعرضها بملاحظة «المدة غير متاحة في المصدر».</span>` : "");
        }


        function toggleNote(b) { const n = b.parentElement.nextElementSibling; if (n) n.classList.toggle("hidden"); }
        // 13 Dec 2026 (Mohamed): the (i) in the expected-return box is the same mark as the one in the rate box
        // above it - same size, same colours, same corner of its box - so it sits at the top of the box and finds
        // its own explanation panel instead of riding on the small inline button it used to carry.
        function erToggleNote(b) {
            const box = b.closest("[data-er]"); if (!box) return;
            const n = box.querySelector(".note-more"); if (!n) return;
            const willOpen = n.classList.contains("hidden");
            // 16 Dec 2026 (Mohamed): one panel at a time, a tap opens it on a phone, and a tap anywhere
            // outside the box closes it again.
            document.querySelectorAll("[data-er] .note-more").forEach(x => { if (x !== n) x.classList.add("hidden"); });
            document.querySelectorAll("[data-er] .er-info").forEach(x => { if (x !== b) x.setAttribute("aria-expanded", "false"); });
            n.classList.toggle("hidden", !willOpen);
            b.setAttribute("aria-expanded", willOpen ? "true" : "false");
            if (willOpen && !window.__erOutside) {
                window.__erOutside = true;
                document.addEventListener("click", function erOutside(e) {
                    if (e.target && e.target.closest && e.target.closest("[data-er]")) return;
                    document.querySelectorAll("[data-er] .note-more").forEach(x => x.classList.add("hidden"));
                    document.querySelectorAll("[data-er] .er-info").forEach(x => x.setAttribute("aria-expanded", "false"));
                    document.removeEventListener("click", erOutside);
                    window.__erOutside = false;
                }, true);
            }
        }

                // 5 Dec 2026: wider tier-band parsing. The calculator used to fall back to the headline (maximum) rate
        // whenever a tier label was not in the "من X إلى Y" form, which overstated the return on tiered accounts
        // (QNB، SCB وغيرها). These overrides recognise the other label forms the banks actually publish, so the
        // calculator picks the band the amount falls in instead of the top rate.
        bandNorm = function (s) {
            // 5 Dec 2026: the dual forms (مليونان/ألفان) must be replaced before the tanwin forms, otherwise
            // "مليوناً|مليونا" eats the "ا" inside "مليونان" and leaves "مليونن" that nothing can parse.
            return String(s == null ? "" : s).replace(/آلاف/g, "ألف").replace(/ملايين/g, "مليون")
                .replace(/مليونين|مليونان/g, "2 مليون").replace(/ألفين|ألفان/g, "2 ألف")
                .replace(/مليوناً|مليونًا|مليونا/g, "مليون").replace(/ألفاً|ألفًا|ألفا/g, "ألف")
                .replace(/مليار/g, "1000 مليون");
        };
        amtNum = function (s) {
            s = bandNorm(s).trim();
            const m = s.match(/^([\d.,]+)?\s*(مليون|ألف)?/);
            if (!m || (!m[1] && !m[2])) return null;
            let n = m[1] ? parseFloat(m[1].replace(/,/g, "")) : 1;
            if (!Number.isFinite(n)) return null;
            if (m[2] === "ألف") n *= 1e3; else if (m[2]) n *= 1e6;
            return n;
        };
        bandRange = function (label) {
            let l = bandNorm(label).trim(), m;
            const N = "([\\d.,]+(?:\\s*(?:مليون|ملايين|ألف|آلاف)(?![ء-ي]))?|مليون|ملايين|ألف|آلاف)";
            const K = "(?:جم|جنيه|دولار|\\$)?";
            if ((m = l.match(new RegExp("شريحة\\s+" + N)))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            l = l.replace(/^[^:]{2,28}:\s*/, "").trim();
            // 5 Dec 2026: CIB publishes its segments as "Prime (من 10,000 جم)". Take the bracket when it
            // carries the amount, so the amount's band can be picked like any other banded card.
            { const br = l.match(/\(([^)]*)\)/); if (br && /من|أكثر|فوق|حتى/.test(br[1])) l = br[1].trim(); }
            // 28 Dec 2026 (Mohamed, via main): a band printed as a dash range («100,001 – 1,000,000») was
            // unreadable, so the card said the amount fell in no band while its own table had one. Read the
            // whole label as a dash range before the em-dash split below.
            if (/[\d,]\s*[–—−-]\s*[\d]/.test(l)) { const r = bandFromText(l, N, K); if (r) return r; }
            const parts = l.split(" — ").map(x => x.trim()).filter(Boolean);
            for (const part of parts) { const r = bandFromText(part, N, K); if (r) return r; }
            return null;
        };
        bandFromText = function (l, N, K) {
            let m;
            const parse = (txt) => {
                const str = String(txt).trim();
                const u = /مليون|ملايين/.test(str) ? 1e6 : (/ألف|آلاف/.test(str) ? 1e3 : null);
                const n = amtNum(str);
                // 13 Dec 2026 (Mohamed's report: cards under a million did not calculate): the unit may only be
                // inherited from a side that writes its own number with it ("5 مليون"). A side that is the bare
                // word «مليون» is a quantity on its own, so «من 500 إلى مليون جنيه» is 500 to 1,000,000 - not
                // 500 million to 1,000,000. The band used to come out upside down and the card said the amount
                // fell between two published bands.
                return n === null ? null : { n: n, u: u, d: /\d/.test(str) };
            };
            const pair = (a, b) => {
                const A = parse(a), B = parse(b);
                if (!A || !B) return null;
                // 5 Dec 2026 (reviewer's rule, replaces the factor comparison): inherit the other side's unit
                // only when the bare number is smaller than 1,000 — "من 2 إلى 5 مليون" -> 2 million. Anything
                // 1,000 or more stays the explicit number it says, so "من 1 مليون إلى 4,999,999 جم" keeps
                // 4,999,999 and is never multiplied a second time.
                let lo = A.n, hi = B.n;
                if (A.u === null && B.u !== null && B.d && A.n < 1000) lo = A.n * B.u;
                if (B.u === null && A.u !== null && A.d && B.n < 1000) hi = B.n * A.u;
                return { lo: lo, hi: hi };
            };
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "\\s*(?:إلى|حتى)\\s+(أقل من\\s+)?" + N)))) {
                const p = pair(m[1], m[3]);
                return p ? { lo: p.lo, hi: p.hi, loIn: true, hiIn: !m[2] } : null;
            }
            // 12 Dec 2026 (Mohamed, via main): «من X لأقل من Y» is the Arabic form this bank uses for a band
            // with an exclusive cap, and the reader only knew «من X إلى/حتى Y». Without it the SCB
            // interest-bearing current account had no parseable bands below its top one, so every amount
            // between 500,000 and 10,000,000 fell into the "between two tiers" notice. General, not per product.
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "\\s*لأقل من\\s+" + N)))) {
                const p = pair(m[1], m[2]);
                return p ? { lo: p.lo, hi: p.hi, loIn: true, hiIn: false } : null;
            }
            if ((m = l.match(new RegExp("^(?:فوق|أكثر من|زيادة عن)\\s+" + N + "\\s+(?:إلى|حتى)\\s+(أقل من\\s+)?" + N)))) {
                const p = pair(m[1], m[3]);
                return p ? { lo: p.lo, hi: p.hi, loIn: false, hiIn: !m[2] } : null;
            }
            // 13 Dec 2026 (Mohamed, on a phone): Banque Misr writes its customer segments as
            // «عملاء Private — حد أدنى 500,000 جم». The tier read as a band, the band reader could not read
            // «حد أدنى», so the product had no bands at all and the card asked the visitor to choose a tier
            // while the table above it said the tier comes from the amount. A floor is a band.
            if ((m = l.match(new RegExp("^(?:حد أدنى|بحد أدنى|الحد الأدنى)\\s*" + N)))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "\\s*(?:فأكثر|وأكثر|فأعلى)")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*(?:فأكثر|وأكثر|فأعلى)")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^(?:فوق|أكثر من|زيادة عن)\\s+" + N)))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: false, hiIn: false, open: true };
            }
            // 5 Dec 2026: "أقل من أو يساوي Y" is inclusive of Y, unlike plain "أقل من Y".
            if ((m = l.match(new RegExp("^أقل من\\s+(?:أو\\s+)?(?:يساوي|تساوي)\\s+" + N)))) {
                const hi = amtNum(m[1]);
                return hi === null ? null : { lo: 0, hi: hi, loIn: true, hiIn: true };
            }
            if ((m = l.match(new RegExp("^(أقل من|حتى|لغاية)\\s+" + N)))) {
                const hi = amtNum(m[2]);
                return hi === null ? null : { lo: 0, hi: hi, loIn: true, hiIn: m[1] !== "أقل من" };
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*[-–]\\s*" + N)))) {
                const p = pair(m[1], m[2]);
                return p ? { lo: p.lo, hi: p.hi, loIn: true, hiIn: true } : null;
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*حتى\\s+(أقل من\\s+)?" + N)))) {
                const p = pair(m[1], m[3]);
                return p ? { lo: p.lo, hi: p.hi, loIn: true, hiIn: !m[2] } : null;
            }
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "$")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            return null;
        };
                // 5 Dec 2026: tier rows must react to the tap instantly. Before, the row only repainted after the
        // whole product list was re-rendered, so on a phone the selection (and the red highlight) lagged
        // behind the tap. Now the tapped row is painted immediately and the state change + re-render are
        // deferred to the next frame.
        // 5 Dec 2026 (Mohamed, second report): tapping a tier must not move anything on the page. Only the
        // tapped row and the expected-return box are repainted; the product list is never re-rendered, so no
        // scroll anchoring, no reflow under the finger. Tenor picks still go through termPick because they can
        // change the term filter itself (a real content change, not a shake).
        selectTier = function (id, i, el) {
            const item = KNOWLEDGE_BASE.products.find(p => p.id === id);
            const t = item && item.tiers && item.tiers[i];
            const kind = t ? tierKind(t) : null;
            if (kind === "tenor") { termPick(id, i); return; }
            const was = TIER_SEL[id];
            TIER_SEL[id] = was === i ? undefined : i;
            delete TERM_AUTO[id];
            const rows = document.querySelectorAll('[onclick*="selectTier(\'' + id + '\'"]');
            rows.forEach((r, k) => {
                const on = (k === i);
                r.classList.toggle("tier-on", on);
                r.setAttribute("aria-pressed", on ? "true" : "false");
                const g = r.querySelector("span > span");
                if (g) g.textContent = on ? "●" : "○";
            });
            // 23 Dec 2026 (Mohamed, via main): the rate box now follows the chosen row as well, so the whole
            // card is rebuilt in place (one card, not the list) instead of only the expected-return box.
            if (window.repaintCard && window.repaintCard(id)) return;
            const box = document.querySelector('[data-er="' + id + '"]');
            if (box && item) {
                const html = erBoxHtml(item);
                if (!html) { box.remove(); }
                else {
                    const tmp = document.createElement("div");
                    tmp.innerHTML = html;
                    const node = tmp.firstElementChild;
                    if (node) box.replaceWith(node);
                }
            }
        };
        // 5 Dec 2026 (Mohamed, second report: the reserved height left an empty gold area and the card still
        // jumped). No reserved height at all now. The box is a fixed three-line skeleton - title, figure, basis -
        // and every one of those lines is forced to a single line (see the [data-er] rule in the stylesheet), so
        // every tier variant of a card has exactly the same height. The long explanation moved behind the (i)
        // toggle, which is the only thing that can change the height and only when the reader taps it.
        // 20 Dec 2026 (Mohamed, via main): the box already shows the annual figure and the money per payout;
        // the one number a visitor asks for and could not see is the total over the whole term. It is shown
        // only where the site can stand behind it: a fixed rate, a published term longer than a year, and the
        // same arithmetic the (i) note already used. A variable-rate product gets no total at all - only a
        // note that the total depends on the rate - and a foreign-currency product stays in its own currency.
        // 21 Dec 2026 (Mohamed, via main): the card has to answer three questions in the same order on every
        // product type - the annual rate (printed in the rate box above), the total over the whole term, and
        // the money per payout period ("how much each month"). The last two are printed here, under the figure.
        // A product that pays once at maturity says so instead of printing the same number twice; a variable
        // rate keeps the annual and periodic figures but no total; a declining certificate's total is the sum
        // of the yearly rates the bank itself publishes.
        function erFreqWord(F) {
            return isEN() ? ({ d: "per day", w: "per week", m: "per month", q: "per quarter", s: "per half-year", y: "once a year" }[F] || "")
                          : ({ d: "يوميًا", w: "كل أسبوع", m: "كل شهر", q: "كل ربع سنة", s: "كل نصف سنة", y: "كل سنة" }[F] || "");
        }
        function erFreqCode(item, est) {
            // 22 Dec 2026 (Mohamed, via main): a card with no payout list carries the placeholder "y", which
            // printed «تُدفع مرة واحدة في السنة» on a weekly certificate. The published frequency wins.
            // 29 Dec 2026 (Mohamed, via main): picking «سنوي» on a multi-frequency card fell through to the
            // published default (daily), so the periodic line printed one day's money for an annual payout.
            // An explicit annual pick on a card that offers a list wins over the default.
            if (est && est.freq === "y" && (payOptions(item).list || []).length > 1) return "y";
            if (est && est.freq && est.freq !== "y") return est.freq;
            const pi = payoutInfo(item);
            if (pi.per && pi.per.length) return pi.per[0];
            if (est && est.freq) return est.freq;
            if (pi.per && pi.per.length) return pi.per[0];
            const n = payoutPerYear(item);
            return n === 365 ? "d" : n === 12 ? "m" : n === 4 ? "q" : n === 2 ? "s" : "y";
        }
        function erTermWord(yrs) {
            if (!yrs) return "";
            if (Math.abs(yrs - 2) < 0.01) return isEN() ? "2 years" : "سنتين";
            const n = Math.round(yrs);
            if (isEN()) return n + " years";
            return n + (n === 1 ? " سنة" : " سنوات");
        }
        // 21 Dec 2026 (Mohamed, via main): a deposit whose published term is a range («3 سنوات إلى أقل من 5 سنوات»)
        // has no single term to multiply by, so it gets no total figure. The published wording is his own.
        function termIsRange(item) {
            const d = String((item && item.duration) || "").trim();
            if (!d) return false;
            if (termMonthsWide(item)) return false;
            return /إلى|أقل من|حتى/.test(d) && /سنة|سنوات|سنتين|سنتان|شهر|شهور|أشهر|يوم|أيام|أسبوع|أسابيع/.test(d);
        }
        function erRows(item, est, U, opt) {
            opt = opt || {};
            const cls = "er-tot text-[11px] font-bold text-gray-700 block mt-0.5";
            const TM = termMonthsWide(item);
            const yrs = TM && TM > 0 ? TM / 12 : null;
            const F = opt.freq || erFreqCode(item, est);
            const N = { d: 365, w: 52, m: 12, q: 4, s: 2, y: 1 }[F] || 0;
            const atMat = !!payoutInfo(item).end;
            const annual = (opt.annual !== undefined && opt.annual !== null) ? opt.annual : (est ? est.annual : null);
            // the total over the whole term
            let tot = "";
            const varRate = /متغير/.test(String(item.rateTypeLabel || ""));
            let T = (opt.total !== undefined ? opt.total : null);
            if (T === null && est && est.termX && est.termX.kind === "total") T = est.termX.total;
            // 22 Dec 2026 (Mohamed, via main): a fixed-rate certificate paying weekly over a published term has a
            // total the site can stand behind - the annual figure x the published years - and it belongs on the
            // card, not only in the (i) note. (Before, one week's money was printed as the term total.)
            if (T === null && est && est.per && est.per.indexOf("w") >= 0 && est.annual) {
                const _tw = termMonths(item);
                const _fixed = String(item.rateType || "fixed") !== "variable" && !/متغير/.test(String(item.rateTypeLabel || ""));
                if (_tw && _tw > 12 && _fixed && !est.cum) T = Math.round(est.annual * (_tw / 12));
            }
            if (opt.figureIsTotal) T = null;
            if (varRate && yrs && yrs > 1)
                tot = `<span class="${cls}">${isEN() ? "No fixed total: the rate is variable" : "لا يوجد إجمالي ثابت: العائد متغير"}</span>`;
            else if (T !== null && T !== undefined && yrs && yrs > 1)
                tot = `<span class="${cls}">${isEN() ? "Total over the term" : "إجمالي العائد على كامل المدة"} (${erTermWord(yrs)}): <bdi dir="ltr">≈ ${fmtEgp(T)} ${U}</bdi></span>`;
            // 21 Dec 2026 (Mohamed, via main): the wording is his, verbatim - the customer agrees the term with
            // the bank, so no total can be computed for a published range.
            else if (!opt.figureIsTotal && termIsRange(item))
                tot = `<span class="${cls}">${isEN() ? "The total return depends on the term agreed with the bank." : "إجمالي العائد يتحدد بناءً على المدة المتعاقد عليها مع البنك."}</span>`;
            // the money per payout period
            let per = "";
            if (opt.per === false) per = "";
            else if (atMat) per = `<span class="${cls}">${isEN() ? "Payout: one payment at maturity" : "العائد الدوري: دفعة واحدة عند الاستحقاق"}</span>`;
            // 29 Dec 2026 (Mohamed, via main): one payment a year prints the year's money, and a frequency
            // the card does not publish prints no line at all instead of guessing a period.
            else if (N > 0 && annual) per = `<span class="${cls}">${isEN() ? "Payout" : "العائد الدوري"} (${erFreqWord(F)}): <bdi dir="ltr">≈ ${fmtEgp(Math.round(annual / N))} ${U}</bdi></span>`;
            return tot + per;
        }
        function erBoxHtml(item) {
            const est = expectedReturn(item, state.amount);
            if (est.state === "need") return "";
            // 16 Dec 2026: the English page prints the unit as EGP everywhere else, so the box follows it.
            // 16 Dec 2026 (Mohamed): a product priced in a foreign currency shows that currency, never EGP.
            const _PC = prodCur(item);
            const U = _PC ? (isEN() ? _PC.toUpperCase() : ((CURRENCIES[_PC] || {}).unit || _PC.toUpperCase())) : (isEN() ? "EGP" : S("unit"));
            // 5 Dec 2026: cards force every line to one line so all variants keep the same height. The gap notice
            // has to be read in full, so box() takes a wrap flag that lets this one box's lines wrap instead.
            // 10 Dec 2026 (Mohamed): the grey calculation line no longer sits in the box - it lives behind (i)
            // with the rest of the working, so the card keeps its space for the figure. The (i) stays visible.
            const box = (fig, basis, more, figCls, wrap, info, brk, extra) => {
                const note = [basis, more].filter(Boolean).join("<br>");
                const chips = paySelect(item);
                // 13 Dec 2026 (Mohamed): the mark appears only when the box actually carries a computed figure.
                const btn = `<button type="button" class="er-info" aria-expanded="false" aria-label="تفاصيل" onclick="erToggleNote(this)">i</button>`;
                return `<div data-er="${item.id}" data-basis="${String(basis || "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;")}" class="${wrap ? "er-wrap " : ""}er-box bg-gold-soft/40 border border-gold/30 rounded-xl p-3 mb-3">
                                <span class="er-trow"><span class="er-t text-[11px] font-bold text-gray-600 block">العائد المتوقع على مبلغ الادخار / الاستثمار</span>${info ? btn : ""}</span>
                                <span class="er-f ${figCls || "text-base sm:text-lg font-black text-bordeaux"} block mt-0.5">${fig}</span>
                                ${chips}
                                ${extra || ""}
                                ${note ? `<span class="note-more hidden text-[10px] font-bold text-gray-600 block mt-0.5">${note}</span>` : ""}
                            </div>`;
            };
            // Same box, but this one carries a real computed figure, so it keeps the (i) mark.
            const boxFig = (fig, basis, more, figCls, wrap, brk, extra) => box(fig, basis, more, figCls, wrap, true, brk, extra);
            const warn = "text-[12px] font-extrabold text-gray-700";
            // 16 Dec 2026 (main): the big number is always the annual figure so cards stay comparable; the
            // money the visitor actually receives per payout sits right under it.
            const perLineHtml = (annual, F, U) => {
                const N = { d: 365, w: 52, m: 12, q: 4, s: 2, y: 1 }[F] || 0;
                if (N === 1) return `<b>${isEN() ? "paid once a year" : "تُدفع مرة واحدة في السنة"}</b>`;
                const w = { d: isEN() ? "a day" : "يوميًا", w: isEN() ? "every week" : "كل أسبوع", m: isEN() ? "every month" : "كل شهر", q: isEN() ? "every quarter" : "كل ربع سنة", s: isEN() ? "every half-year" : "كل نصف سنة" }[F] || "";
                return `<b>≈ ${fmtEgp(Math.round(annual / N))} ${U} ${w}</b>`;
            };
            if (est.state === "basisunknown") return box(`لا نعرض مبلغًا محسوبًا — الأساس غير منشور`, `النسبة المنشورة: ${item.rateDisplay}`, item.basisNoteAr || "", warn, true);
            // 22 Dec 2026 (Mohamed, via main): an amount below the product's minimum gets no computed return at
            // all, and the box says why in the same style as «لا عائد على هذا المبلغ».
            if (est.state === "below") return box(isEN() ? `Amount below the minimum (${fmtEgp(est.min)} ${U})` : `المبلغ أقل من الحد الأدنى (${fmtEgp(est.min)} ${U})`, "", "", warn);
            if (est.state === "belowcalc") return box(`لا يُحتسب عائد على أقل من ${fmtEgp(est.min)} ${U}`, "", "", warn);
            if (est.state === "pickterm") return box(tierAsk(item), "", "", warn);
            // 19 Dec 2026 (Mohamed): an account the bank publishes at 0% is not "unavailable" - it simply pays nothing.
            // 20 Dec 2026 (Mohamed, via main): one published rate, no rows to pick - the figure is amount x rate.
            if (est.state === "single") {
                // 22 Dec 2026: this block read a bare `amount`, which does not exist here (the state lives on
                // `state.amount`). Every card of this kind threw ReferenceError while the grid was painting, so
                // «عرض المزيد» died at the first such card and the list stopped at 126 of 404.
                const _a = Math.round(state.amount * est.rate / 100);
                // 28 Dec 2026 (Mohamed, via main): a corridor card states the rate AND where it comes from.
                const _cbas = est.corridor
                    ? (isEN() ? `On ${fmtEgp(state.amount)} ${U} · rate ${est.rate}% = CBE announced ${Number(est.corridor.base).toFixed(2)}% ${est.corridor.margin >= 0 ? "+" : "−"} ${Math.abs(est.corridor.margin).toFixed(2)}%${est.corridor.asOf ? " · " + est.corridor.asOf : ""}`
                             : `على مبلغ ${fmtEgp(state.amount)} ${U} · المعدل ${est.rate}% = عائد البنك المركزي المعلن ${Number(est.corridor.base).toFixed(2)}% ${est.corridor.margin >= 0 ? "+" : "−"} ${Math.abs(est.corridor.margin).toFixed(2)}%${est.corridor.asOf ? " · " + est.corridor.asOf : ""}`)
                    : `${isEN() ? "On" : "على مبلغ"} ${fmtEgp(state.amount)} ${U} · ${isEN() ? "rate" : "المعدل"} ${est.rate}%`;
                return boxFig(`${fmtEgp(_a)} ${U} سنويًا`, _cbas, "", undefined, false, undefined, erRows(item, est, U, { annual: _a, total: null }));
            }
            if (est.state === "nointerest") {
                const _isCert = /شهادة|صك|certificate/i.test(String(item.type || item.kind || item.title || ""));
                return box(isEN() ? "This product pays no interest" : (_isCert ? "لا يوجد عائد على هذه الشهادة" : "لا يوجد عائد على هذا الحساب"), "", "", warn);
            }
            if (est.state === "tier") {
                // The band the amount falls in is already marked in the table below, so say that instead of
                // asking for a pick that may not exist. Still no invented number: only the published rate.
                const BL0 = bandList(item); let hit0 = null;
                if (BL0) { hit0 = pickBand(BL0.list, state.amount); }
                // 13 Dec 2026 (Mohamed, on a phone): the box asked the visitor to choose a tier while the table
                // above it said the tier comes from the amount and carried no buttons at all. Only a product
                // whose rows are real choices (tenor, payout, customer segment) may ask for a pick.
                const hasPick = (item.tiers || []).some(x => { const k = tierKind(x); return k === "tenor" || k === "payout" || segTier(item, x); });
                const msg = hit0 ? `الشريحة محددة في الجدول أدناه`
                    : hasPick ? `يختلف العائد حسب الشريحة — اختر شريحة`
                    : (state.amount ? `العائد بيتحدد من الشريحة المنشورة — راجع الجدول أدناه` : `أدخل المبلغ والعائد بيتحدد من الشريحة`);
                return box(msg, hit0 ? `الشريحة: ${hit0.t.rate}` : "", "", warn);
            }
            if (est.state === "pickseg") return box(isEN() ? "Choose your customer segment" : "اختر قطاع العميل", "", "", warn);
            if (est.state === "mismatch") return box(`المبلغ خارج هذه الشريحة`, `الشريحة: ${est.tier.rateText}`, "المبلغ المدخل لا يقع داخل الشريحة المختارة، لذلك لا نحسب عائدًا تقديريًا", warn);
            if (est.state === "tiermin") return box(`غير متاح — الحد الأدنى لهذه المدة ${fmtEgp(est.min)} ${U}`, "", "", warn);
            if (est.state === "abovemax") return box(`غير متاح — الحد الأقصى ${fmtEgp(est.max)} ${U}`, "", "", warn);
            if (est.state === "abovetop") return box(`المبلغ فوق أعلى شريحة معلنة`, `—`, "أعلى شريحة منشورة لهذا المنتج أقل من المبلغ المدخل، ولا توجد نسبة معلنة فوقها، لذلك لا نعرض رقمًا.");
            // 5 Dec 2026 (Mohamed): an amount that falls in a real gap between two published bands — ADCB Aspire
            // at exactly 50,000, ARAB Digital at 100,000, the "999.99 ألف" / "4.999 مليون" rounding gaps — gets
            // the same notice and the official source link, instead of a bare "no band". An amount below the first
            // band keeps the old wording: that is not a boundary between two bands.
            if (est.state === "bandna" && est.gap && est.between) {
                const src = item.sourceUrl ? ` <a class="underline font-extrabold text-bordeaux" href="${String(item.sourceUrl).replace(/"/g, "&quot;")}" target="_blank" rel="noopener">${item.sourceLabel || "المصدر الرسمي"}</a>` : " —";
                return box(`المبلغ على حد فاصل بين شريحتين، راجع صفحة البنك`, src,
                    "المبلغ المدخل يقع بين آخر شريحة وأول الشريحة التالية، والبنك لم يعلن نسبة لهذا المبلغ تحديدًا، لذلك لا نعرض رقمًا. راجع صفحة البنك الرسمية وجدول الشرائح أسفل البطاقة.", "text-[13px] font-extrabold text-bordeaux", true);
            }
            if (est.state === "bandna" && est.gap) return box(`المبلغ لا يقع في أي شريحة معلنة`, `—`, "الشرائح المنشورة لهذا المنتج لا تغطي هذا المبلغ، لذلك لا نعرض رقمًا. راجع جدول الشرائح أسفل الكارت.");
            if (est.state === "zero") return box(`بدون عائد`, `الشريحة: ${est.tier.rateText}`, "البنك ينشر صفر عائد لهذه الشريحة، فالعائد المتوقع صفر.", warn);
            if (est.state === "bandna" || est.state === "tenorna") return box(`غير متاح لهذه الشريحة في المصدر`, `الشريحة: ${est.tier.rateText}`,
                (est.state === "bandna"
                    ? "لم نتأكد من المصدر هل يُحتسب سعر هذه الشريحة على كامل المبلغ أم على كل شريحة بسعرها، لذلك لا نحسب عائدًا تقديريًا"
                    : (est.why === "below" ? "المبلغ أقل من الحد الأدنى المعلن لجدول الأسعار" : est.why === "above" ? "النشرة لا تعلن سعرًا لهذا المبلغ، ويُرجع فيه لإدارة البنك" : "المعدل المعلن لهذه الشريحة غير محدد بسعر واحد، لذلك لا نحسب عائدًا تقديريًا")), warn);
            if (est.state === "maturity") return boxFig(`${fmtEgp(est.total)} ${U} إجماليًا عند الاستحقاق`, `${est.units} شهادة × 1,000 دولار — بعد ${est.years} سنوات`,
                `طريقة الحساب: تُباع الشهادة كاملة فقط بسعر ${est.price} دولار وتُسترد بـ 1,000 دولار عند الاستحقاق. بمبلغك تشتري ${est.units} شهادة (${fmtEgp(est.cost)} دولار)، والعائد = ${est.units} × (1,000 − ${est.price}). المتبقي غير المستثمر: ${fmtEgp(est.left)} دولار. (يعادل 2.25% سنوياً مركباً) قبل الضرائب والمصاريف`);
            if (est.state === "upfront") return boxFig(`${fmtEgp(est.list[0].total)} جم تُدفع مقدماً`, `المبلغ × ${est.list.map(x => x.pct).join("% أو ")}% عن كامل المدة`,
                `${est.list.map(x => (x.label ? x.label + ": " : "") + fmtEgp(x.total) + " جم").join(" / ")} — العائد يُدفع مرة واحدة عند الإصدار، قبل الضرائب والمصاريف`);
            if (est.state === "pctvalue" && payoutInfo(item).prepaid) return boxFig(`${fmtEgp(est.total)} جم تُدفع مقدماً عند الإصدار`, `المبلغ × ${est.pct}% عن كامل المدة — عائد مقدم`,
                "لا يوجد صرف دوري: يُصرف العائد مجمّعاً في نهاية المدة. قبل الضرائب والمصاريف");
            if (est.state === "freqna") return box(`غير متاح في المصدر`, `${isEN() ? "Frequency" : "الدورية"}: ${payLabelOf(est.freq)}`, (est.excessNa
                    ? (isEN() ? "The bank does not publish this payout frequency for the savings tiers the extra amount is paid on, so no figure is shown." : "البنك لا ينشر هذه الدورية على شرائح التوفير العادي التي يُحتسب عليها الجزء الزائد، لذلك لا نعرض رقمًا.")
                    : (isEN() ? "The bank does not publish a rate for this payout frequency on this account, so no figure is shown." : "البنك لا ينشر عائدًا لهذه الدورية لهذا الحساب، لذلك لا نعرض رقمًا.")), warn, true);
            // 28 Dec 2026 (Mohamed, via main): a certificate priced off the announced CBE corridor publishes a
            // formula, not a rate. The box states the formula and says what it is; no figure is computed while
            // the corridor rate itself has not been read from its official source.
            {
                const _corrRow = (item.tiers || []).map(t => String((t && t.rate) || "")).find(x => /كوريدور/.test(x));
                if (est.state === "na" && _corrRow) {
                    const _f = _corrRow.replace(/\s*سنوياً\s*$/, "").trim();
                    return box(isEN() ? `Rate: ${trEn(_f)}` : `العائد: ${_f}`,
                        isEN() ? "Calculated on the CBE announced corridor rate once it is announced" : "يُحتسب على سعر الكوريدور المعلن من البنك المركزي عند إعلانه",
                        item.calcNote || "", "text-base sm:text-lg font-black text-bordeaux", true);
                }
            }
            if (est.state === "na") return box(`غير متاح في المصدر`, "", item.calcNote || "");
            if (est.cum !== null) return boxFig(`${fmtEgp(est.cum)} ${U} إجماليًا عند الاستحقاق`, `المبلغ × ${est.cumPct}% إجمالي العائد`,
                `لا يوجد صرف شهري: العائد يُصرف مجمّعاً في نهاية المدة (${est.cumNote || ""}) قبل الضرائب والمصاريف` + (est.tier && est.tier.assumed ? " — أساس الاحتساب: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله" : ""), undefined, true, undefined, erRows(item, est, U, { figureIsTotal: true, annual: null }));
            // 10 Dec 2026 (Mohamed): one line per year for a declining certificate.
            const YRS = (state.amount > 0 && !est.multi && !(est.tier && est.tier.kind === "tenor")) ? yearTiers(item) : [];
            if (YRS.length) {
                const YU = isEN() ? "EGP" : S("unit");
                // 10 Dec 2026 (Mohamed): the headline is what the certificate pays each payout period, year by
                // year - a monthly certificate shows the monthly amount. The computed annual figure per year
                // sits behind (i) with its arithmetic.
                // 15 Dec 2026 (Mohamed): the label and the divisor follow the payout row the visitor picked,
                // not the product's default frequency. The annual figure is untouched.
                const _selP = selTier(item);
                const PPY = (_selP && Array.isArray(_selP.per)) ? (_selP.per.length ? ({d:365,w:52,m:12,q:4,s:2}[_selP.per[0]] || 1) : 1) : payoutPerYear(item);
                const perWord = isEN() ? (PPY === 12 ? "per month" : PPY === 4 ? "per quarter" : PPY === 2 ? "per half-year" : PPY === 365 ? "per day" : "per year")
                                       : (PPY === 12 ? "شهرياً" : PPY === 4 ? "ربع سنوياً" : PPY === 2 ? "نصف سنوياً" : PPY === 365 ? "يومياً" : "سنوياً");
                const rows = YRS.map(y => {
                    const ann = Math.round(state.amount * y.pct / 100), each = PPY > 1 ? Math.round(ann / PPY) : ann;
                    return `<span class="er-yr">${isEN() ? trEn(y.label) : y.label}: <bdi dir="ltr">≈ ${fmtEgp(each)} ${YU}</bdi> ${perWord}</span>`;
                }).join("");
                // 22 Dec 2026 (Mohamed, via main): the average of the published years is not a rate the bank prints,
                // so it lives behind the (i) as «متوسط العائد المتوقع» with the years it averages - the box itself
                // keeps the year-by-year figures.
                const _avgY = YRS.reduce((acc, y) => acc + y.pct, 0) / YRS.length;
                const _avgLine = isEN()
                    ? `Expected average: <bdi dir="ltr">${_avgY.toFixed(2)}%</bdi> (the average of the ${YRS.length} published years)`
                    : `متوسط العائد المتوقع: <bdi dir="ltr">${_avgY.toFixed(2)}%</bdi> (متوسط السنوات ${YRS.length === 3 ? "الثلاثة" : "المعلنة"})`;
                const moreY = _avgLine + "<br>" + YRS.map(y => {
                    const ann = Math.round(state.amount * y.pct / 100);
                    return isEN()
                        ? `${trEn(y.label)}: <bdi dir="ltr">${fmtEgp(ann)}</bdi> ${YU} per year = <bdi dir="ltr">${fmtEgp(state.amount)}</bdi> × <bdi dir="ltr">${y.pct}%</bdi>`
                        // 22 Dec 2026 (main, on Mohamed's review): the percent sign must read after the number,
                        // the same way it does in the box above - an LTR isolate around "22%" stops the bidi
                        // engine from printing it as "%22".
                        : `${y.label}: <bdi dir="ltr">${fmtEgp(ann)}</bdi> ${YU} سنوياً = <bdi dir="ltr">${fmtEgp(state.amount)}</bdi> × <bdi dir="ltr">${y.pct}%</bdi>`;
                }).join("<br>");
                // 21 Dec 2026 (Mohamed, via main): the total of a declining certificate is exact - the sum of
                // the yearly rates the bank itself publishes - so it is shown under the yearly figures.
                const sumY = YRS.reduce((acc, y) => acc + Math.round(state.amount * y.pct / 100), 0);
                return boxFig(rows, `${isEN() ? "On" : "على مبلغ"} ${fmtEgp(state.amount)} ${YU} · ${isEN() ? "before tax and fees" : "قبل الضرائب والمصاريف"}`, moreY, "text-[13px] font-black text-bordeaux er-yrs", true, undefined, erRows(item, est, U, { total: sumY, per: false }));
            }
            let fig, basis = "", more = "";
            // 16 Dec 2026 (Mohamed): a published rate with more than two decimals is shown as the bank prints it,
            // not rounded - rounding 1.98548 to 1.99 would show a number the bank never published.
            const R = est.rate, R2 = (R === null || R === undefined || !Number.isFinite(Number(R))) ? R : fmtRate(R);
            if (est.multi) {
                // Same payout-first rule when one band carries a rate per payout frequency: show what the first
                // published frequency pays, keep the annual equivalent on the basis line.
                const m0 = est.multi[0];
                const N0 = {w: 52, m: 12, q: 4, s: 2}[m0.k], L0 = {w: "أسبوعيًا", m: "شهريًا", q: "ربع سنويًا", s: "نصف سنويًا"}[m0.k];
                fig = N0 ? `≈ ${fmtEgp(Math.round(m0.annual / N0))} ${U} ${L0}` : `${fmtEgp(m0.annual)} ${U} سنويًا`;                const m0r = Number(m0.r).toFixed(2);
                // 10 Dec 2026 (Mohamed): the rate is already printed in the rate box, so the basis line keeps the
                // amount, the annual figure and the divisor, never the same percentage again.
                basis = N0 ? `${fmtEgp(m0.annual)} ${U} سنويًا ÷ ${N0}` : "";
                more = "طريقة الحساب: المبلغ × معدل الشريحة حسب دورية الصرف — " + returnCaveat(item);
            } else if (est.tier && est.tier.kind === "tenor") {
                // 19 Dec 2026: the English page was printing «إجماليًا» after the figure here, because the
                // number had already been switched to EGP and the text map no longer matched.
                fig = (est.totalHi !== null && est.totalHi !== undefined)
                    ? (isEN() ? `from ≈ ${fmtEgp(est.total)} to ≈ ${fmtEgp(est.totalHi)} ${U}` : `من ≈ ${fmtEgp(est.total)} إلى ≈ ${fmtEgp(est.totalHi)} ${U}`)
                    : (isEN() ? `≈ ${fmtEgp(est.total)} ${U} in total` : `≈ ${fmtEgp(est.total)} ${U} إجماليًا`);
                basis = est.tier.fracLo !== undefined ? `المبلغ × ${R2}% × مدة الوديعة` : (est.tier.days ? `المبلغ × ${R2}% × ${est.tier.days} يوم ÷ 365` : (est.tier.months === 12 ? `المبلغ × ${R2}% لمدة 12 شهرًا` : `المبلغ × ${R2}% × ${est.tier.months} شهر ÷ 12`));
                more = "طريقة الحساب: " + (est.tier.fracLo !== undefined ? `المبلغ × ${R2}% × (مدة الوديعة بالسنة)، بين أول الشريحة وآخرها` : (est.tier.days ? `المبلغ × ${R2}% × ${est.tier.days} يوم ÷ 365` : `المبلغ × ${R2}% × ${est.tier.months} شهر ÷ 12`)) + " — " + returnCaveat(item);
            } else {
                // 5 Dec 2026 (Mohamed): the figure is the money the reader actually gets per payout period -
                // daily for daily products, monthly/quarterly/semi-annually by payout - with the annual
                // equivalent kept on the basis line.
                const ann = `${fmtEgp(est.annual)} ${U} سنويًا`;
                const _TM = termMonths(item);
                if (_TM && _TM < 12 && !est.multi) {
                    // 15 Dec 2026 (Mohamed): a product shorter than a year shows the money the reader gets for the
                    // whole term; the annual rate stays on the basis line.
                    const _tot = Math.round(est.base * R * (_TM / 12) / 100);
                    const _mLab = _TM === 1 ? "شهر" : (_TM === 0.5 ? "نصف شهر" : (_TM < 1 ? Math.round(_TM * 30) + " يوم" : Math.round(_TM) + " شهور"));
                    // 19 Dec 2026: the CIB segment cards now reach this figure, so the English page builds the
                    // line itself instead of leaving Arabic around the number.
                    if (isEN()) return boxFig(`≈ ${fmtEgp(_tot)} ${U} in total over ${_TM === 1 ? "1 month" : (_TM < 1 ? Math.round(_TM * 30) + " days" : Math.round(_TM) + " months")}`,
                        `${ann} · rate ${R2}%`, `How it is worked out: amount × ${R2}% × (${_TM} months ÷ 12) — before tax and fees`, undefined, false, undefined, erRows(item, est, U, { figureIsTotal: true }));
                    return boxFig(`≈ ${fmtEgp(_tot)} ${U} إجماليًا على ${_mLab}`, `${ann} · المعدل ${R2}%`,
                        `طريقة الحساب: المبلغ × ${R2}% × (${_mLab} ÷ 12) — قبل الضرائب والمصاريف`, undefined, false, undefined, erRows(item, est, U, { figureIsTotal: true }));
                }
                // 19 Dec 2026 (Mohamed): a card the bank publishes without a payout frequency pays once, at
                // maturity, so the figure is the money for the whole term - read from a duration the short-term
                // branch above cannot parse ("أسبوع", "شهر", "شهرين", "ثلاثة أشهر").
                // 19 Dec 2026 (main): one label, one behaviour. Every card that pays at maturity and has a
                // single published term shows the money for that term - the 83 the rule just created and the
                // 85 that already said so, including the short ones ("شهر", "أسبوع"). A composite duration
                // ("من أسبوع إلى سنة") has no single term, so it keeps the annual figure.
                if (payoutInfo(item).end) {
                    const _TW = termMonthsWide(item);
                    if (_TW && !est.multi) {
                        const _tot2 = Math.round(est.base * R * (_TW / 12) / 100);
                        const _days = Math.round(_TW * 30);
                        const _lab = _days <= 7 ? "أسبوع" : (_days <= 14 ? "أسبوعين" : (_TW < 1 ? _days + " يوم" : (_TW === 1 ? "شهر" : (_TW === 2 ? "شهرين" : Math.round(_TW) + " شهور"))));
                        // 19 Dec 2026 (main): the English line ran past the one-line figure slot and was cut
                        // with an ellipsis, so it is worded short - "total for 1 month" - for every term.
                        // the English wording has to fit the one-line figure slot on a 390px phone; "total for
                        // 12 months" was clipped, "for 12 months" fits (measured, not guessed)
                        if (isEN()) return boxFig(`≈ ${fmtEgp(_tot2)} ${U} for ${_days <= 14 ? (_days === 7 ? "1 week" : "2 weeks") : (_TW === 1 ? "1 month" : (_TW === 2 ? "2 months" : Math.round(_TW) + " months"))}`,
                            `${ann} · rate ${R2}%`, `How it is worked out: amount × ${R2}% × (${Math.round(_TW * 100) / 100} months ÷ 12) — before tax and fees`, undefined, false, undefined, erRows(item, est, U, { figureIsTotal: true }));
                        return boxFig(`≈ ${fmtEgp(_tot2)} ${U} إجماليًا على ${_lab}`, `${ann} · المعدل ${R2}%`,
                            `طريقة الحساب: المبلغ × ${R2}% × (${_lab} ÷ 12) — قبل الضرائب والمصاريف`, undefined, false, undefined, erRows(item, est, U, { figureIsTotal: true }));
                    }
                }
                const pk = (est.per || []).filter(k => k !== "d");
                fig = `${fmtEgp(est.annual)} ${U} ${isEN() ? "a year" : "سنويًا"}`;
                if (est.daily !== null && est.daily !== undefined) {
                    basis = `${ann} ÷ 365`;
                } else if (pk.length) {
                    const N = {w: 52, m: 12, q: 4, s: 2}[pk[0]];
                    basis = `${ann} ÷ ${N}`;
                } else {
                    basis = "";
                }
                if (est.freq && payOptions(item).list.length > 1) basis = (basis ? basis + " · " : "") + `${isEN() ? "rate" : "المعدل"} ${R2}% (${payLabelOf(est.freq)})`;
                if (est.corridor) basis = (basis ? basis + " · " : "") + est.corridor.formula;
                // 22 Dec 2026 (Mohamed, via main): a weekly-paying certificate over a fixed term printed one
                // week's money as the term total. Its rate is fixed and its term published, so the money over the
                // whole term is shown next to the annual figure - amount x rate x the published years.
                // (the total over the term is printed once, as its own row under the figure - never twice)
                // 15 Dec 2026 (Mohamed): a rate the bank publishes as a floor is shown as a floor, not as an
                // expected return - the figure is the minimum the bank promises.
                if (/لا يقل عن/.test(String(item.rateDisplay || ""))) { fig = (isEN() ? "At least " : "لا يقل عن ") + fig; basis = (basis ? basis + " · " : "") + (isEN() ? "published minimum" : "الحد الأدنى المعلن"); }
                if (est.excess) basis = (basis ? basis + " · " : "") + `أول ${fmtEgp(est.base)} ${U} بمعدل ${R2}% + الباقي ${fmtEgp(est.excess.amount)} ${U} بمعدل ${est.excess.rate}%`;
                more = `طريقة الحساب: ${est.excess ? "عائد الجزء الأول + عائد الباقي" : est.per.length === 0 ? "المبلغ × " + R2 + "% سنويًا" : (est.per.length === 1 ? "المبلغ × " + R2 + "% سنويًا ÷ " + {d: 365, w: 52, m: 12, q: 4, s: 2}[est.per[0]] : "المبلغ × " + R2 + "% سنويًا ÷ عدد دورات الصرف")} — ${returnCaveat(item)}`
                    + (est.tier && est.tier.assumed ? " — الحساب تقريبي: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله" : "")
                    + (est.why === "step" ? ` — يُشترى المنتج بمضاعفات ${fmtEgp(est.step)} ${U}: العائد محسوب على ${fmtEgp(est.base)} ${U}، والمتبقي غير المستثمر ${fmtEgp(est.left)} ${U}` : "")
                    + (est.why === "cap" ? ` — العائد محسوب على أول ${fmtEgp(est.base)} ${U} فقط (الحد الأقصى المعلن للاحتساب)` + (est.excess ? `: أول ${fmtEgp(est.base)} ${U} بمعدل الحساب (${fmtEgp(est.firstAnnual)}) + الباقي ${fmtEgp(est.excess.amount)} ${U} بشريحة التوفير ${est.excess.rate}% (${fmtEgp(est.excess.annual)})` : "") + (item.capNote ? " — " + (isEN() && typeof trEn === "function" ? trEn(item.capNote) : item.capNote) : "") : "");
                if (est.segNote) more += " — " + est.segNote;
                if (est.termX && est.termX.kind === "total") more += ` — ≈ ${fmtEgp(est.termX.total)} ${U} إجمالي العائد خلال مدة المنتج (${est.termX.years === 2 ? "سنتان" : est.termX.years + " سنوات"})` + (est.termX.grad ? "، محسوب بمعدل كل سنة على حدة بدون تركيب" : ", بدون تركيب: العائد يُصرف دوريًا");
            }
            // 16 Dec 2026 (Mohamed): a capped account shows the two parts side by side, each with its own
            // published rate for the chosen frequency, so the visitor can check every part on its own.
            if (est.excess && est.excess.annual !== undefined) {
                const N = { d: 365, w: 52, m: 12, q: 4, s: 2, y: 1 }[est.freq] || 0;
                const L = payLabelOf(est.freq);
                const tot = est.firstAnnual + est.excess.annual;
                const pw = { d: isEN() ? "per day" : "يوميًا", m: isEN() ? "per month" : "شهريًا", q: isEN() ? "per quarter" : "ربع سنويًا", s: isEN() ? "per half-year" : "نصف سنويًا", y: isEN() ? "per year" : "سنويًا" }[est.freq] || "";
                fig = `${fmtEgp(tot)} ${U} ${isEN() ? "a year" : "سنويًا"}`;
                basis = "";
                const moreEx = (isEN()
                    ? `The bank publishes the youth rate up to 20,000 EGP and says anything above that earns on its announced savings-account tiers${item.capNote ? " (" + (typeof trEn === "function" ? trEn(item.capNote) : "") + ")" : ""}. Every figure above is the bank's published rate for the frequency you picked.`
                    : `البنك ينشر عائد حساب الشباب حتى 20,000 جم، وينص على أن ما يزيد عنها يُحتسب وفق شرائح حسابات التوفير المعلنة${item.capNote ? " (" + item.capNote + ")" : ""}. كل رقم فوق هو نسبة البنك المنشورة للدورية التي اخترتها.`);
                const brk = perLineHtml(tot, est.freq, U)
                    + `<br>${isEN() ? "First part" : "الجزء الأول"}: ${fmtEgp(est.base)} ${U} × ${R2}% (${L}) = <b>${fmtEgp(est.firstAnnual)} ${U}</b> ${isEN() ? "a year" : "سنويًا"}`
                    + `<br>${isEN() ? "Remaining" : "الجزء المتبقي"}: ${fmtEgp(est.excess.amount)} ${U} × ${fmtRate(est.excess.rate)}% (${L}) — ${isEN() && typeof trEn === "function" ? trEn(est.excess.label) : est.excess.label} = <b>${fmtEgp(est.excess.annual)} ${U}</b> ${isEN() ? "a year" : "سنويًا"}`
                    + `<br>${isEN() ? "Total" : "المجموع"}: <b>${fmtEgp(tot)} ${U}</b> ${isEN() ? "a year" : "سنويًا"}${N > 1 ? ` ÷ ${N}` : ""}`;
                return boxFig(fig, basis, brk + "<br>" + moreEx, undefined, true, undefined, erRows(item, est, U, { annual: tot, freq: est.freq }));
            }
            if (est.segBelow) basis = est.segBelow + (basis ? " · " + basis : "");
            if (state.amount && basis) basis = `على مبلغ ${fmtEgp(state.amount)} ${U} · ` + basis;
            // 21 Dec 2026 (Mohamed, via main): a term deposit's figure is already the total for its term, so the
            // total row is skipped there; the periodic row is shown whenever the payout is more often than yearly.
            const _figIsTot = !!(est.tier && est.tier.kind === "tenor" && est.total !== null && est.total !== undefined);
            const _yrs = (termMonthsWide(item) || 0) / 12;
            const _annualRows = (est.annual !== undefined && est.annual !== null) ? est.annual
                : (_figIsTot && _yrs ? Math.round(est.total / _yrs) : null);
            const _pfN = { d: 365, w: 52, m: 12, q: 4, s: 2, y: 1 }[erFreqCode(item, est)] || 1;
            return boxFig(fig, basis, (_pfN > 1 ? "" : perLineHtml(est.annual, est.freq, U)) + (more ? (_pfN > 1 ? "" : "<br>") + more : ""), undefined, false, undefined, erRows(item, est, U, { annual: _annualRows, figureIsTotal: _figIsTot, freq: est.freq }));
        }

        // 8 Dec 2026 (Mohamed): the numbers on the site are counted, never typed. One source of truth for the
        // whole site: every product held in every currency (the EGP set plus the USD set), the banks that hold
        // them, and the funds. Anything that shows a product or bank count reads from here, so the data can move
        // and no two places can disagree.
        const KB_SEEN = { products: new Map(), funds: new Map(), banks: new Set() };
        function kbTotals() {
            const add = kb => {
                if (!kb) return;
                (kb.products || []).forEach(p => {
                    if (p && p.id && !p.unverified && !p.discontinued) {
                        KB_SEEN.products.set(p.id, p);
                        if (p.bankId) KB_SEEN.banks.add(p.bankId);
                    }
                });
                (kb.funds || []).forEach((f, i) => {
                    if (f && !f.discontinued) KB_SEEN.funds.set(f.id || f.name || ("f" + i), f);
                });
            };
            add(KB_EGP); add(USD_DATA); if (FX_DATA) Object.values(FX_DATA).forEach(add); add(KNOWLEDGE_BASE);
            return { products: KB_SEEN.products.size, banks: KB_SEEN.banks.size, funds: KB_SEEN.funds.size };
        }
        window.kbTotals = kbTotals;

        // 5 Dec 2026 (Mohamed): one line above the calculator that says how much there is to compare.
        // The numbers are counted from the data actually loaded, never typed in by hand.
        // 8 Dec 2026 (Mohamed): the line counts the whole site, not the currency on screen.
        function updateCompareLine() {
            const el = document.getElementById("compare-line"); if (!el) return;
            // 18 Dec 2026: this line counts every currency, so it is written only once the currency files are
            // in. Until then it stays exactly as it is before the data lands (empty) - never a smaller number
            // that jumps when the rest arrives.
            if (!CURRENCY_DATA_READY || !EGP_FULL_LOADED) return;
            const tt = kbTotals();
            // stand-ins for the counted totals: the template below reads only .length and .size, and these
            // carry the whole-site counts instead of the currency on screen
            const ps = Array.from({ length: tt.products });
            const banks = new Set(Array.from({ length: tt.banks }, (_, i) => i));
            const funds = tt.funds;
            if (!ps.length) { el.textContent = ""; el.classList.add("hidden"); return; }
            el.classList.remove("hidden");
            el.innerHTML = `<span class="cl-seg">قارن بين <span class="text-base sm:text-lg font-black">${ps.length.toLocaleString("en-US")}</span> منتج في <span class="text-base sm:text-lg font-black">${banks.size}</span> بنك</span>${funds ? `<span class="cl-seg font-bold text-gray-600"> + ${funds} صندوق استثمار</span>` : ""}`;
        }
        window.updateCompareLine = updateCompareLine;

        // 5 Dec 2026 (Mohamed): pick up to 3 products and see them side by side. Every cell is read from the
        // same product objects the cards render from, so nothing here can drift from a card.
        const CMP = { ids: [] };
        function cmpItem(id) { return (KNOWLEDGE_BASE.products || []).find(p => p.id === id); }
        function cmpToggle(id) {
            const at = CMP.ids.indexOf(id);
            if (at >= 0) CMP.ids.splice(at, 1);
            else { if (CMP.ids.length >= 3) { cmpToast("الحد الأقصى 3 منتجات في المقارنة"); return; } CMP.ids.push(id); }
            const b = document.getElementById("cmpbtn-" + id);
            if (b) { const on = CMP.ids.includes(id); b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "✓ في المقارنة" : "قارن"; }
            cmpBar();
        }
        function cmpBar() {
            let bar = document.getElementById("cmp-bar");
            if (!bar) { bar = document.createElement("div"); bar.id = "cmp-bar"; document.body.appendChild(bar); }
            if (!CMP.ids.length) { bar.classList.remove("show"); bar.innerHTML = ""; document.body.classList.remove("cmp-active"); return; }
            bar.classList.add("show");
            document.body.classList.add("cmp-active");
            bar.innerHTML = `<span class="cmp-n">في المقارنة: ${CMP.ids.length} من 3</span>
                <button type="button" class="cmp-go" onclick="cmpOpen()">اعرض المقارنة</button>
                <button type="button" class="cmp-clr" onclick="cmpClear()">مسح</button>`;
        }
        function cmpClear() { CMP.ids.slice().forEach(id => cmpToggle(id)); }
        function cmpToast(msg) {
            let t = document.getElementById("cmp-toast");
            if (!t) { t = document.createElement("div"); t.id = "cmp-toast"; t.style.cssText = "position:fixed;left:50%;bottom:78px;transform:translateX(-50%);z-index:90;background:var(--eb-ink);color:var(--eb-white);font-size:12px;font-weight:900;padding:8px 14px;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.25);transition:opacity .3s"; document.body.appendChild(t); }
            t.textContent = msg; t.style.opacity = "1";
            clearTimeout(t._h); t._h = setTimeout(() => { t.style.opacity = "0"; }, 1800);
        }
        function cmpOpen() {
            const items = CMP.ids.map(cmpItem).filter(Boolean);
            if (items.length < 2) { cmpToast("اختار منتجين على الأقل"); return; }
            let m = document.getElementById("cmp-modal");
            if (!m) { m = document.createElement("div"); m.id = "cmp-modal"; m.onclick = e => { if (e.target === m) cmpClose(); }; document.body.appendChild(m); }
            const payoutOf = it => (it.tiers || []).some(t => { const k = tierKind(t); return k === "tenor" || k === "payout"; }) ? payPickWhere(it) : it.payout;
            const cell = it => ({
                "البنك": `${(KNOWLEDGE_BASE.banks[it.bankId] || {}).nameAr || ""}`,
                "المنتج": `<b>${it.name}</b>${it.subtitle ? `<span style="display:block;color:#777;font-weight:700">${it.subtitle}</span>` : ""}`,
                "العائد السنوي": `<b>${termHeadline(it)}</b>`,
                "المدة": `${it.duration}${termLine(it)}`,
                "الحد الأدنى": it.minAmount,
                "دورية الصرف": payoutOf(it),
                "المصدر": `<a href="${it.sourceUrl}" target="_blank" rel="noopener noreferrer" style="color:var(--eb-ink);font-weight:800;text-decoration:underline">${it.sourceLabel} ↗</a><span style="display:block;color:#999;font-weight:700">مراجعة: ${it.reviewedDate}</span>`
            });
            const rows = ["البنك", "المنتج", "العائد السنوي", "المدة", "الحد الأدنى", "دورية الصرف", "المصدر"];
            const data = items.map(cell);
            m.innerHTML = `<div id="cmp-card">
                <button type="button" class="cmp-x" onclick="cmpClose()" aria-label="إغلاق">×</button>
                <h3>مقارنة ${items.length} منتجات</h3>
                <p class="cmp-sub">كل الأرقام من نفس بيانات الكروت — المصدر وتاريخ المراجعة تحت كل عمود.</p>
                <div style="overflow:auto"><table class="cmp-tbl"><thead><tr><th></th>${items.map(it => `<th>${(KNOWLEDGE_BASE.banks[it.bankId] || {}).nameAr || ""}</th>`).join("")}</tr></thead>
                <tbody>${rows.map(r => `<tr><th>${r}</th>${data.map(d => `<td>${d[r]}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
                <div style="margin-top:12px;text-align:start"><button type="button" onclick="cmpClear();cmpClose()" style="border:0;border-radius:10px;padding:8px 14px;background:var(--eb-cream-2);color:var(--eb-ink);font-weight:900;font-size:12px;cursor:pointer">مسح المقارنة</button></div>
            </div>`;
            m.classList.add("show");
            document.body.style.overflow = "hidden";
        }
        function cmpClose() {
            const m = document.getElementById("cmp-modal");
            if (m) { m.classList.remove("show"); m.innerHTML = ""; }
            document.body.style.overflow = "";
        }
        document.addEventListener("DOMContentLoaded", () => {
            const a = document.getElementById("cb-amount");
            if (a) {
                a.addEventListener("input", e => cbAmountInput(e.target.value, e.target));
                a.addEventListener("blur", () => flushRender());
            }
            document.querySelectorAll("#cb-type .cb-chip").forEach(b => b.addEventListener("click", () => { state.selectedType = b.dataset.t || "all"; renderProducts(); }));
            document.querySelectorAll("#cb-rate-type .cb-chip").forEach(b => b.addEventListener("click", () => { state.selectedRate = b.dataset.r || "all"; renderProducts(); }));
        });
        window.cmpToggle = cmpToggle; window.cmpOpen = cmpOpen; window.cmpClose = cmpClose; window.cmpClear = cmpClear;

        // 6 Dec 2026 (Mohamed): typing felt slow because every keystroke rebuilt all 553 product cards
        // (~300 ms per digit in the amount, ~500 ms in the term). The state is updated on every key so the
        // value is never lost, but the heavy re-render now waits for a short pause in typing.
        let RENDER_TIMER = 0, RENDER_WAITING = false;
        function scheduleRender(delay) {
            RENDER_WAITING = true;
            clearTimeout(RENDER_TIMER);
            RENDER_TIMER = setTimeout(() => { RENDER_WAITING = false; renderProducts(); }, delay || 140);
        }
        function flushRender() { if (RENDER_WAITING) { clearTimeout(RENDER_TIMER); RENDER_WAITING = false; renderProducts(); } }
        window.flushRender = flushRender;
        // 14 Dec 2026 (Mohamed): the amount has to read as 100,000,000 instead of 100000000. The field keeps
        // the digits the visitor typed (Arabic-Indic digits stay Arabic-Indic) and only adds the group
        // separator, so parsing, filtering and every expected-return figure still read the same number.
        function groupAmount(raw) {
            const s = String(raw == null ? "" : raw);
            const arabic = /[\u0660-\u0669]/.test(s);
            const digits = arDigits(s).replace(/[^\d]/g, "");
            if (!digits) return "";
            return digits.replace(/\B(?=(\d{3})+(?!\d))/g, arabic ? "\u066C" : ",");
        }
        window.groupAmount = groupAmount;
        function cbAmountInput(v, el) {
            state.amount = parseAmount(v);
            const inp = el || document.getElementById("cb-amount");
            if (inp) {
                const caret = inp.selectionStart == null ? inp.value.length : inp.selectionStart;
                const digitsBefore = arDigits(inp.value.slice(0, caret)).replace(/[^\d]/g, "").length;
                const formatted = groupAmount(inp.value);
                if (formatted !== inp.value) {
                    inp.value = formatted;
                    let pos = 0, seen = 0;
                    while (pos < formatted.length && seen < digitsBefore) {
                        if (/\d/.test(arDigits(formatted.charAt(pos)))) seen++;
                        pos++;
                    }
                    try { inp.setSelectionRange(pos, pos); } catch (e) { }
                }
            }
            const old = document.getElementById("amount-input");
            if (old) old.value = state.amount ? fmtEgp(state.amount) : "";
            scheduleRender();
        }
        window.cbAmountInput = cbAmountInput;
        function cbTermInput() {
            const gv = id => { const el = document.getElementById(id); const n = el ? parseInt(arDigits(el.value), 10) : 0; return Number.isFinite(n) && n > 0 ? n : 0; };
            const M = Math.min(360, Math.max(0, gv("cb-y") * 12 + gv("cb-mo") + gv("cb-d") / 30));
            TERM_M = M; TERM_CHG = false;
            termAutoSel(); termUI();
            scheduleRender();
        }
        window.cbTermInput = cbTermInput;
        // 7 Dec 2026 (Mohamed): the English build sets <html lang="en"> and not the lang-en class, so a
        // runtime string asks both before it decides which language to print.
        function isEN() {
            const h = document.documentElement;
            return h.classList.contains("lang-en") || (h.getAttribute("lang") || "").toLowerCase() === "en";
        }
        // 7 Dec 2026 (Mohamed): Arabic number rule for the fund counter.
        // 0 -> no number, 1 -> صندوق واحد, 2 -> صندوقان, 3-10 -> N صناديق, 11+ -> N صندوق.
        function fundCountText(n, en) {
            if (en === undefined) en = isEN();
            if (!n || n <= 0) return en ? "No funds" : "لا توجد صناديق";
            if (en) return n === 1 ? "1 fund" : `${n} funds`;
            if (n === 1) return "صندوق واحد";
            if (n === 2) return "صندوقان";
            if (n <= 10) return `${n} صناديق`;
            return `${n} صندوق`;
        }
        // 7 Dec 2026 (Mohamed): the summary card title follows the product type.
        const TOP_TITLES = {
            all: ["أعلى وعاء ادخاري", "Top savings product"],
            certificates: ["أعلى شهادة", "Top certificate"],
            deposits: ["أعلى وديعة", "Top deposit"],
            accounts: ["أعلى حساب", "Top account"]
        };
        function erFigure(p) {
            const t = document.createElement("div");
            t.innerHTML = erBoxHtml(p) || "";
            const b = t.querySelector(".er-b");
            if (b) { const btn = b.querySelector("button"); if (btn) btn.remove(); }
            const f = t.querySelector(".er-f");
            return { fig: f ? f.textContent.trim() : "", basis: b ? b.textContent.trim() : "" };
        }
        function compactFig(s) {
            const m = String(s || "").match(/([\d.,]+)\s*(جم|جنيه|دولار|USD|\$)/);
            if (!m) return "";
            const unit = /دولار|USD|\$/.test(m[2]) ? "USD" : "جم";
            return m[1] + " " + unit;
        }
        function topFilterList() {
            return (KNOWLEDGE_BASE.products || []).filter(p =>
                (state.selectedType === "all" || p.category === state.selectedType) &&
                (state.selectedMode === "all" || (state.selectedMode === "islamic") === !!p.islamic) &&
                (state.selectedRate === "all" || p.rateType === state.selectedRate) &&
                termOk(p) && !termUnknown(p));
        }
        // 8 Dec 2026 (Mohamed): the English site gets its own cut of the explainer (v11-en-*). One table decides
        // which file family the box uses, so the poster, the sources and the language toggle can never disagree.
        // 22 Dec 2026 (Mohamed, via main): the four v16 cuts replace v14 in the box. The file family carries the
        // cut, so the poster, the sources and the language toggle can never point at two different cuts.
        const PE_CUT = "v16-";
        const PE_CUT_VER = "16";
        function peBase() { return PE_CUT + (isEN() ? "en-" : ""); }
        // 8 Dec 2026 (Mohamed): the explainer starts on its poster with a visible play button. The button only
        // exists so the poster face says "this is a video you can start", it never covers a running video.
        function pePlayLabel() { return isEN() ? "Play the explainer" : "شغّل الشرح"; }
        function peTapHint(on) {
            const pe = document.getElementById("products-empty");
            if (pe) pe.classList.toggle("pe-tap", !!on);
        }
        // 15 Dec 2026 (Mohamed): the number in the sentence comes from the same count the page prints elsewhere
        // (kbTotals), never typed by hand - the hardcoded 1,128 outlived the card that was removed.
        function peCopyText() {
            let n = 0, nb = 0;
            // 20 Dec 2026 (Mohamed): the EGP slice arrives on a warm-up, so an early render used to print a
            // partial count (339/32) that looked like an old hand-typed number. Print the number only once the
            // full data set is in; peSyncLabels() runs again when it lands.
            try { if (typeof egpRankingReady === "function" && !egpRankingReady()) return isEN()
                ? "A few simple taps let you choose and compare the products across Egypt's banks"
                : "لمسات بسيطة تمكنك الاختيار والمقارنة بين منتجات البنوك في مصر"; } catch (e) {}
            try { const tt = kbTotals(); n = tt.products || 0; nb = tt.banks || 0; } catch (e) { n = 0; }
            if (!n) return isEN()
                ? "A few simple taps let you choose and compare the products across Egypt's banks"
                : "لمسات بسيطة تمكنك الاختيار والمقارنة بين منتجات البنوك في مصر";
            const N = n.toLocaleString("en-US"), B = String(nb);
            return isEN()
                ? `A few simple taps let you choose and compare ${N} products across ${B} banks in Egypt`
                : `لمسات بسيطة تمكنك الاختيار والمقارنة بين ${N} منتج في ${B} بنك في مصر`;
        }
        // the sentence labels the hidden line, the poster's alt and the video's aria-label; one place to move them
        function peSyncLabels() {
            const pe = document.getElementById("products-empty");
            if (!pe || !pe.getAttribute("data-built")) return;
            const copy = peCopyText();
            const p = pe.querySelector(".pe-h");
            if (p) p.textContent = copy;
            const v = pe.querySelector("video");
            if (v) v.setAttribute("aria-label", copy);
            const im = pe.querySelector(".pe-poster");
            if (im) im.setAttribute("alt", copy);
        }
        // 22 Dec 2026 (Mohamed, via main): the desktop poster was 1280px wide in a 1054px box. The 1054 copy is
        // offered first and the wide one stays for a 2x screen, so nothing looks softer on a retina display.
        // the video's poster attribute is a single URL (no srcset), so it takes the size the box actually shows
        function pePosterSmall(poster) {
            if (window.matchMedia("(max-width: 767px)").matches) return poster;
            return poster.replace(/\.webp$/, "-1054.webp");
        }
        function pePosterSrcset(poster) {
            if (window.matchMedia("(max-width: 767px)").matches) return "";
            return ' srcset="' + poster.replace(/\.webp$/, "-1054.webp") + ' 1054w, ' + poster + ' 1280w" sizes="(max-width: 767px) 92vw, 1054px"';
        }
        function pePosterName() {
            return peBase() + (window.matchMedia("(max-width: 767px)").matches ? "mobile-poster.webp" : "desktop-poster.webp");
        }
        function productsEmptyHtml() {
            const en = isEN();
            // 7 Dec 2026 (Mohamed): the empty state is a recorded video, not a live DOM animation. No src and
            // no autoplay here on purpose: nothing is fetched until the box comes near the viewport.
            // 8 Dec 2026 (Mohamed): one message on screen, never two. While the video runs the box holds the video
            // alone. When the video cannot run (the 2G/3G/saveData guard, no decoder, a refused play()) the box holds
            // the poster alone, and the poster carries the sentence as its label. The page-level line stays hidden
            // and appears only if the poster image itself fails to load.
            const copy = peCopyText();
            // 8 Dec 2026 (Mohamed): the poster is set here, not on approach, so the box shows the card from its
            // first paint and never sits as an empty frame waiting for the file.
            const poster = peMediaBase() + pePosterName() + "?v=" + PE_CUT_VER;
            // 22 Dec 2026 (Mohamed, via main): no caption track on the explainer. The video has no sound and the
            // sentence was a label nobody asked for, drawn by the browser over the frame. It is gone, and nothing
            // visible is added to this box without his word.
            return `<p class="pe-h" style="display:none">${copy}</p>
                <div class="pe-video-wrap"><img class="pe-poster" src="${poster}"${pePosterSrcset(poster)} alt="${copy}" loading="eager" decoding="async"><video class="pe-video" muted loop playsinline preload="none" poster="${pePosterSmall(poster)}"
                    disablepictureinpicture aria-label="${copy}"></video>
                    <button class="pe-play" type="button" aria-label="${pePlayLabel()}"><span class="pe-play-tri"></span></button></div>`;
        }
        function topStep(kind) {
            const jump = (el, alsoFocus) => {
                if (!el) return;
                el.scrollIntoView({ block: "center", behavior: "smooth" });
                if (alsoFocus) setTimeout(() => { try { el.focus({ preventScroll: true }); } catch (e) {} }, 400);
            };
            if (kind === "amount") jump(document.getElementById("cb-amount"), true);
            else if (kind === "term") jump(document.getElementById("cb-d"), true);
            else if (kind === "bank") jump(document.getElementById("cb-bank"), true);
            else if (kind === "type") { const box = document.getElementById("cb-type"); jump(box ? box.querySelector(".cb-chip") : null, true); }
        }
        window.topStep = topStep;

        // 7 Dec 2026 (Mohamed): the empty-products state is a recorded video (assets/media/v11-*). The DOM
        // animation is gone. The file is attached only when the box comes within 200px of the viewport, so
        // first load carries none of it.
        // 8 Dec 2026 (Mohamed): nothing marks the explainer as seen any more. No session flag, no storage key,
        // so nothing can permanently kill it in a tab and nothing leaks between /preview/ and the live site.
        // 8 Dec 2026 (Mohamed): the page-level sentence is never shown next to the poster or the video. It is
        // revealed only when the poster image itself cannot load, so the box is never wordless.
        function peCopy(show) {
            const pe = document.getElementById("products-empty");
            const p = pe && pe.querySelector(".pe-h");
            if (p) p.style.display = show ? "" : "none";
        }
        function peMediaBase() { return (location.pathname.indexOf("/preview/") >= 0 ? "../" : "") + "assets/media/"; }
        // a slow or metered connection gets the poster and a tap, never an automatic download
        function peSlow() {
            const c = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
            if (!c) return false;
            if (c.saveData) return true;
            return /(^|-)2g$|(^|-)3g$/.test(c.effectiveType || "");
        }
        function peSources(v) {
            if (v.querySelector("source")) return;
            const add = (file, type, media) => {
                const s = document.createElement("source");
                s.src = peMediaBase() + file + "?v=" + PE_CUT_VER; s.type = type; if (media) s.media = media;
                v.appendChild(s);
            };
            const b = peBase();
            // 8 Dec 2026 (Mohamed): mp4 only. The v12 cut is h264 in an mp4, which every browser on the site's
            // supported list decodes, so there is no second encode to keep in step with it.
            add(b + "mobile.mp4", "video/mp4", "(max-width: 767px)");
            add(b + "desktop.mp4", "video/mp4", "(min-width: 768px)");
            v.load();
        }
        function pePlay(v) {
            let p = null;
            try { p = v.play(); } catch (e) { v.__needsTap = true; peTapHint(true); }
            if (p && typeof p.catch === "function") p.catch(function () { v.__needsTap = true; peTapHint(true); });
            // iOS Low Power Mode can accept play() and still not advance a frame: fall back to a tap
            setTimeout(function () { if (!v.__tapped && v.currentTime < 0.05) { v.__needsTap = true; peTapHint(true); } }, 1500);
        }
        function peArm(v) {
            if (v.__armed) return;
            v.__armed = true;
            const poster = peMediaBase() + pePosterName() + "?v=" + PE_CUT_VER;
            v.setAttribute("poster", poster);
            // the poster is the fallback face of the box; if the image itself cannot load, the words take over
            const probe = new Image();
            // 8 Dec 2026 (Mohamed): no poster and no video means no big empty frame: drop the element so the box
            // collapses to the sentence instead of holding the video's height.
            probe.onerror = function () { v.__dead = true; v.removeAttribute("poster"); v.style.display = "none"; peCopy(true); };
            probe.src = poster;
            // no decoder at all: the poster stays, nothing is downloaded
            if (!v.canPlayType || !v.canPlayType("video/mp4")) return;
            // metered or slow connection only: poster + tap, no autoplay. 7 Dec 2026 (Mohamed): the video
            // autoplays for everyone regardless of prefers-reduced-motion.
            if (peSlow()) { v.__needsTap = true; peTapHint(true); return; }
            peSources(v);
            pePlay(v);
        }
        // 8 Dec 2026 (Mohamed): the explainer owns the slot only while the calculator is untouched. Changing the
        // currency is not use; an amount, a duration, a bank, a product type, a rate type or the Islamic switch all
        // are, and each of them puts real cards in the slot (جميع البنوك included).
        function pePristine() {
            const amt = Number(state.amount) || 0;
            const term = Number(typeof TERM_M === "number" ? TERM_M : 0) || 0;
            return amt === 0 && term === 0 &&
                state.selectedBank === "ALL" &&
                state.selectedType === "all" &&
                state.selectedRate === "all" &&
                state.selectedMode === "all";
        }
        function peBoxSync() {
            const pe = document.getElementById("products-empty");
            if (!pe) return;
            pe.classList.toggle("hidden", !pe.querySelector(".pe-video"));
        }
        // stop the download and empty the box. Only the cards take the slot this way; a touch alone never does.
        function peClear() {
            const pe = document.getElementById("products-empty");
            if (!pe) return;
            const v = pe.querySelector("video");
            if (v) { try { v.pause(); v.removeAttribute("src"); while (v.firstChild) v.removeChild(v.firstChild); v.load(); } catch (e) {} }
            pe.classList.add("hidden");
            pe.innerHTML = "";
            pe.removeAttribute("data-built");
        }
        function peMountVideo() {
            const pe = document.getElementById("products-empty");
            if (!pe) return;
            const v = pe.querySelector(".pe-video");
            if (!v || v.__wired) return;
            v.__wired = true;
            const tap = () => {
                if (!v.__needsTap) return;
                v.__needsTap = false; v.__tapped = true;
                peTapHint(false);
                peSources(v);
                pePlay(v);
            };
            v.addEventListener("click", tap);
            v.addEventListener("touchend", tap);
            const btn = pe.querySelector(".pe-play");
            if (btn) btn.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); tap(); });
            // one message on screen: a running video always wins over the page-level line
            // 8 Dec 2026 (Mohamed): a video whose poster failed is hidden on purpose, so its "playing" event must
            // not take the sentence away and leave the box wordless.
            v.addEventListener("playing", function () { if (!v.__dead) peCopy(false); });
            if ("IntersectionObserver" in window) {
                const io = new IntersectionObserver(function (ents) {
                    ents.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); peArm(v); } });
                }, { rootMargin: "200px 0px" });
                io.observe(v);
            } else { peArm(v); }
            peBoxSync();
        }
        // 8 Dec 2026 (Mohamed): switching the language swaps the explainer's media in place. No reload: the
        // poster changes first, then the sources, so the box is never left with neither the video nor the poster.
        function peLangSwap() {
            const pe = document.getElementById("products-empty");
            if (!pe || !pe.getAttribute("data-built")) return;
            peSyncLabels();
            const v = pe.querySelector("video");
            if (!v) return;
            const btn = pe.querySelector(".pe-play");
            if (btn) btn.setAttribute("aria-label", pePlayLabel());
            if (v.__dead) return;                       // the poster itself failed here: the sentence is the face
            v.setAttribute("poster", peMediaBase() + pePosterName() + "?v=" + PE_CUT_VER);
            if (v.__needsTap || !v.__armed) return;     // poster-only until a tap: never start a download on a toggle
            while (v.firstChild) v.removeChild(v.firstChild);
            peSources(v);                               // re-adds the new language's sources and reloads
            pePlay(v);
            peCopy(false);
        }
        window.peLangSwap = peLangSwap;


        /* ===== 22 Dec 2026 (Mohamed, via main): the card renderer, the calculator, the funds sections and
           the FX/SWIFT tables live in app-lazy.js now. They are not needed to paint the page, so the browser
           fetches them after load (requestIdleCallback, setTimeout fallback) or at once on the first
           interaction. The stubs below keep every call site in this file exactly as it was: a call made
           before the chunk lands is remembered and replayed when it does. ===== */
        let PAINT_TOKEN = 0, PAINT_IO = null;  // PAINT_IO holds the current auto-load stopper (observer or listener)
        // 22 Dec 2026 (Mohamed, via main): the cards a visitor has opened survive the repaint that follows the
        // full data file. The grid keeps as many cards as they had opened instead of dropping back to the first
        // slice; any real filter change (amount, term, bank, type, rate, currency, Islamic) resets it.
        let PAINT_SHOWN = 0;
        function resetPaintShown() { PAINT_SHOWN = 0; }
        window.resetPaintShown = resetPaintShown;
        const FXS_URL = "./data/knowledge_base.json".replace("knowledge_base", "fx_status");
        const EB_LAZY = { loading: false, mod: null, pending: new Map() };
        /* relative to the page, so the preview tree loads preview/app-lazy.js and the live tree app-lazy.js */
        function ebLazyUrl() { return "app-lazy.min.js?v=6e6b49e5"; }
        function ebLazyInject() {
            if (EB_LAZY.loading || EB_LAZY.mod) return;
            EB_LAZY.loading = true;
            const s = document.createElement("script");
            s.src = ebLazyUrl();
            s.async = true;
            s.onload = function () {
                EB_LAZY.loading = false;
                EB_LAZY.mod = window.__ebLazyMod || {};
                const pend = Array.from(EB_LAZY.pending);
                EB_LAZY.pending.clear();
                pend.forEach(function (pair) { try { ebLazy(pair[0], pair[1]); } catch (e) {} });
            };
            s.onerror = function () { EB_LAZY.loading = false; };
            (document.head || document.documentElement).appendChild(s);
        }
        let ebLazyTimer = null;
        function ebLazyLoad(now) {
            if (EB_LAZY.loading || EB_LAZY.mod) return;
            if (now) { if (ebLazyTimer && window.cancelIdleCallback) { try { cancelIdleCallback(ebLazyTimer); } catch (e) {} } ebLazyTimer = null; ebLazyInject(); return; }
            if (ebLazyTimer) return;
            const go = function () { ebLazyTimer = null; ebLazyInject(); };
            if (window.requestIdleCallback) ebLazyTimer = requestIdleCallback(go, { timeout: 3000 }); else ebLazyTimer = setTimeout(go, 1500);
        }
        function ebLazy(name, args) {
            if (EB_LAZY.mod && typeof EB_LAZY.mod[name] === "function") return EB_LAZY.mod[name].apply(null, args);
            EB_LAZY.pending.set(name, args);
            ebLazyLoad(false);
            return undefined;
        }
        /* the first tap anywhere loads the chunk at once instead of waiting for idle time */
        ["pointerdown", "keydown", "change", "input"].forEach(function (ev) {
            document.addEventListener(ev, function () { ebLazyLoad(true); }, { capture: true, passive: true, once: true });
        });
        function renderProducts() { return ebLazy("renderProducts", arguments); }
        function renderFunds() { return ebLazy("renderFunds", arguments); }
        function renderOtherFunds() { return ebLazy("renderOtherFunds", arguments); }
        function renderUnverified() { return ebLazy("renderUnverified", arguments); }
        function renderFxRates() { return ebLazy("renderFxRates", arguments); }
        function renderSwiftTable() { return ebLazy("renderSwiftTable", arguments); }
        function cbRender() { return ebLazy("cbRender", arguments); }
        function cbFillBanks() { return ebLazy("cbFillBanks", arguments); }
        function cbBank() { return ebLazy("cbBank", arguments); }
        /* inline handlers in the page name these directly, so they answer before the chunk lands too */
        window.cbAmount = function () { return ebLazy("cbAmount", arguments); };
        window.cbClearAmount = function () { return ebLazy("cbClearAmount", arguments); };
        window.cbClearTerm = function () { return ebLazy("cbClearTerm", arguments); };
        window.cbClearBank = function () { return ebLazy("cbClearBank", arguments); };
        window.cbTerm = function () { return ebLazy("cbTerm", arguments); };
        window.cbIsl = function () { return ebLazy("cbIsl", arguments); };
        window.cbReset = function () { return ebLazy("cbReset", arguments); };


        // 19 Dec 2026 (via main): the filter controls are wired before the data requests, not after them,
        // so a tap that lands while the JSON is still coming is kept instead of being dropped by a control
        // that looks ready. The same handlers, the same order; only the moment they are attached moved.
        function wireControls() {
            document.querySelectorAll(".filter-type-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    document.querySelectorAll(".filter-type-btn").forEach(b => {
                        b.classList.remove("active", "bg-bordeaux", "text-white", "border-bordeaux", "shadow-sm");
                        b.classList.add("bg-gray-50", "text-gray-700", "border-gray-200");
                    });
                    btn.classList.add("active", "bg-bordeaux", "text-white", "border-bordeaux", "shadow-sm");
                    btn.classList.remove("bg-gray-50", "text-gray-700", "border-gray-200");
                    resetPaintShown();
                    state.selectedType = btn.dataset.type;
                    renderProducts();
                });
            });

            document.querySelectorAll(".filter-rate-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    document.querySelectorAll(".filter-rate-btn").forEach(b => {
                        b.classList.remove("active", "bg-bordeaux", "text-white", "border-bordeaux", "shadow-sm");
                        b.classList.add("bg-gray-50", "text-gray-700", "border-gray-200");
                    });
                    btn.classList.add("active", "bg-bordeaux", "text-white", "border-bordeaux", "shadow-sm");
                    btn.classList.remove("bg-gray-50", "text-gray-700", "border-gray-200");
                    resetPaintShown();
                    state.selectedRate = btn.dataset.rate;
                    renderProducts();
                });
            });

            // 22 Dec 2026 (Mohamed, via main): typing a figure stuttered. Every keystroke ran the whole
            // re-render synchronously, so the browser had no chance to paint the digit that was just typed.
            // The field's own value is still written on the key (so no digit is ever lost or reordered);
            // only the heavy rebuild waits for a short pause in typing.
            document.getElementById("amount-input").addEventListener("input", (e) => {
                resetPaintShown();
                state.amount = parseAmount(e.target.value);
                e.target.value = state.amount ? fmtEgp(state.amount) : "";
                scheduleRender(150);
            });
            document.getElementById("amount-input").addEventListener("blur", () => flushRender());

            // 19 Dec 2026 (via main): the same handler as before, reachable from the inline onchange the
            // select carries, so a tap is honoured before this script has run.
            window.__bankPickApply = function (v) {
                resetPaintShown();
                state.selectedBank = v || "ALL";
                state.selectedMode = "all";
                renderProducts();
                // the funds sections draw from the same files as the cards, so they wait for them
                if (window.__kbLoaded) { renderFunds(); renderOtherFunds(); renderUnverified(); }
            };

            document.getElementById("fx-bank-select").addEventListener("change", (e) => {
                renderFxRates(e.target.value);
            });

            document.getElementById("toggle-fx-btn").addEventListener("click", () => {
                const content = document.getElementById("fx-content");
                const chevron = document.getElementById("fx-chevron");
                const extra = document.getElementById("fx-select-wrap");
                content.classList.toggle("hidden");
                if (extra) extra.classList.toggle("hidden", content.classList.contains("hidden"));
                chevron.textContent = content.classList.contains("hidden") ? "◀" : "▼";
            });

            document.getElementById("toggle-swift-btn").addEventListener("click", () => {
                const content = document.getElementById("swift-content");
                const chevron = document.getElementById("swift-chevron");
                const extra = document.getElementById("swift-search-wrap");
                content.classList.toggle("hidden");
                if (extra) extra.classList.toggle("hidden", content.classList.contains("hidden"));
                chevron.textContent = content.classList.contains("hidden") ? "◀" : "▼";
            });

            window.expandSection = function (btnId, contentId) {
                const content = document.getElementById(contentId);
                if (content && content.classList.contains("hidden")) {
                    document.getElementById(btnId).click();
                }
            };

            document.getElementById("swift-search").addEventListener("input", (e) => {
                renderSwiftTable(e.target.value);
            });
        }

        // wired at parse time, not at DOMContentLoaded: the controls sit above this script, so they answer
        // from the first moment they are on screen. This is what keeps a tap that lands at 0.9 s.
        wireControls();

        document.addEventListener("DOMContentLoaded", async () => {
            // 18 Dec 2026 (via main): the walkthrough box needs no product data, so it is built here before
            // the first request instead of after 4.4 MB of JSON. Same markup; renderProducts still owns it
            // once the data lands.
            try {
                if (typeof isEN === "function" && !isEN() && typeof pePristine === "function" && pePristine()) {
                    const pe0 = document.getElementById("products-empty");
                    if (pe0 && !pe0.getAttribute("data-built")) {
                        pe0.classList.remove("hidden"); pe0.classList.add("pe-box");
                        pe0.innerHTML = productsEmptyHtml(); pe0.setAttribute("data-built", "1");
                        if (typeof peMountVideo === "function") peMountVideo();
                    }
                }
            } catch (e) {}
            // 18 Dec 2026: the four data files start together instead of one after another; the merge order
            // below is unchanged, so the resulting product list is identical.
            const pKb = fetchJson("./data/knowledge_base.json");
            // a bank already chosen (a tap before this script ran) is answered with its own slice
            const _egpBank = egpWantedBank();
            // 19 Dec 2026 (stage B): nobody pulls the 1.16 MB file before they need it. A chosen bank gets its
            // own slice; a visitor who has not chosen yet gets nothing extra at first paint, and the full file
            // arrives on the first calculator interaction, when «جميع البنوك» is picked, when the calculator
            // nears the viewport, or when the page goes idle. Same file, same merge, same order.
            const pExtra = _egpBank ? fetchJson(egpSliceUrl(_egpBank)) : null;
            // 19 Dec 2026 (stage B): a visitor who came for one bank no longer pulls the whole 1.16 MB
            // egp_extra.json at load. The calculator ranks across every bank and the totals count every
            // product, so the file still arrives - on the first calculator interaction, when the calculator
            // comes near the viewport, or when the page goes idle. It is the same file, same merge, same
            // order, so the figures cannot differ; only the moment they become available moves.
            {
                (function () {
                    let asked = false;
                    const go = function () { if (asked || EGP_FULL_LOADED) return; asked = true; ensureEgpFull().catch(function () {}); };
                    window.__egpGo = go;
                    if (!_egpBank) { const bs = document.getElementById("cb-bank"); if (bs) { const orig = cbBank; window.cbBank = cbBank = function (v) { if (!v || v === "ALL") go(); return orig(v); }; } }
                    const cb = document.getElementById("cb-section") || document.getElementById("calculator");
                    if (cb) {
                        ["input", "change", "click", "focusin", "touchstart"].forEach(function (ev) { cb.addEventListener(ev, go, { once: true, passive: true }); });
                    }
                    // a plain delay, not requestIdleCallback: an idle callback can fire within 200ms of load,
                    // which is exactly the fetch this is meant to keep off the first paint.
                    setTimeout(go, 12000);
                })();
            }
            try {
                try { const r2 = await fetch(FXS_URL, { cache: "no-cache" }); if (r2.ok) KNOWLEDGE_BASE.fxStatus = await r2.json(); } catch (e) {}

                const response = await pKb;
                if (response) {
                    const liveData = response;
                    if (liveData && liveData.products && liveData.swiftEntities) {
                        liveData.fxStatus = KNOWLEDGE_BASE.fxStatus; KNOWLEDGE_BASE = liveData; fixPaths(liveData);
                        if (liveData.meta && liveData.meta.lastUpdated) {
                            const updatedSpan = document.querySelector("#last-updated-line span:last-child");
                            if (updatedSpan) { updatedSpan.textContent = `آخر تحديث للبيانات: ${liveData.meta.lastUpdated}`; document.getElementById("last-updated-line").style.visibility = "visible"; }
                        }
                    }
                }
            } catch (err) {
                console.error("تعذر تحميل ملف قاعدة المعرفة:", err);
            }

            // 19 Dec 2026 (stage B): with no slice asked for there is nothing to merge here; the full file
            // comes through the deferred path below, never on this first pass.
            if (pExtra) await loadEgpExtra(pExtra, _egpBank);
            window.__kbLoaded = true;
            // 18 Dec 2026: never leave a visitor on «جاري تحميل المنتجات...», but never cry wolf either.
            // Only a real failure after every retry shows this, and it gets its own element above the grid
            // so renderProducts (which owns the counter) can never overwrite it.
            if (window.__dataFailed && window.__dataFailed.length) {
                const _grid = document.getElementById("products-grid");
                const _host = _grid && _grid.parentNode;
                if (_host && !document.getElementById("data-notice")) {
                    const _box = document.createElement("div");
                    _box.id = "data-notice";
                    _box.setAttribute("role", "alert");
                    _box.style.cssText = "margin:12px 0;padding:12px 14px;border:1px solid #C0392B;border-radius:12px;background:#FFF5F5;color:#262A30;font-weight:800;display:flex;flex-wrap:wrap;align-items:center;gap:10px";
                    _box.innerHTML = '<span>مش قادر أجيب البيانات — جرّب تاني</span><button id="data-retry-2" type="button" style="background:#262A30;color:#fff;border:0;border-radius:8px;padding:8px 14px;font-weight:800;cursor:pointer">إعادة المحاولة</button>';
                    _host.insertBefore(_box, _grid);
                    const _rb = document.getElementById("data-retry-2");
                    if (_rb) _rb.onclick = function(){ location.reload(); };
                }
            }
            KB_EGP = KNOWLEDGE_BASE;
            // 18 Dec 2026: a link that names a currency (?cur=usd), or a visitor who left the site on one, still
            // gets that currency before the first paint; everyone else gets the files once the page is idle.
            const _wantCur = (function () { try { return new URLSearchParams(location.search).get("cur") || sessionStorage.getItem("eb_cur"); } catch (e) { return null; } })();
            if (_wantCur && _wantCur !== "egp" && CURRENCIES[_wantCur]) { try { await ensureCurrencyData(); } catch (e) {} }
            initCurrency();
            syncCbeBox();
            // 19 Dec 2026 (via main): a bank chosen before the files landed is drawn now, not lost.
            if (window.__pendingBank && (!state.selectedBank || state.selectedBank === "ALL")) {
                state.selectedBank = window.__pendingBank; state.selectedMode = "all";
            }
            // 19 Dec 2026 (via main): initCurrency() rebuilds the option list and resets the picker to its
            // title, so a bank picked before this script ran was honoured by the cards but the picker still
            // read «اختر البنك من هنا». The picker now shows the bank the cards are already showing.
            if (state.selectedBank && state.selectedBank !== "ALL") {
                const _pbSel = document.getElementById("bank-select");
                if (_pbSel) _pbSel.value = state.selectedBank;
            }
            renderProducts();
            await initLang();
            document.documentElement.classList.remove('eb-wait');
            renderFunds();
            renderOtherFunds();
            renderUnverified();
            renderFxRates("BM");
            renderSwiftTable();
            // 18 Dec 2026: the other currencies load after the page has painted, so they never take bandwidth
            // or main-thread time from the first cards.
            (function () {
                const go = function () { ensureCurrencyData().catch(function () {}); };
                if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 3000 }); else setTimeout(go, 1500);
            })();

        });
    