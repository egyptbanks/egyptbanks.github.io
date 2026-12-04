# -*- coding: utf-8 -*-
# ADIB: official sheet "Liability Products - 1st December 2026" (updated savings tiers). Edits existing records only.
import json, io
SRC="https://www.adib.eg/media/102003/LiabilitiesProductsRates-EnArWebsite.pdf"
NOTE="نشرة العوائد الرسمية بتاريخ 1 ديسمبر 2026"
def tr(rows): return [{"label":l,"rate":r} for l,r in rows]
labs=["0 - 249,999 جم","250,000 - 499,999 جم","500,000 - 999,999 جم","مليون - 1.99 مليون جم","2 - 4.99 مليون جم","5 - 9.99 مليون جم","10 ملايين فأكثر جم"]
G=[(0,0),(5.5,6.5),(5.75,6.75),(7.5,8.5),(11.4,12.4),(13.15,14.15),(17.75,18.75)]
F=[(8.5,9.5),(10.5,11.5),(12.75,13.75),(13.9,14.9),(14.9,15.9),(15.5,16.5),(16.25,17.25)]
D=[(7.5,8.5),(9.5,10.5),(11.75,12.75),(12.9,13.9),(13.9,14.9),(14.5,15.5),(15.25,16.25)]
f=lambda a,b:f"{a:.2f}% (بلس {b:.2f}%)"
gt=[]
for name,rows in (("الغني",G),("الثروة",F),("الماسي",D)):
    for l,(a,b) in zip(labs,rows): gt.append({"label":f"{name}: {l}","rate":f(a,b)})
sfx=[("أقل من 40,000 جم","0.00%"),("من 40,000 إلى 249,999 جم","8.50%"),("من 250,000 إلى 499,999 جم","9.50%"),("من 500,000 إلى 999,999 جم","10.50%"),("من مليون إلى 2.99 مليون جم","12.00%"),("3 ملايين جم فأكثر","13.00%")]
path="preview/egp_extra.json"
d=json.load(io.open(path,encoding="utf-8"))
for p in d["products"]:
    if p["id"]=="adib-savings-ghina":
        p["tiers"]=gt; p["headlineRate"]=18.75; p["rateDisplay"]="حتى 18.75% سنوياً حسب الشريحة والحساب"
    elif p["id"]=="adib-sfx-savings":
        p["tiers"]=tr(sfx); p["headlineRate"]=13.0; p["rateDisplay"]="من 8.50% حتى 13.00% سنوياً حسب الشريحة"
    elif p["id"] in("adib-floating-wekala","adib-mudaraba-td"):
        p["notes"]=[n for n in p["notes"] if "15 نوفمبر" not in n]+[NOTE]; p["sourceUrl"]=SRC; p["reviewedDate"]="4 ديسمبر 2026"; continue
    else: continue
    p["notes"]=[n for n in p["notes"] if "15 نوفمبر" not in n]+[NOTE]; p["sourceUrl"]=SRC; p["reviewedDate"]="4 ديسمبر 2026"
io.open(path,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1))
print("ok")

# Sukuk rates re-verified against the 1 Dec 2026 sheet (values unchanged vs the 15 Nov sheet): move source + date to the current sheet.
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    n = 0
    for p in d["products"]:
        if p["id"].startswith(("adib-sukuk-", "usd-adib-sukuk-")):
            p["notes"] = [x for x in p.get("notes", []) if "15 نوفمبر" not in x and "1 ديسمبر" not in x] + [NOTE]
            p["sourceUrl"] = SRC
            p["reviewedDate"] = "4 ديسمبر 2026"
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print("sukuk metadata", path, n)
