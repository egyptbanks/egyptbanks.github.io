# -*- coding: utf-8 -*-
"""The «ثبت التطبيق» bottom bar: one source for the pages that carry it.

2 Jan 2027 (Mohamed, via main): a new visitor gets a small bottom bar with an install button. The button
must really install: the bar keeps the browser's beforeinstallprompt event and calls prompt() on the click.
iOS has no install API, so there the bar shows the Share instruction and no button. A dismissal is stored
on the device and the bar never returns; a visitor already running the installed app never sees it.

Arabic is the source. An English page gets the same block with the interface strings swapped, and a missing
string raises here rather than shipping Arabic inside an English page.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK_FILE = os.path.join(HERE, "install_bar.html")

EN = {
    "ثبت التطبيق للوصول الأسرع من غير ما تفتح المتصفح": "Install the app for faster access, without the browser",
    "تثبيت": "Install",
    "إغلاق": "Close",
    "من Share اختار «إضافة إلى الشاشة الرئيسية»": "In Share, choose «Add to Home Screen»",
    "تثبيت التطبيق على الآيفون": "Install the app on iPhone",
    "اضغط <b>Share</b> تحت في سفاري ← <b>إضافة إلى الشاشة الرئيسية</b> ← <b>إضافة</b>": "Tap <b>Share</b> at the bottom of Safari, then <b>Add to Home Screen</b>, then <b>Add</b>",
    "الشريط ده بيختفي بعد ما تضيف التطبيق.": "This bar disappears once you add the app.",
}


def block(lang="ar"):
    html = open(BLOCK_FILE, encoding="utf-8").read().rstrip("\n")
    if lang == "ar":
        return html
    for ar, en in sorted(EN.items(), key=lambda kv: -len(kv[0])):  # longest first, so «تثبيت» never eats the title
        html = html.replace(ar, en)
    if re.search(r"[\u0600-\u06FF]", html):
        raise SystemExit("install_bar: an Arabic string has no English key: %s"
                         % re.search(r"[\u0600-\u06FF][^\"<]*", html).group(0)[:40])
    return html
