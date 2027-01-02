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
    "ثبّت التطبيق للوصول إليه مباشرة دون فتح المتصفح": "Install the app to reach it directly, without opening the browser",
    "ثبّت التطبيق للوصول إليه مباشرة": "Install the app to reach it directly",
    "دون فتح المتصفح": "without opening the browser",
    "تثبيت": "Install",
    "إغلاق": "Close",
    "من زر المشاركة اختر «إضافة إلى الشاشة الرئيسية»": "From the Share button, choose «Add to Home Screen»",
    "تثبيت التطبيق على الآيفون": "Install the app on iPhone",
    "اضغط زر المشاركة في سفاري، ثم اختر «<b>إضافة إلى الشاشة الرئيسية</b>»، ثم «<b>إضافة</b>».": "Tap the Share button in Safari, then choose «<b>Add to Home Screen</b>», then «<b>Add</b>».",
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
