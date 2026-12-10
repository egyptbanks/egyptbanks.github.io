# -*- coding: utf-8 -*-
"""English pairs for the 10 Dec 2026 audit batch 2 strings (AAIB, NXT Edge, NXT Tharwa Plus, EGBANK Tharwa Plus)."""
import io, json

P = "scripts/en_round5.json"
d = json.load(io.open(P, encoding="utf-8"))
pairs = d["pairs"]

NEW = {
    # ---- AAIB floating 3y CD
    "من 20.00% (صرف ربع سنوي) حتى 20.50% (صرف شهري) — والصرف اليومي 20.25%":
        "From 20.00% (quarterly payout) to 20.50% (monthly payout) — daily payout 20.25%",
    "20.25% سنوياً": "20.25% per year",
    "العائد متغير: سعر الكوريدور للإيداع المعلن من البنك المركزي + 0.25% للصرف اليومي و+ 0.50% للشهري، ويساوي الكوريدور للصرف ربع السنوي":
        "Variable return: the CBE published deposit corridor rate + 0.25% for daily payout and + 0.50% for monthly, and equal to the corridor for quarterly payout",
    "الحساب بسعر المركزي الحالي 20.00%: 20.00% + 0.25% = 20.25% يومي، و20.00% + 0.50% = 20.50% شهري، والربع سنوي 20.00%":
        "Calculated on the current CBE rate of 20.00%: 20.00% + 0.25% = 20.25% daily, 20.00% + 0.50% = 20.50% monthly, and 20.00% for quarterly",
    "الرقم محسوب من معادلة البنك ومش مطبوع على صفحته، وبيتغيّر لما البنك المركزي يغيّر سعر الإيداع لليلة واحدة":
        "The figure is calculated from the bank's formula and is not printed on its page; it changes when the CBE changes the overnight deposit rate",
    "الصفحة الرسمية في 10 ديسمبر 2026: «سعر الفائدة متغير علي أساس سعر الكوريدور للايداع» — يومي +0.25%، شهري +0.50%، ربع سنوي يعادل سعر الكوريدور للإيداع لليلة واحدة":
        "Official page on 10 December 2026: the rate is variable on the basis of the deposit corridor rate - daily +0.25%, monthly +0.50%, quarterly equal to the overnight deposit corridor rate",
    "أساس الترتيب: العائد الحالي المحسوب من معادلة البنك (20.50% مع الصرف الشهري)":
        "Ranking basis: the current rate calculated from the bank's formula (20.50% with monthly payout)",
    # ---- NXT Edge 3y
    "من 20.50% (صرف شهري) حتى 21.00% (صرف ربع سنوي)":
        "From 20.50% (monthly payout) to 21.00% (quarterly payout)",
    "21.00% سنوياً": "21.00% per year",
    "العائد متغير: سعر الإيداع لليلة واحدة المعلن من البنك المركزي + 0.50% للصرف الشهري و+ 1.00% للصرف ربع السنوي":
        "Variable return: the CBE published overnight deposit rate + 0.50% for monthly payout and + 1.00% for quarterly payout",
    "الحساب بسعر المركزي الحالي 20.00%: 20.00% + 0.50% = 20.50% شهري، و20.00% + 1.00% = 21.00% ربع سنوي":
        "Calculated on the current CBE rate of 20.00%: 20.00% + 0.50% = 20.50% monthly, 20.00% + 1.00% = 21.00% quarterly",
    "الصفحة الرسمية في 10 ديسمبر 2026: «سعر الإيداع المعلن من البنك المركزي المصري + 0.5%» للصرف الشهري و«+ 1 %» للصرف ربع السنوي":
        "Official page on 10 December 2026: the CBE published deposit rate + 0.5% for monthly payout and + 1% for quarterly payout",
    "الاسترداد بعد 6 أشهر من الإصدار: من الشهر السابع إلى 12 شهراً 8.00%، السنة الثانية 7.00%، السنة الثالثة 6.00%":
        "Redeemable after 6 months from issue: 8.00% from month seven to month twelve, 7.00% in the second year, 6.00% in the third year",
    "الاقتراض بضمان الشهادة حتى 90% من قيمتها الاسمية":
        "Borrowing against the certificate up to 90% of its nominal value",
    # ---- EGBANK Tharwa Plus
    "متغير (ثابت في السنة الأولى)": "Variable (fixed in the first year)",
    "18.00% ثابت في السنة الأولى، ثم عائد متغير يساوي سعر الإيداع لليلة واحدة المعلن من البنك المركزي (حالياً 20.00%) في السنتين الثانية والثالثة":
        "18.00% fixed in the first year, then a variable return equal to the CBE published overnight deposit rate (20.00% at present) in the second and third years",
    "السنتان الثانية والثالثة": "Second and third years",
    "سعر الإيداع لليلة واحدة (حالياً 20.00% سنوياً)": "Overnight deposit rate (20.00% per year at present)",
    "العائد متغير بعد السنة الأولى ويساوي سعر الإيداع لليلة واحدة المعلن من البنك المركزي المصري الساري من اليوم التالي لنهاية السنة الأولى":
        "The return is variable after the first year and equals the CBE published overnight deposit rate in force from the day after the end of the first year",
    "الصفحة الرسمية في 10 ديسمبر 2026: «معدل العائد ثابت خلال السنة الأولى وقدره 18% سنويا» و«معدل العائد متغير بعد مرور سنة ويساوى سعر الايداع المعلن من البنك المركزى المصرى لمدة ليلة واحدة»":
        "Official page on 10 December 2026: the rate is fixed at 18% per year during the first year, and variable after one year, equal to the CBE published overnight deposit rate",
    "الاسترداد بعد 6 أشهر من الإصدار برسوم استرداد كنسبة من العائد المنصرف: 75% من الشهر السابع حتى نهاية السنة الأولى، ثم 65% و55%":
        "Redemption after 6 months from issue carries a fee taken as a share of the paid return: 75% from month seven to the end of the first year, then 65% and 55%",
    "الصفحة تكرر سطر «السنة التانية» مرتين في جدول الاسترداد (65% ثم 55%)، والأرجح أن الثانية هي السنة الثالثة":
        "The page repeats the second-year line twice in the redemption table (65% then 55%); the second is most likely the third year",
    "للأفراد فقط، بما في ذلك القُصّر": "For individuals only, minors included",
    # ---- NXT Tharwa Plus (corridor-linked)
    "عائد متغير: سعر الكوريدور −0.25% للصرف اليومي، −0.15% للشهري، ويساوي الكوريدور للصرف ربع السنوي (الكوريدور حالياً من 20.00% إلى 21.00%، وسعر العملية الرئيسية 20.50%)":
        "Variable return: the corridor rate -0.25% for daily payout, -0.15% for monthly, and equal to the corridor for quarterly payout (the corridor is currently 20.00% to 21.00%, with the main operation rate at 20.50%)",
    "الصفحة الرسمية في 10 ديسمبر 2026: «يومي: سعر الكوريدور -0.25%»، «شهري: سعر الكوريدور -0.15%»، «ربع سنوى: سعر الكوريدور»":
        "Official page on 10 December 2026: daily: corridor rate -0.25%; monthly: corridor rate -0.15%; quarterly: the corridor rate",
    "الصفحة لا تحدد أي رقم من أرقام الكوريدور تقصده، فبنعرض الهامش ونطاق الكوريدور المعلن من البنك المركزي بدل رقم واحد محسوب":
        "The page does not say which corridor figure it means, so the margin and the CBE published corridor range are shown instead of one calculated figure",
    "الحد الأدنى للشهادة 10,000 جنيه ومضاعفات 1,000 جنيه": "Minimum certificate 10,000 EGP and multiples of 1,000 EGP",
    "الاسترداد بعد 6 أشهر من الإصدار: من الشهر السابع إلى نهاية السنة الأولى 4%، السنة الثانية 3%، السنة الثالثة 2%":
        "Redemption after 6 months from issue: 4% from month seven to the end of the first year, 3% in the second year, 2% in the third year",
}

added = 0
for k, v in NEW.items():
    if k not in pairs:
        pairs[k] = v
        added += 1
io.open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("added", added, "total", len(pairs))
