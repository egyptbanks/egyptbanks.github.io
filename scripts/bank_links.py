# builds the "browse by bank" section (links to /banks/<code>/ pages); imported by build_preview.py
import importlib.util, sys, html, collections
def build():
    sys.argv = ['x']
    spec = importlib.util.spec_from_file_location('mp', 'scripts/mk_pages.py'); mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
    cnt = collections.Counter(p['bankId'] for p in mp.products)
    order = sorted(cnt, key=lambda b: (-cnt[b], b))
    items = []
    for b in order:
        ar, en = html.escape(mp.banks[b]['nameAr']), html.escape(mp.banks[b]['nameEn'])
        items.append(f'<a class="bk-link block bg-white border border-gray-200 hover:border-bordeaux rounded-xl p-3 text-center font-bold text-xs text-gray-900" data-code="{b.lower()}" href="banks/{b.lower()}/"><span class="bk-ar">{ar}</span><span class="bk-en" style="display:none">{en}</span><span class="block text-[11px] text-gray-500 font-normal mt-0.5"><span class="bk-n">{cnt[b]}</span> <span class="bk-ar">منتج</span><span class="bk-en" style="display:none">products</span></span></a>')
    return ('<section id="browse-banks" class="bg-white rounded-2xl border border-gray-200 p-4 sm:p-6"><h2 class="text-base font-extrabold text-gray-900 mb-1"><span class="bk-ar">تصفح حسب البنك</span><span class="bk-en" style="display:none">Browse by bank</span></h2>'
      '<p class="text-xs text-gray-500 mb-3"><span class="bk-ar">صفحة مستقلة لكل بنك بكل منتجاته: شهادات وودائع وحسابات ادخار.</span><span class="bk-en" style="display:none">A dedicated page for each bank with all its certificates, deposits and savings accounts.</span></p>'
      '<div class="grid grid-cols-2 sm:grid-cols-4 gap-2">' + ''.join(items) + '</div></section>'
      '<script>(function(){function en(){return document.documentElement.classList.contains("lang-en")}function ap(e){var s=document.getElementById("browse-banks");if(!s)return;s.querySelectorAll(".bk-ar").forEach(function(x){x.style.display=e?"none":""});s.querySelectorAll(".bk-en").forEach(function(x){x.style.display=e?"":"none"});s.querySelectorAll("a.bk-link").forEach(function(a){a.setAttribute("href",(e?"en/":"")+"banks/"+a.dataset.code+"/")});s.dir=e?"ltr":"rtl"}'
      'document.addEventListener("click",function(ev){if(ev.target.closest&&ev.target.closest(".lang-btn"))setTimeout(function(){ap(en())},150)});setTimeout(function(){ap(en())},600)})();</script>')
