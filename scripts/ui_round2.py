# UI round 2 (30 Nov): toolbar (sort, clear, summary, top 3), short basis note with (i), funds as cards.
import re
def apply(out):
    o = [out]
    def rep(a, b):
        assert o[0].count(a) >= 1, "missing: " + a[:60]
        o[0] = o[0].replace(a, b, 1)
    # state
    # card ids
    rep('<article class="bg-white rounded-2xl border ${isTop', '<article id="card-${item.id}" class="bg-white rounded-2xl border ${isTop')
    js = '''
        function toggleNote(b) { const n = b.parentElement.nextElementSibling; if (n) n.classList.toggle("hidden"); }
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
