        /* ===== English layer (staged preview): translates rendered text; Arabic stays the source ===== */
        let EN_MAP = null, LANG = "ar", EN_OBS = null, EN_BUSY = false, EN_AGAIN = false;
        const AR_RE = /[\u0600-\u06FF]/;
        const NUM_RE = /\d[\d,\.]*/g;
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
            // label prefixes: "المصدر: ... ↗", "مراجعة: ..."
            const pm = core.match(/^([^:]{2,40}):\s*(.*?)(\s*↗)?$/);
            if (pm && EN_MAP.__prefix && EN_MAP.__prefix[pm[1]] !== undefined && pm[2]) return lead + EN_MAP.__prefix[pm[1]] + ": " + trEn(pm[2]) + (pm[3] ? " ↗" : "") + trail;
            const lm = core.match(/^(شعار|علم)\s+(.+)$/);
            if (lm) return lead + trEn(lm[2]) + (lm[1] === "شعار" ? " logo" : " flag") + trail;
            // generic: split on separators and translate pieces
            const parts = core.split(/(\s[—•|]\s|\s\/\s|،\s?)/);
            if (parts.length > 1) {
                const out = parts.map(p => (/^(\s[—•|]\s|\s\/\s|،\s?)$/.test(p) ? (p.trim() === "،" ? ", " : p) : trEn(p)));
                return lead + out.join("") + trail;
            }
            // dates like "29 نوفمبر 2026" and weekday dates
            let t = core;
            for (const k in DAYS) t = t.replace(new RegExp(k, "g"), DAYS[k]);
            for (const k in MONTHS) t = t.replace(new RegExp(k, "g"), MONTHS[k]);
            const g = enGlossary(t);
            return lead + g + trail;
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
                document.querySelectorAll("#lang-toggle").forEach(b => { b.dataset.lang = LANG === "en" ? "ar" : "en"; b.textContent = LANG === "en" ? "\u0639" : "EN"; b.setAttribute("lang", LANG === "en" ? "ar" : "en"); });
            } finally { EN_BUSY = false; if (EN_AGAIN) { EN_AGAIN = false; requestAnimationFrame(enApply); } }
        }
        async function initLang() {
            try { const r = await fetch("./en.json", { cache: "no-cache" }); if (r.ok) EN_MAP = await r.json(); } catch (e) { console.error("EN map", e); }
            if (!EN_MAP) EN_MAP = {};
            Object.keys(EN_MAP).forEach(k => { if (k.indexOf("\u060c") >= 0) { const k2 = k.split("\u060c").join(","); if (EN_MAP[k2] === undefined) EN_MAP[k2] = EN_MAP[k]; } else if (k.indexOf(",") >= 0 && !/\d,\d/.test(k)) { const k2 = k.split(",").join("\u060c"); if (EN_MAP[k2] === undefined) EN_MAP[k2] = EN_MAP[k]; } });
            try { const r2 = await fetch("./news_en.json", { cache: "no-cache" }); if (r2.ok) { const nj = await r2.json(); Object.assign(EN_MAP, nj.items || {}); } } catch (e) {}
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
        }
        function setLang(l) {
            LANG = l === "en" ? "en" : "ar";
            try { localStorage.setItem("eb_lang", LANG); } catch (e) {}
            const u = new URL(location.href); u.searchParams.set("lang", LANG); history.replaceState(null, "", u);
            enApply();
        }
