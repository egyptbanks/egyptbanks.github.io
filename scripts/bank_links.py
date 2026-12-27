# bank-entry variants for the preview homepage (?nav=a drawer, ?nav=b panel). Links go to /banks/<code>/ pages.
import importlib.util, sys, html, collections, json, re
def build():
    sys.argv = ['x']
    spec = importlib.util.spec_from_file_location('mp', 'scripts/mk_pages.py'); mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
    cnt = collections.Counter(p['bankId'] for p in mp.products)
    order = sorted(cnt, key=lambda b: (-cnt[b], b))
    data = [[b.lower(), mp.banks[b]['nameAr'], mp.banks[b]['nameEn'], cnt[b]] for b in order]
    js = r'''(function(){var V="a",D=__DATA__;
var css="html:not(.lang-en) .bk-e{display:none!important}html.lang-en .bk-a{display:none!important}"+
".bk-item{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;border:1px solid #BCC2CC;border-radius:12px;background:#fff;color:#1F2937;font-weight:700;font-size:13px;text-decoration:none;-webkit-tap-highlight-color:transparent}.bk-item:hover,.bk-item:focus-visible{border-color:#C59B27}.bk-item:focus{outline:none}.bk-item:focus-visible{outline:2px solid #C59B27;outline-offset:2px}.bk-item:active{border-color:#C59B27;background:#F2EEE6}.bk-item small{color:#6B7280;font-weight:600;font-size:11px}"+
"#bk-drawer{position:fixed;top:0;bottom:0;inset-inline-end:0;width:84%;max-width:360px;background:#fff;z-index:90;transition:transform .25s;display:flex;flex-direction:column;border-inline-start:1px solid #BCC2CC}html[dir=rtl] #bk-drawer{transform:translateX(-105%);box-shadow:4px 0 24px rgba(0,0,0,.25)}html[dir=ltr] #bk-drawer{transform:translateX(105%);box-shadow:-4px 0 24px rgba(0,0,0,.25)}#bk-drawer.open{transform:none!important}"+
".bk-row{position:absolute;top:6px;bottom:auto;transform:none;height:74px;left:12px;direction:ltr;display:flex!important;flex-direction:column-reverse!important;justify-content:center;gap:6px;flex:0 0 auto}.bk-row>button{flex:0 0 34px;width:34px!important;height:34px!important;box-sizing:border-box!important;padding:0!important;border-radius:10px!important;border-width:1px!important;font-size:15px!important}header div[style*='min-height:56px']{min-height:74px;display:flex!important;align-items:center!important}#hd-name{position:relative!important;height:74px!important;display:block!important;border-right:0!important;padding:0!important}#hd-name h1{position:absolute!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;padding-inline-start:18px!important}#hd-name h1::after{content:'';position:absolute;top:50%;transform:translateY(-50%);inset-inline-start:0;width:6px;height:1em;background:var(--eb-gold);border-radius:1px}html.lang-en header div[style*='border-right:6px']{border-right:0!important;border-left:0!important;padding:0!important}#hd-row{display:none!important}header{border-bottom:0!important}header>div:first-child{background-image:linear-gradient(90deg,var(--eb-gold-lo) 0%,var(--eb-gold-hi) 45%,var(--eb-gold) 100%),linear-gradient(180deg,var(--eb-ink-dark) 0%,var(--eb-ink-750) 100%)!important;background-size:100% 2px,100% 100%!important;background-position:left bottom,left top!important;background-repeat:no-repeat,no-repeat!important}header>div:nth-child(2){display:none!important}#hd-name{position:static!important}html.lang-en .bk-row{left:auto;right:12px}html.lang-en header div[style*='border-right:6px']{border-right:0!important;border-left:6px solid #C59B27;padding:2px 0 4px 14px!important}header.bg-white.pt-6{padding-top:.75rem}html.lang-en header h1{padding-right:52px}#bk-burger{width:34px;height:34px;background:transparent!important;border:1px solid #C59B27!important;border-radius:10px!important;box-shadow:none}#bk-burger:hover,#bk-burger:focus,#bk-burger:active,#bk-burger:focus-visible{background:transparent!important;border-color:#C59B27!important;outline:none}#lang-toggle{font-size:15px!important;line-height:1!important;font-weight:800!important;display:inline-flex!important;align-items:center!important;justify-content:center!important}#bk-ov{position:fixed;inset:0;background:rgba(0,0,0,.4);z-index:80;display:none}#bk-ov.open{display:block}";
var st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
function items(){return D.map(function(d){return '<a class="bk-item bk-a" href="banks/'+d[0]+'/"><span>'+d[1]+'</span><small>'+d[3]+' منتج</small></a><a class="bk-item bk-e" href="en/banks/'+d[0]+'/"><span>'+d[2]+'</span><small>'+d[3]+' products</small></a>'}).join("")}
var TA='<span class="bk-a">تصفح حسب البنك</span><span class="bk-e">Browse by bank</span>';
if(V==="a"){var hd=document.querySelector("header");hd.style.position="relative";var row=document.createElement("div");row.className="bk-row";
row.innerHTML='<button id="bk-burger" type="button" aria-label="menu" class="inline-flex items-center justify-center rounded-xl" style="cursor:pointer"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#C59B27" stroke-width="2.6" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button><button type="button" id="lang-toggle" class="lang-btn" data-lang="en" aria-label="EN — English">EN</button>';var bar=hd.querySelector("div");(bar||hd).style.position="relative";if(bar)bar.style.minHeight="90px";(bar||hd).appendChild(row);
try{if(hd.children.length>2){hd.insertAdjacentElement("afterend",hd.children[2])}}catch(e){}var ov=document.createElement("div");ov.id="bk-ov";var dr=document.createElement("div");dr.id="bk-drawer";
dr.innerHTML='<div style="display:flex;align-items:center;justify-content:space-between;padding:14px 16px;border-bottom:1px solid #E5E7EB"><span style="font-weight:900;color:#000;font-size:15px">'+TA+'</span><button id="bk-x" type="button" style="font-size:22px;line-height:1;color:#000;font-weight:800;cursor:pointer;background:none;border:0">×</button></div><div style="overflow:auto;padding:12px;display:flex;flex-direction:column;gap:8px">'+items()+'</div>';
function pos(){var h1=hd.querySelector("h1");if(!h1)return;var a=h1.getBoundingClientRect(),b=hd.getBoundingClientRect();}document.body.appendChild(ov);document.body.appendChild(dr);
function t(o){dr.classList.toggle("open",o);ov.classList.toggle("open",o)}
document.getElementById("bk-burger").onclick=function(){t(true)};document.getElementById("bk-x").onclick=function(){t(false)};ov.onclick=function(){t(false)}}
if(V==="b"){var lb=document.getElementById("lang-bar");var b=document.createElement("button");b.type="button";b.id="bk-btn";b.className="text-xs font-bold px-3.5 py-2 rounded-xl bg-bordeaux text-white hover:bg-bordeaux-dark transition shadow-sm";b.style.cssText="margin-right:auto;cursor:pointer";b.innerHTML="🏦 "+TA+" ▾";lb.insertBefore(b,lb.firstChild);
var pn=document.createElement("div");pn.id="bk-panel";pn.style.cssText="display:none;margin:12px 16px 0";pn.innerHTML='<div class="bg-white rounded-2xl border shadow-sm" style="border-color:#BCC2CC;padding:14px"><div style="font-weight:900;color:#000;font-size:15px;margin-bottom:10px">'+TA+'</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">'+items()+'</div></div>';
lb.parentNode.insertBefore(pn,lb.nextSibling);b.onclick=function(){pn.style.display=pn.style.display==="none"?"block":"none"}}
})();'''
    return '<script>' + js.replace('__DATA__', json.dumps(data, ensure_ascii=False)) + '</script>'


# 14 Dec 2026 (Mohamed, via main): the drawer's numbers are written into the page, and nothing refreshed them
# after new products landed - it still said 634 products across 35 banks while the page headline said 1,015 in 36.
# Every build now rewrites that block from the same product data the pages are built from, so it cannot drift.
BLOCK_RE = re.compile(r'<script>\(function\(\)\{var V="a",D=\[.*?\}\)\(\);</script>', re.S)


def sync_into(page_html):
    """Replace the homepage bank-count block with a freshly generated one. No-op when the block is absent."""
    keep = list(sys.argv)  # build() rewrites sys.argv to import mk_pages quietly; give the caller its own back
    try:
        return BLOCK_RE.sub(lambda m: build(), page_html, count=1)
    finally:
        sys.argv = keep
