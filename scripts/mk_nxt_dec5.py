# -*- coding: utf-8 -*-
# NXT (بنك نكست التجاري) certificate page read 5 Dec 2026 in the cloud browser:
# the 3-year EGP fixed certificate now pays 19.00/19.25/19.75/20.00 (was 18.00-18.50 in our data),
# and the page publishes per-year redemption schedules for 3y/4y/5y/Edge/USD-3y. Preview only.
import json, io, re

R3 = ("قواعد الاسترداد المنشورة في صفحة البنك: من الشهر السابع حتى نهاية السنة الأولى 10.00%، "
      "وبعد السنة الأولى 9.00%، وبعد السنة الثانية 8.00%.")
R4 = ("قواعد الاسترداد المنشورة في صفحة البنك: من الشهر السابع حتى نهاية السنة الأولى 10.00%، "
      "وبعد السنة الأولى 9.00%، وبعد الثانية 8.00%، وبعد الثالثة 7.00%.")
R5 = ("قواعد الاسترداد المنشورة في صفحة البنك: من الشهر السابع حتى نهاية السنة الأولى 5.50%، "
      "وبعد الأولى 5.00%، وبعد الثانية 4.50%، ومن الثالثة حتى الخامسة 4.00%.")
RE = ("قواعد الاسترداد المنشورة في صفحة البنك: من الشهر السابع حتى نهاية السنة الأولى 8.00%، "
      "وفي السنة الثانية 7.00%، وفي السنة الثالثة 6.00%.")
RU = ("عمولة الاسترداد المنشورة في صفحة البنك: 3.50% من الشهر السابع حتى نهاية السنة الأولى، "
      "و3.00% في السنة الثانية، و2.50% في السنة الثالثة.")

EN = {
 R3: ("Redemption rules published on the bank's page: #% from the seventh month to the end of the first "
      "year, #% after the first year and #% after the second year."),
 R4: ("Redemption rules published on the bank's page: #% from the seventh month to the end of the first "
      "year, then #%, #% and #% in the following years."),
 R5: ("Redemption rules published on the bank's page: #% from the seventh month to the end of the first "
      "year, then #%, #%, and #% from the third to the fifth year."),
 RE: ("Redemption rules published on the bank's page: #% from the seventh month to the end of the first "
      "year, #% in the second year and #% in the third year."),
 RU: ("Redemption commission published on the bank's page: #% from the seventh month to the end of the "
      "first year, #% in the second year and #% in the third year."),
}
T3 = "من 19.00% حتى 20.00% سنوياً حسب دورية الصرف (وفق صفحة البنك)"
EN_T3 = "From #% to #% a year depending on payout frequency (per the bank's page)"
TIERS3 = [{"label": "صرف شهري", "rate": "19.00% سنوياً"}, {"label": "صرف ربع سنوي", "rate": "19.25% سنوياً"},
          {"label": "صرف نصف سنوي", "rate": "19.75% سنوياً"}, {"label": "صرف سنوي", "rate": "20.00% سنوياً"}]
DATE = "5 ديسمبر 2026"
mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)

RD = {"nxt-fixed-3y": R3, "nxt-fixed-4y": R4, "nxt-fixed-5y": R5, "nxt-edge-3y": RE, "usd-nxt-fixed-3y": RU}
n = 0
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        pid = p["id"]
        if pid == "nxt-fixed-3y":
            p["headlineRate"] = 20.0
            p["rateDisplay"] = T3
            p["tiers"] = TIERS3
            p["reviewedDate"] = DATE
            n += 1
        if pid in RD:
            p["redemption"] = RD[pid]
            p["reviewedDate"] = DATE
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("nxt records touched", n)

m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
added = 0
for ar, en in list(EN.items()) + [(T3, EN_T3)]:
    k = mask(ar)
    if m.get(k) == en:
        continue
    assert k.count("#") == en.count("#"), (ar[:40], k.count("#"), en.count("#"))
    m[k] = en
    added += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("en strings added", added)
