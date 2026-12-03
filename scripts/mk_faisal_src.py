# Faisal Islamic Bank: point the four certificate products at the official return-rates page
# (the page that actually prints the quarterly rates), refresh the source label and review date.
import json
URL = "https://www.faisalbank.com.eg/ar/Retail/Account-Return-Rates"
LABEL = "صفحة معدلات العائد الرسمية — بنك فيصل الإسلامي"
REV = "3 ديسمبر 2026"
CERTS = {"faisal-nama-7y", "faisal-izdihar-5y", "faisal-4y", "faisal-3y"}
d = json.load(open("preview/egp_extra.json", encoding="utf-8"))
n = 0
for p in d["products"]:
    if p["bankId"] != "FAISAL": continue
    if p["id"] in CERTS: p["sourceUrl"] = URL
    p["sourceLabel"] = LABEL
    p["reviewedDate"] = REV
    n += 1
json.dump(d, open("preview/egp_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("faisal updated", n)
