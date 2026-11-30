# UI round 2 (30 Nov): toolbar (sort, clear, summary, top 3), short basis note with (i), funds as cards.
import re
def apply(out):
    o = [out]
    def rep(a, b):
        assert o[0].count(a) >= 1, "missing: " + a[:60]
        o[0] = o[0].replace(a, b, 1)
    # state
    rep('            selectedMode: "all",\n            amount: 0', '            selectedMode: "all",\n            sort: "rate",\n            amount: 0')
    # toolbar markup before the grid
    tb = '''<div id="results-toolbar" class="bg-white rounded-2xl border border-gray-200 p-3 space-y-2.5">
                <div id="sel-summary" class="flex flex-wrap items-center gap-1.5 text-[11px] font-extrabold text-bordeaux"></div>
                <div class="flex flex-wrap items-center gap-1.5">
                    <span class="text-[11px] font-bold text-gray-500">ترتيب سريع</span>
                    <button type="button" data-sort="rate" onclick="setSort('rate')" class="sort-btn text-[11px] font-extrabold px-2.5 py-1.5 rounded-lg border cursor-pointer">الأعلى عائداً</button>
                    <button type="button" data-sort="min" onclick="setSort('min')" class="sort-btn text-[11px] font-extrabold px-2.5 py-1.5 rounded-lg border cursor-pointer">الأقل حداً أدنى</button>
                    <button type="button" data-sort="type" onclick="setSort('type')" class="sort-btn text-[11px] font-extrabold px-2.5 py-1.5 rounded-lg border cursor-pointer">النوع</button>
                    <button type="button" id="clear-filters" onclick="clearFilters()" class="text-[11px] font-extrabold px-2.5 py-1.5 rounded-lg border border-bordeaux text-bordeaux bg-white hover:bg-bordeaux-soft cursor-pointer ms-auto">مسح الفلاتر</button>
                </div>
                <div id="top3" class="hidden"></div>
            </div>

            <div id="products-grid"'''
    rep('<div id="products-grid"', tb)
    # card ids
    rep('<article class="bg-white rounded-2xl border ${isTop', '<article id="card-${item.id}" class="bg-white rounded-2xl border ${isTop')
    # sort + toolbar update
    rep('            filtered.sort((a, b) => rankRate(b) - rankRate(a));\n',
        '''            filtered.sort((a, b) => rankRate(b) - rankRate(a));
            if (state.sort === "min") {
                filtered.sort((a, b) => { const x = productMinimum(a), y = productMinimum(b); const hx = x !== null && x !== undefined, hy = y !== null && y !== undefined; if (hx !== hy) return hx ? -1 : 1; if (hx && x !== y) return x - y; return rankRate(b) - rankRate(a); });
            } else if (state.sort === "type") {
                const ord = { certificates: 0, deposits: 1, accounts: 2 };
                filtered.sort((a, b) => ((ord[a.category] === undefined ? 3 : ord[a.category]) - (ord[b.category] === undefined ? 3 : ord[b.category])) || (rankRate(b) - rankRate(a)));
            }
''')
    rep('            counterEl.textContent = `تم العثور على ${filtered.length} وعاء موثق مطابق لاختياراتك`;',
        '            counterEl.textContent = `تم العثور على ${filtered.length} وعاء موثق مطابق لاختياراتك`;\n            try { updateToolbar(filtered); } catch (e) {}')
    js = '''
        function setSort(s) { state.sort = s; renderProducts(); }
        function clearFilters() {
            const t = document.querySelector('.filter-type-btn[data-type="all"]'); if (t) t.click();
            const r = document.querySelector('.filter-rate-btn[data-rate="all"]'); if (r) r.click();
            const bs = document.getElementById("bank-select"); bs.value = "ALL"; bs.dispatchEvent(new Event("change"));
            state.sort = "rate"; state.selectedMode = "all"; renderProducts();
        }
        function toggleNote(b) { const n = b.parentElement.nextElementSibling; if (n) n.classList.toggle("hidden"); }
        function goCard(id) { const e = document.getElementById("card-" + id); if (!e) return; e.scrollIntoView({ behavior: "smooth", block: "center" }); e.classList.add("ring-4", "ring-amber-300"); setTimeout(() => e.classList.remove("ring-4", "ring-amber-300"), 1800); }
        function updateToolbar(filtered) {
            document.querySelectorAll(".sort-btn").forEach(b => {
                const on = b.dataset.sort === state.sort;
                b.classList.toggle("bg-bordeaux", on); b.classList.toggle("text-white", on); b.classList.toggle("border-bordeaux", on);
                b.classList.toggle("bg-gray-50", !on); b.classList.toggle("text-gray-700", !on); b.classList.toggle("border-gray-200", !on);
            });
            const chips = [];
            if (state.amount) chips.push(`${fmtEgp(state.amount)} ${S("unit")}`);
            if (state.selectedBank !== "ALL") { const bk = KNOWLEDGE_BASE.banks[state.selectedBank]; if (bk) chips.push(bk.nameAr); }
            const at = document.querySelector('.filter-type-btn.active'); if (at && at.dataset.type !== "all") chips.push(at.textContent.trim());
            const ar = document.querySelector('.filter-rate-btn.active'); if (ar && ar.dataset.rate !== "all") chips.push(ar.textContent.trim());
            if (state.selectedMode !== "all") { const am = document.querySelector('#mode-buttons button[aria-pressed="true"] span'); if (am) chips.push(am.textContent.trim()); }
            document.getElementById("sel-summary").innerHTML = chips.map(c => `<span class="px-2 py-1 rounded-lg bg-bordeaux-soft border border-bordeaux/20">${c}</span>`).join("");
            const t3 = document.getElementById("top3");
            const ranked = filtered.filter(i => rankRate(i) > 0).sort((a, b) => rankRate(b) - rankRate(a)).slice(0, 3);
            if (state.selectedBank !== "ALL" && filtered.length > 3 && ranked.length) {
                t3.classList.remove("hidden");
                t3.innerHTML = `<span class="text-[11px] font-bold text-gray-500 block mb-1">أفضل 3 منتجات في هذا البنك</span><div class="grid grid-cols-1 sm:grid-cols-3 gap-1.5">` + ranked.map((i, k) => `<button type="button" onclick="goCard('${i.id}')" class="text-start rounded-xl border border-gold-dark/40 bg-gold-soft/40 hover:bg-gold-soft px-2.5 py-1.5 cursor-pointer"><span class="text-[11px] font-extrabold text-gray-900 block leading-snug">${i.name}</span><span class="text-[11px] font-bold text-bordeaux block">${i.rateDisplay}</span></button>`).join("") + `</div>`;
            } else { t3.classList.add("hidden"); t3.innerHTML = ""; }
        }
'''
    rep('        function renderProducts() {', js + '\n        function renderProducts() {')
    # short basis note
    full = 'أساس الاحتساب: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله (حسب فهم صاحب الموقع لنظام الشرائح، وليس نصًا رسميًا من البنك)</span>'
    rep(full, 'الحساب تقريبي، تأكد من البنك <button type="button" onclick="toggleNote(this)" aria-label="تفاصيل" class="inline-flex items-center justify-center w-4 h-4 rounded-full border border-bordeaux text-bordeaux text-[10px] leading-none cursor-pointer align-middle">i</button></span><span class="note-more hidden text-[10px] font-bold text-gray-600 block mt-0.5">أساس الاحتساب: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله (حسب فهم صاحب الموقع لنظام الشرائح، وليس نصًا رسميًا من البنك)</span>')
    # same note in the cumulative-total template
    FULL = 'أساس الاحتساب: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله (حسب فهم صاحب الموقع لنظام الشرائح، وليس نصًا رسميًا من البنك)'
    BTN = '<button type="button" onclick="toggleNote(this)" aria-label="تفاصيل" class="inline-flex items-center justify-center w-4 h-4 rounded-full border border-bordeaux text-bordeaux text-[10px] leading-none cursor-pointer align-middle">i</button>'
    rep('block mt-1">' + FULL + '</span>', 'block mt-1">الحساب تقريبي، تأكد من البنك ' + BTN + '</span><span class="note-more hidden text-[10px] font-bold text-gray-600 block mt-0.5">' + FULL + '</span>')
    # funds as cards
    out = o[0]
    i = out.index('<div class="overflow-x-auto">\n                        <table class="w-full text-right border-collapse text-xs sm:text-sm">')
    j = out.index('</table>\n                    </div>', i) + len('</table>\n                    </div>')
    out = out[:i] + '<div id="other-funds-cards" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3"></div>' + out[j:]
    a = out.index('document.getElementById("other-funds-body").innerHTML = rows.map(r => {')
    b = out.index('}).join("");', a) + len('}).join("");')
    card = '''document.getElementById("other-funds-cards").innerHTML = rows.map(r => {
                const b = KNOWLEDGE_BASE.banks[r.bankId] || {};
                return `<div class="rounded-xl border border-gray-200 bg-gray-50 p-3"><div class="flex items-center justify-between gap-2"><span class="text-[11px] font-extrabold text-gray-600">${b.nameAr || r.bankId}</span><span class="text-[10px] font-bold px-2 py-0.5 rounded-md bg-white border border-gray-200">${r.type}</span></div><div class="font-extrabold text-gray-900 text-sm mt-1" dir="ltr" style="text-align:start">${r.name}</div><div class="text-xs mt-1 flex items-center gap-1.5"><span class="text-gray-500">سعر الوثيقة</span><b>${r.nav}</b></div><div class="grid grid-cols-4 gap-1 mt-2 text-center">${[["4 أسابيع", r.w4], ["منذ بداية العام", r.ytd], ["سنة", r.y1], ["3 سنوات", r.y3]].map(x => `<div class="bg-white rounded-lg border border-gray-100 p-1"><div class="text-[9px] text-gray-500 leading-tight">${x[0]}</div><div class="text-[11px] font-extrabold" dir="ltr">${x[1]}</div></div>`).join("")}</div></div>`;
            }).join("");'''
    return out[:a] + card + out[b:]
