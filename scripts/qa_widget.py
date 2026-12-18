# -*- coding: utf-8 -*-
"""The «اسأل الموقع» widget block: one source for every page of the site.

19 Dec 2026 (Mohamed, via main): he approved showing the assistant on every page, with the «تجريبي»
badge kept. The markup lives in scripts/qa_widget.html so mk_pages' shell (every bank, product and
landing page) and scripts/add_qa_widget.py (the backfill over the pages already built) emit the same
bytes; scripts/base_index.html carries a generated copy between its qa-widget markers.

Arabic is the source. An English page gets the same block with the interface strings passed through the
pages' own translator, and a missing key raises here instead of shipping Arabic inside an English page
(en_gate would stop the publish anyway; this fails earlier and names the string).
"""
import os
import re
import html

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK_FILE = os.path.join(HERE, "qa_widget.html")
MARK_START = "<!-- qa-widget:start -->"
MARK_END = "<!-- qa-widget:end -->"

# The interface strings, longest first so a shorter one never eats part of a longer one.
STRINGS = [
    "الأرقام من بيانات الموقع الرسمية فقط. أي بيان غير متاح لدينا يُذكر بعبارة «غير متاح في المصدر».",
    "مساعد الموقع — من بيانات الموقع الرسمية فقط",
    "مرحباً بك. يمكنك السؤال عن أي وعاء من بيانات الموقع.",
    "مثال: أعلى عائد شهادة 3 سنوات",
    "مساعد الموقع",
    "اسأل الموقع",
    "إرسال",
    "إغلاق",
    "تجريبي",
]

AR = re.compile(r"[\u0600-\u06FF]")


def body():
    return open(BLOCK_FILE, encoding="utf-8").read().rstrip("\n")


def block(lang, tr=None):
    """The widget block for one language, markers included. `tr` is mk_pages.tr."""
    b = body()
    if lang == "en":
        if tr is None:
            raise RuntimeError("qa_widget.block('en') needs the pages' translator")
        for s in sorted(STRINGS, key=len, reverse=True):
            en = html.escape(tr(s), quote=True)
            if not en or AR.search(en) or en == s:
                raise RuntimeError("qa widget: no English key for %r (got %r) - add it to scripts/en_ui.py" % (s, en))
            b = b.replace(s, en)
        left = AR.search(b)
        if left:
            raise RuntimeError("qa widget: Arabic left in the English block near %r" % b[max(0, left.start() - 60):left.start() + 60])
    return MARK_START + "\n" + b + "\n" + MARK_END
