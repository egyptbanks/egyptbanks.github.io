        /* ===== Currency layer (staged preview). Strings live in one table so more currencies and languages can be added. ===== */
        const CURRENCIES = {
            egp: { code: "egp", label: "جنيه مصري", flag: "https://flagcdn.com/w40/eg.png", unit: "جم", unitTag: "ج.م", placeholder: "مثال: 250,000",
                   amountHint: "اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.",
                   note: "الأرقام بالجنيه المصري كما تنشرها البنوك." },
            usd: { code: "usd", label: "دولار أمريكي", flag: "https://flagcdn.com/w40/us.png", unit: "دولار", unitTag: "$", placeholder: "مثال: 10,000",
                   amountHint: "اكتب المبلغ بالدولار الأمريكي، ويظهر العائد المتوقع بالدولار على كل بطاقة.",
                   note: "الأرقام بالدولار الأمريكي كما تنشرها البنوك، دون أي تحويل أو مقابل بالجنيه." }
        };
        const CUR_TEXT = { title: "1. اختر العملة", hint: "يعرض الموقع أوعية العملة المختارة فقط." };
        let KB_EGP = null, USD_DATA = null, EGP_BANK_OPTIONS = null;
        var state_currency = "egp";
        function S(key) { return (CURRENCIES[state_currency] || CURRENCIES.egp)[key]; }

        function fixPaths(kb) {
            const fix = (u) => (u && !/^(https?:)?\/\//.test(u) && !u.startsWith("../") ? "../" + u : u);
            Object.values(kb.banks || {}).forEach(b => { if (b.logoUrl) b.logoUrl = fix(b.logoUrl); });
            (kb.swiftEntities || []).forEach(e => { if (e.logo) e.logo = fix(e.logo); });
        }
        async function loadUsd() {
            try {
                const r = await fetch("./usd.json", { cache: "no-cache" });
                if (r.ok) USD_DATA = await r.json();
            } catch (e) { console.error("USD data", e); }
            try {
                const r2 = await fetch("./egp_extra.json", { cache: "no-cache" });
                if (r2.ok) { const x = await r2.json(); if (x.products && x.products.length) KNOWLEDGE_BASE.products = KNOWLEDGE_BASE.products.concat(x.products); if (x.funds && x.funds.length) KNOWLEDGE_BASE.funds = KNOWLEDGE_BASE.funds.concat(x.funds); if (x.banks) Object.keys(x.banks).forEach(b => { if (KNOWLEDGE_BASE.banks[b]) Object.assign(KNOWLEDGE_BASE.banks[b], x.banks[b]); else KNOWLEDGE_BASE.banks[b] = x.banks[b]; }); if (x.swiftOverrides) (KNOWLEDGE_BASE.swiftEntities||[]).forEach(e => { if (x.swiftOverrides[e.abbr]) Object.assign(e, x.swiftOverrides[e.abbr]); }); if (x.swiftExtra) { const have = new Set((KNOWLEDGE_BASE.swiftEntities||[]).map(e => e.abbr)); x.swiftExtra.forEach(e => { if (!have.has(e.abbr)) KNOWLEDGE_BASE.swiftEntities.push(e); }); } if (x.overrides) KNOWLEDGE_BASE.products.forEach(p => { if (x.overrides[p.id]) Object.assign(p, x.overrides[p.id]); }); }
            } catch (e) { console.error("EGP extra", e); }
        }
        function initCurrency() {
            const sel = document.getElementById("bank-select");
            EGP_BANK_OPTIONS = [...sel.options].map(o => ({ value: o.value, text: o.textContent }));
            document.getElementById("cur-title").textContent = CUR_TEXT.title;
            const box = document.getElementById("cur-buttons");
            box.innerHTML = Object.values(CURRENCIES).map(c => `
                <button type="button" role="tab" data-cur="${c.code}" class="cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition">
                    <img src="${flagSrc(c.flag)}" alt="" loading="lazy" class="w-6 h-4 object-cover rounded-sm border border-gray-200"><span>${c.label}</span>
                </button>`).join("");
            box.querySelectorAll(".cur-btn").forEach(b => b.addEventListener("click", () => applyCurrency(b.dataset.cur)));
            let q = new URLSearchParams(location.search).get("cur");
            if (!q) { try { q = sessionStorage.getItem("eb_cur"); } catch (e) {} }
            applyCurrency(q && CURRENCIES[q] && USD_DATA ? q : "egp", true);
            const amt = Number(new URLSearchParams(location.search).get("amt"));
            if (amt > 0) { state.amount = amt; document.getElementById("amount-input").value = fmtEgp(amt); }
            const bk = new URLSearchParams(location.search).get("bank");
            if (bk) { state.selectedBank = bk; document.getElementById("bank-select").value = bk; }
        }
        function applyCurrency(code, initial) {
            if (code === "usd" && !USD_DATA) return;
            state_currency = code;
            try { sessionStorage.setItem("eb_cur", code); } catch (e) {}
            KNOWLEDGE_BASE = code === "usd"
                ? Object.assign({}, KB_EGP, { products: USD_DATA.products, funds: USD_DATA.funds, unverifiedProducts: [], otherFunds: null })
                : KB_EGP;
            document.querySelectorAll(".cur-btn").forEach(b => {
                const on = b.dataset.cur === code;
                b.setAttribute("aria-selected", on);
                b.className = "cur-btn flex items-center justify-center gap-2 font-bold text-sm py-2.5 px-3 rounded-xl border transition " +
                    (on ? "bg-bordeaux text-white border-bordeaux shadow-sm" : "bg-gray-50 text-gray-700 hover:bg-gray-100 border-gray-200");
            });
            document.getElementById("cur-hint").textContent = S("note");
            document.getElementById("amount-hint").textContent = S("amountHint");
            document.getElementById("amount-unit").textContent = S("unitTag");
            const inp = document.getElementById("amount-input");
            inp.placeholder = S("placeholder"); inp.value = ""; state.amount = 0;
            document.getElementById("unverified-section").classList.toggle("hidden", code === "usd");
            // bank list: only banks that have products in this currency
            const sel = document.getElementById("bank-select");
            let opts = EGP_BANK_OPTIONS;
            if (code === "usd") {
                const ids = new Set(KNOWLEDGE_BASE.products.map(p => p.bankId).concat(KNOWLEDGE_BASE.funds.map(f => f.bankId)));
                opts = EGP_BANK_OPTIONS.filter(o => o.value === "ALL" || ids.has(o.value));
            }
            sel.innerHTML = opts.map(o => `<option value="${o.value}">${o.text}</option>`).join("");
            state.selectedBank = opts.some(o => o.value === "BM") ? "BM" : "ALL"; state.selectedMode = "all";
            sel.value = state.selectedBank;
            // filter buttons: show only choices that exist in this currency
            const cnt = { certificates: 0, accounts: 0, deposits: 0, funds: KNOWLEDGE_BASE.funds.length, fixed: 0, variable: 0 };
            KNOWLEDGE_BASE.products.forEach(p => { cnt[p.category]++; cnt[p.rateType]++; });
            document.querySelectorAll(".filter-type-btn").forEach(b => { b.classList.toggle("hidden", b.dataset.type !== "all" && !cnt[b.dataset.type]); });
            document.querySelectorAll(".filter-rate-btn").forEach(b => { b.classList.toggle("hidden", b.dataset.rate !== "all" && !cnt[b.dataset.rate]); });
            state.selectedType = "all"; state.selectedRate = "all";
            document.querySelectorAll(".filter-type-btn[data-type=all],.filter-rate-btn[data-rate=all]").forEach(b => { if (b.click) { /* reset look */ } });
            document.querySelectorAll(".filter-type-btn,.filter-rate-btn").forEach(b => {
                const on = b.dataset.type === "all" || b.dataset.rate === "all";
                b.classList.toggle("active", on); b.classList.toggle("bg-bordeaux", on); b.classList.toggle("text-white", on);
                b.classList.toggle("border-bordeaux", on); b.classList.toggle("shadow-sm", on);
                b.classList.toggle("bg-gray-50", !on); b.classList.toggle("text-gray-700", !on); b.classList.toggle("border-gray-200", !on);
            });
            if (!initial) { renderProducts(); renderFunds(); renderOtherFunds(); renderUnverified(); }
        }
