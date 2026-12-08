# Preview-only design mock for the comparison page. Writes preview/compare/index.html (noindex).
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
data = json.load(open("data/products.json", encoding="utf-8"))
prods = data["products"]
banks = {b["id"]: b for b in data.get("banks", []) if isinstance(b, dict)}

def bank_name(bid):
    b = banks.get(bid) or {}
    return b.get("nameAr") or b.get("name") or bid

rows = []
for p in prods:
    m = re.search(r"(\d+(?:\.\d+)?)\s*%\s*سنو", p.get("rateDisplay") or "")
    if not m:
        continue
    if p.get("category") not in ("certificates", "deposits", "accounts"):
        continue
    disp = p.get("rateDisplay") or ""
    # only rows whose headline figure is an annual yield
    if "مقدماً" in disp or "نصف سنوي مركب" in disp:
        continue
    rows.append((float(m.group(1)), p))
rows.sort(key=lambda t: -t[0])
seen, pick = set(), []
for rate, p in rows:
    if p["bankId"] in seen:
        continue
    seen.add(p["bankId"]); pick.append((rate, p))
    if len(pick) == 8:
        break

CAT = {"certificates": "شهادة", "deposits": "وديعة", "accounts": "حساب توفير"}

def badge(txt, cls=""):
    return f'<span class="bdg {cls}">{html.escape(txt)}</span>'

trs = []
for i, (rate, p) in enumerate(pick):
    top = i == 0
    trs.append(f"""<tr class="row{' rank-top' if top else ''}">
  <td class="c-bank"><span class="bk">{html.escape(bank_name(p['bankId']))}</span><span class="bk-en">{html.escape(p['bankId'])}</span></td>
  <td class="c-prod"><span class="pname">{html.escape(p['name'])}</span><span class="pcat">{CAT.get(p['category'],'')}</span></td>
  <td class="c-rate"><span class="rate">{rate:.2f}%</span>{'<span class="bdg bdg-top">أعلى عائد</span>' if top else ''}</td>
  <td class="c-meta">{badge(p.get('payout') or 'غير متاح','bdg-yield')}</td>
  <td class="c-meta">{badge(p.get('duration') or 'غير متاح','bdg-term')}</td>
  <td class="c-meta">{badge(p.get('minAmount') or 'غير متاح','bdg-min')}</td>
  <td class="c-act"><a class="cmp" href="#">قارن</a></td>
</tr>""")

cards = []
for i, (rate, p) in enumerate(pick):
    top = i == 0
    cards.append(f"""<article class="mcard{' rank-top' if top else ''}">
  <div class="mc-h"><span class="bk">{html.escape(bank_name(p['bankId']))}</span><span class="rate">{rate:.2f}%</span></div>
  <div class="mc-t">{html.escape(p['name'])}</div>
  <div class="mc-b">{badge(p.get('payout') or 'غير متاح','bdg-yield')}{badge(p.get('duration') or 'غير متاح','bdg-term')}{badge(p.get('minAmount') or 'غير متاح','bdg-min')}{'<span class="bdg bdg-top">أعلى عائد</span>' if top else ''}</div>
  <a class="cmp" href="#">قارن هذا الوعاء</a>
</article>""")

CSS = """
:root{
  --bg:#FAFAFA; --bg-soft:#F1EDE7; --bg-soft-2:#EAE4DB; --surface:#FFFFFF; --surface-2:#F4F1EC;
  --text:#262A30; --text-2:#5F656E; --text-3:#6E6A62;
  --border:#D9D3C9; --border-strong:#BCC2CC;
  --accent:#C59B27; --accent-hi:#E6C25A; --accent-lo:#8A6A1F; --accent-soft:#F0EBE2; --on-accent:#262A30;
  --pos:#0F7A46; --pos-soft:#E7F3EC; --neg:#B3261E; --neg-soft:#FBECEA;
  --bdg-yield:#F0EBE2; --bdg-term:#F1EDE7; --bdg-min:#F4F1EC;
  --radius:14px; --shadow:0 1px 2px rgba(38,42,48,.06);
}
html[data-theme="brief"]{
  --bg:#FAF9F6; --bg-soft:#F1F5F9; --bg-soft-2:#E2E8F0; --surface:#FFFFFF; --surface-2:#F8FAFC;
  --text:#0F172A; --text-2:#475569; --text-3:#64748B;
  --border:#E2E8F0; --border-strong:#CBD5E1;
  --accent:#C59B27; --accent-hi:#E6C25A; --accent-lo:#8A6A1F; --accent-soft:#F5EFE0; --on-accent:#262A30;
  --pos:#047857; --pos-soft:#ECFDF5; --neg:#B91C1C; --neg-soft:#FEF2F2;
  --bdg-yield:#F5EFE0; --bdg-term:#F1F5F9; --bdg-min:#F8FAFC;
  --shadow:0 1px 2px rgba(15,23,42,.06);
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:'Cairo',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;line-height:1.6}
a{color:inherit}
.wrap{max-width:1120px;margin:0 auto;padding:0 16px}
.top{position:sticky;top:0;z-index:5;background:linear-gradient(180deg,#15181B 0%,#23282E 100%);display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 16px}
.brand{color:#C59B27;font-weight:900;font-size:22px;border-inline-start:6px solid #C59B27;padding-inline-start:12px;text-decoration:none;white-space:nowrap}
.tswitch{display:flex;gap:6px}
.tswitch a{display:inline-flex;align-items:center;height:40px;padding:0 12px;border:2px solid #C59B27;border-radius:12px;color:#C59B27;font-weight:800;font-size:13px;text-decoration:none;white-space:nowrap}
.tswitch a.on{background:#C59B27;color:#262A30}
.hair{height:1.5px;background:linear-gradient(90deg,#8A6A1F 0%,#E6C25A 45%,#C59B27 100%)}
h1{font-size:clamp(20px,4.6vw,30px);margin:22px 0 2px;font-weight:900;letter-spacing:-.2px}
.sub{color:var(--text-2);font-size:12px;margin:0 0 18px}
.filters{position:relative;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px;margin-bottom:14px}
.reset{position:absolute;inset-inline-end:14px;bottom:14px;font-size:11px;font-weight:900;color:var(--accent-lo);text-decoration:none;border-bottom:1px solid var(--accent)}
.frow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.frow+.frow{margin-top:10px}
.flabel{font-size:11px;font-weight:800;color:var(--text-3);min-width:64px}
.chip{border:1px solid var(--border-strong);background:var(--bg-soft);color:var(--text);border-radius:10px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer}
.chip.on{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}
.chip:focus-visible,.cmp:focus-visible,.tswitch a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.switch{display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:800;color:var(--text-2)}
.switch input{accent-color:var(--accent);width:18px;height:18px}
.specimen{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:var(--surface-2);border:1px dashed var(--border-strong);border-radius:var(--radius);padding:10px 12px;margin-bottom:14px}
.specimen .t{font-size:11px;font-weight:800;color:var(--text-3);margin-inline-end:6px}
.bdg{display:inline-block;border:1px solid var(--border);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;color:var(--text-2);background:var(--bg-soft);white-space:nowrap}
.bdg-yield{background:var(--bdg-yield)}
.bdg-term{background:var(--bdg-term)}
.bdg-min{background:var(--bdg-min)}
.bdg-top{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}
.pos{color:var(--pos);background:var(--pos-soft);border:1px solid var(--pos);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:900}
.neg{color:var(--neg);background:var(--neg-soft);border:1px solid var(--neg);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:900}
.resline{display:flex;align-items:baseline;gap:8px;margin:0 2px 8px}
.res{font-size:13px;font-weight:900;color:var(--text)}
.resn{font-size:11px;font-weight:700;color:var(--text-3)}
.tablecard{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);overflow:hidden}
table{width:100%;border-collapse:collapse;table-layout:fixed}
col.c1{width:17%}col.c2{width:27%}col.c3{width:12%}col.c4{width:14%}col.c5{width:10%}col.c6{width:12%}col.c7{width:8%}
thead th{font-size:11px;font-weight:800;color:var(--text-3);text-align:start;padding:12px 14px;background:var(--surface-2);border-bottom:1px solid var(--border)}
tbody td{padding:12px 14px;border-bottom:1px solid var(--border);vertical-align:middle;font-size:13px;word-break:normal;overflow-wrap:anywhere}
tbody tr:last-child td{border-bottom:0}
tbody tr:hover{background:var(--bg-soft)}
tr.rank-top td:first-child{box-shadow:inset -3px 0 0 var(--accent)}
.bk{display:block;font-weight:900;font-size:13px}
.bk-en{display:block;font-size:10px;color:var(--text-3);font-weight:700;letter-spacing:.4px}
.pname{display:block;font-weight:800}
.pcat{display:block;font-size:11px;color:var(--text-3);font-weight:700}
.rate{font-variant-numeric:tabular-nums;font-weight:900;font-size:18px;color:var(--text)}
.c-rate .bdg-top{margin-inline-start:6px;vertical-align:2px}
.cmp{display:inline-block;border:1px solid var(--accent);color:var(--accent-lo);border-radius:10px;padding:7px 12px;font-size:12px;font-weight:900;text-decoration:none;white-space:nowrap}
.cmp:hover{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.cards{display:none}
.mcard{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px;margin-bottom:10px}
.mcard.rank-top{box-shadow:inset -3px 0 0 var(--accent),var(--shadow)}
.mc-h{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.mc-t{font-size:13px;font-weight:800;margin:2px 0 8px;color:var(--text)}
.mc-b{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.mc-b .cmp{display:block;text-align:center}
.note{font-size:11px;color:var(--text-3);margin:14px 0 40px}
@media(max-width:760px){
  table,.resline{display:flex;align-items:baseline;gap:8px;margin:0 2px 8px}
.res{font-size:13px;font-weight:900;color:var(--text)}
.resn{font-size:11px;font-weight:700;color:var(--text-3)}
.tablecard{display:none}
  .cards{display:block}
  .flabel{min-width:100%}
  .reset{position:static;display:inline-block;margin-top:12px}
  h1{margin-top:16px}
  .brand{font-size:18px}
  .tswitch a{padding:0 8px;font-size:11px}
}
"""

page = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl" data-theme="current">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>تصور صفحة المقارنة — البنوك في مصر</title>
<meta name="robots" content="noindex,nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="top">
  <a class="brand" href="../">البنوك في مصر</a>
  <div class="tswitch"><a id="t-cur" href="?theme=current">A · الحالي</a><a id="t-brf" href="?theme=brief">B · تصور محمد</a></div>
</div>
<div class="hair"></div>
<div class="wrap">
  <h1>مقارنة الأوعية الادخارية</h1>
  <p class="sub">تصور تصميمي — الأسعار من بيانات الموقع، الشارات وحالات التباين للعرض فقط</p>

  <div class="filters">
    <div class="frow"><span class="flabel">نوع الوعاء</span>
      <button class="chip on">الكل</button><button class="chip">شهادات</button><button class="chip">ودائع</button><button class="chip">حسابات توفير</button><button class="chip">صناديق</button>
    </div>
    <div class="frow"><span class="flabel">المدة</span>
      <button class="chip on">الكل</button><button class="chip">6 شهور</button><button class="chip">12 شهر</button><button class="chip">24 شهر</button><button class="chip">36 شهر</button>
    </div>
    <div class="frow"><span class="flabel">الحد الأدنى</span>
      <button class="chip on">الكل</button><button class="chip">حتى 1,000 جم</button><button class="chip">حتى 50,000 جم</button><button class="chip">أكثر من 50,000</button>
      <label class="switch"><input type="checkbox"> إسلامي فقط</label>
    </div>
    <a class="reset" href="#">إعادة تعيين</a>
  </div>

  <div class="specimen">
    <span class="t">الشارات والحالات</span>
    <span class="bdg bdg-top">أعلى عائد</span>
    <span class="bdg bdg-yield">عائد شهري</span>
    <span class="bdg bdg-term">12 شهر</span>
    <span class="bdg bdg-min">من 1,000 جم</span>
    <span class="pos">▲ +0.25%</span>
    <span class="neg">▼ -0.10%</span>
  </div>

  <div class="resline"><span class="res">8 أوعية مطابقة</span><span class="resn">من 674 منتجاً في 36 بنكاً</span></div>
  <div class="tablecard">
    <table>
      <colgroup><col class="c1"><col class="c2"><col class="c3"><col class="c4"><col class="c5"><col class="c6"><col class="c7"></colgroup>
      <thead><tr><th>البنك</th><th>الوعاء</th><th>العائد السنوي</th><th>دورية العائد</th><th>المدة</th><th>الحد الأدنى</th><th></th></tr></thead>
      <tbody>{''.join(trs)}</tbody>
    </table>
  </div>
  <div class="cards">{''.join(cards)}</div>

  <p class="note">نسخة معاينة غير معتمدة. الأسعار من بيانات الموقع (674 منتجاً، 36 بنكاً) وتاريخ المراجعة في صفحة كل منتج.</p>
</div>
<script>
(function(){{
  var q=new URLSearchParams(location.search), t=q.get('theme')||'current';
  if(t!=='brief') t='current';
  document.documentElement.setAttribute('data-theme',t);
  document.getElementById(t==='brief'?'t-brf':'t-cur').classList.add('on');
}})();
</script>
</body>
</html>"""
os.makedirs("preview/compare", exist_ok=True)
open("preview/compare/index.html", "w", encoding="utf-8").write(page)
print("wrote preview/compare/index.html", len(page), "bytes;", len(pick), "rows")
for r,p in pick: print(round(r,2), p['bankId'], p['name'][:40], '|', p.get('payout'), '|', p.get('duration'), '|', p.get('minAmount'))
