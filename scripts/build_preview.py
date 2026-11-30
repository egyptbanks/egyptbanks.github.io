"""Builds preview/index.html from the live index.html (staged USD switcher). Live files are never modified."""
import re
src = open("index.html", encoding="utf-8").read()
out = src

def rep(old, new, count=1):
    global out
    assert out.count(old) >= 1, "missing: " + old[:60]
    out = out.replace(old, new) if count == 0 else out.replace(old, new, count)

# paths: preview lives one level down
out = out.replace('href="manifest.webmanifest"', 'href="../manifest.webmanifest"')
out = out.replace('href="assets/', 'href="../assets/')
out = out.replace('./data/knowledge_base.json', '../data/knowledge_base.json').replace('./data/news.json', '../data/news.json')
out = re.sub(r"<script>if\('serviceWorker'.*?</script>", "", out, count=1, flags=re.S)
rep('<head>', '<head>\n<meta name="robots" content="noindex,nofollow">', 1)

# staging banner
rep('<main class="max-w-6xl', '''<div style="background:#fff3cd;border-bottom:1px solid #e0b84c;color:#6b4e00;text-align:center;font-weight:800;font-size:12px;padding:6px 10px">معاينة غير منشورة: قسم الدولار قيد المراجعة ولم يُضف إلى الموقع الرئيسي بعد</div>
    <main class="max-w-6xl''', 1)

# switcher right before the plan section
switcher = '''
        <section id="currency-switch" aria-label="العملة" class="bg-white rounded-2xl border border-gray-200 shadow-sm p-4 sm:p-5">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                    <h2 class="text-sm sm:text-base font-extrabold text-gray-900" id="cur-title"></h2>
                    <p class="text-xs text-gray-500 mt-0.5" id="cur-hint"></p>
                </div>
                <div class="grid grid-cols-2 gap-2 sm:w-96" id="cur-buttons" role="tablist"></div>
            </div>
        </section>

'''
rep('<section aria-label="خطتك لمبلغك"', switcher + '        <section aria-label="خطتك لمبلغك"', 1)

# ids for elements we toggle / retext
rep('<p class="text-xs text-gray-500">اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.</p>', '<p class="text-xs text-gray-500" id="amount-hint">اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.</p>')
rep('pointer-events-none">ج.م</span>', 'pointer-events-none" id="amount-unit">ج.م</span>')
rep('<section aria-label="ملاحظة وقرارات البنك المركزي"', '<section id="cbe-section" aria-label="ملاحظة وقرارات البنك المركزي"')
rep('<section id="unverified-section"', '<section id="unverified-section"')

# unit strings in expected-return cards
rep('الحد الأدنى لهذا المنتج ${fmtEgp(est.min)} جم</span>', 'الحد الأدنى لهذا المنتج ${fmtEgp(est.min)} ${S("unit")}</span>')
rep('${fmtEgp(est.annual)} جم سنويًا', '${fmtEgp(est.annual)} ${S("unit")} سنويًا')
rep('≈ ${fmtEgp(est.monthly)} جم شهريًا', '≈ ${fmtEgp(est.monthly)} ${S("unit")} شهريًا')
rep('maximumFractionDigits: 2})} جم يوميًا', 'maximumFractionDigits: 2})} ${S("unit")} يوميًا')
rep('if (est.state === "na") return', 'if (est.state === "tier") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">يختلف العائد حسب الشريحة أو المدة، راجع التفاصيل أدناه</span>`;\n                                    if (est.state === "na") return')
rep('            if (min && amount < min) return { state: "below", min: min };', '            if (min && amount < min) return { state: "below", min: min };\n            if (item.returnBy === "tier") return { state: "tier" };')
rep('const isTop = rankRate(item) === maxRate;', 'const isTop = maxRate > 0 && rankRate(item) === maxRate;')

# data load: keep EGP copy, fix relative logo paths, then apply currency
rep('KNOWLEDGE_BASE = liveData;', 'KNOWLEDGE_BASE = liveData; fixPaths(liveData);')
rep('            syncCbeBox();\n            renderProducts();', '            await loadUsd();\n            KB_EGP = KNOWLEDGE_BASE;\n            initCurrency();\n            syncCbeBox();\n            renderProducts();')

js = open("scripts/preview_currency.js", encoding="utf-8").read()
rep('        const state = {', js + '\n        const state = {')
# call applyCurrency on first render handled by initCurrency
open("preview/index.html", "w", encoding="utf-8").write(out)
print("ok", len(out))
