        // ---- 3 Dec: expected investment term filter (certificates and deposits; open-ended accounts fit any term)
        let TERM_M = 0; const TERM_STAT = { unk: 0 };
        const TERM_MAIN = [3, 6, 12, 36, 60];
        const TERM_CHIPS = [[3, "3 شهور"], [6, "6 شهور"], [9, "9 شهور"], [12, "سنة"], [24, "سنتان"], [36, "3 سنوات"], [60, "5 سنوات"], [84, "7 سنوات فأكثر"]];
        function termQty(n, u) {
            if (/سنتين|سنتان/.test(u)) return 24;
            if (/شهرين/.test(u)) return 2;
            if (/سنوات|سنة|عام/.test(u)) return n * 12;
            if (/شهر|شهور|أشهر/.test(u)) return n;
            if (/أسبوع|أسابيع/.test(u)) return n * 7 / 30;
            if (/يوم|أيام/.test(u)) return n / 30;
            return null;
        }
        function termParse(s) {
            s = String(s || "").replace(/[\u064B-\u065F]/g, "");
            const re = /(\d+(?:\.\d+)?)|(سنوات|سنتين|سنتان|سنة|عام|أشهر|شهور|شهرين|شهرا|شهر|أسابيع|أسبوع|أيام|يوما|يوم)/g; let m, pend = [], vals = [];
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
            const sp = termParse(item.duration);
            if (sp) return termSpecHit(sp, M);
            const ts = termTierSpecs(item);
            return ts.length ? ts.some(x => termSpecHit(x.sp, M)) : null;
        }
        function termOk(item) {
            if (!TERM_M || item.category === "accounts") return true;
            const r = termMatch(item, TERM_M);
            if (r === null) { TERM_STAT.unk++; return false; }
            return r;
        }
        function termLine(item) {
            if (!TERM_M || item.category === "accounts") return "";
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
        function termHitRate(item) {
            const h = termHit(item); if (!h) return null;
            const m = String(h.t.rate || "").match(/\d+(?:\.\d+)?/); return m ? parseFloat(m[0]) : null;
        }
        function termHeadline(item) {
            const h = termHit(item); if (!h) return item.rateDisplay;
            const r = String(h.t.rate || ""); return /سنو/.test(r) ? r : r + " سنويًا";
        }
        function termAutoSel() {
            KNOWLEDGE_BASE.products.forEach(p => {
                if (!p.tiers || p.tiers.length < 2) return;
                const h = termHit(p), i = h ? p.tiers.indexOf(h.t) : -1;
                if (i >= 0) { TIER_SEL[p.id] = i; TERM_AUTO[p.id] = 1; }
                else if (TERM_AUTO[p.id]) { delete TIER_SEL[p.id]; delete TERM_AUTO[p.id]; }
            });
        }
        function termUI() {
            document.querySelectorAll(".term-btn[data-m]").forEach(b => { const on = parseInt(b.dataset.m, 10) === TERM_M; b.classList.toggle("active", on); b.setAttribute("aria-pressed", on ? "true" : "false"); });
            if (!window.__tc) { const y = document.getElementById("term-y"), mo = document.getElementById("term-mo"); if (y) y.value = ""; if (mo) mo.value = ""; }
        }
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
            const yv = document.getElementById("term-y").value, mv = document.getElementById("term-mo").value;
            let M = Math.min(360, Math.max(0, (parseInt(yv, 10) || 0) * 12 + (parseInt(mv, 10) || 0)));
            window.__tc = 1; try { termSet(M); } finally { window.__tc = 0; }
        }
        window.termCustom = termCustom;
        function termOther(v) { const m = parseInt(v, 10); if (m) termSet(m); else termSet(0); }
        window.termOther = termOther;
        function termPick(id, i) {
            const was = TIER_SEL[id];
            TIER_SEL[id] = was === i ? undefined : i; delete TERM_AUTO[id];
            if (TIER_SEL[id] !== undefined && TERM_M) {
                const it = KNOWLEDGE_BASE.products.find(p => p.id === id), t = it && it.tiers[TIER_SEL[id]];
                const sp = t && tierKind(t) === "tenor" ? termParse(t.label) : null;
                if (sp && sp.set && sp.set.length === 1 && !termSpecHit(sp, TERM_M)) {
                    TERM_M = Math.round(sp.set[0]); TERM_CHG = true; termAutoSel(); TIER_SEL[id] = i; termUI();
                }
            } else if (TIER_SEL[id] === undefined && TERM_M) termAutoSel();
            renderProducts();
        }
        window.termPick = termPick;
        window.termSet = termSet;
        function termNote(filtered) {
            termInitOther(); const el = document.getElementById("term-note"); if (!el) return;
            if (!TERM_M) { el.classList.add("hidden"); el.innerHTML = ""; return; }
            el.classList.remove("hidden");
            el.innerHTML = `<span class="block">يظهر الشهادات والودائع التي تناسب هذه المدة، والحسابات المفتوحة تناسب أي مدة.</span>` + (TERM_CHG ? `<span class="block">غيّرنا مدة الاستثمار لتوافق الشريحة التي اخترتها.</span>` : "") + (TERM_STAT.unk ? `<span class="block">لم نعرض ${TERM_STAT.unk} من الأوعية لأن مصدرها الرسمي لا يحدد مدة واضحة (غير متاح).</span>` : "");
        }

