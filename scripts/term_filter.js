        // ---- 3 Dec: expected investment term filter (certificates and deposits; open-ended accounts fit any term)
        let TERM_M = 0; const TERM_STAT = { unk: 0 };
        const TERM_CHIPS = [[3, "3 شهور"], [6, "6 شهور"], [12, "سنة"], [24, "سنتان"], [36, "3 سنوات"], [60, "5 سنوات"], [84, "7 سنوات فأكثر"]];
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
        function termSet(m) {
            TERM_M = m;
            document.querySelectorAll(".term-btn").forEach(b => b.classList.toggle("active", parseInt(b.dataset.m, 10) === m));
            renderProducts();
        }
        window.termSet = termSet;
        function termNote(filtered) {
            const el = document.getElementById("term-note"); if (!el) return;
            if (!TERM_M) { el.classList.add("hidden"); el.innerHTML = ""; return; }
            el.classList.remove("hidden");
            el.innerHTML = `<span class="block">يظهر الشهادات والودائع التي تناسب هذه المدة، والحسابات المفتوحة تناسب أي مدة.</span>` + (TERM_STAT.unk ? `<span class="block">لم نعرض ${TERM_STAT.unk} من الأوعية لأن مصدرها الرسمي لا يحدد مدة واضحة (غير متاح).</span>` : "");
        }

