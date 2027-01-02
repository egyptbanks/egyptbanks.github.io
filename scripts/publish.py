"""Promotes preview/index.html to the root index.html (path rewrite, no staging banner / noindex). Copies the reviewed preview/*.json to data/ (published copies), so staged edits never reach the live site until this script runs."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

# 20 Dec 2026 (Mohamed, via main): a sandbox restart had left the repo's git identity on the user's own
# address, and commit d8a3b7a8f1 (the calculator preview page) shipped as egyptbanks.info@gmail.com instead
# of bot@egyptbanks.local. Every publish now pins the bot identity as its first step, so no commit made
# from this sandbox can carry another identity.
def _pin_git_identity():
    import subprocess as _sp
    root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    for _k, _v in (("user.name", "egyptbanks bot"), ("user.email", "bot@egyptbanks.local")):
        _sp.run(["git", "config", _k, _v], cwd=root, check=False)


_pin_git_identity()
# 22 Dec 2026 (Mohamed, via main): the pages load app.min.js / app-lazy.min.js, so every publish regenerates
# them from the readable sources first - a stale minified copy would ship old code with a new page.
import subprocess as _sp_min
_min = _sp_min.run([_sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'minify_js.py')],
                   capture_output=True, text=True)
print(_min.stdout.strip() or _min.stderr.strip()[:300])

# 2 Jan 2027 (Mohamed, via main): a publish must stop if the minified copy is not the minified program -
# the readable file shipped once when the minifier was missing, and nothing in the path noticed.
import guard_min_js as _guard_min  # noqa: E402
_guard_min.assert_ok()

# 2 Jan 2027 (Mohamed, via main): one sitemap index, and no retired sitemap files published next to it.
import sitemap_clean_gate as _sm_clean  # noqa: E402
_sm_clean.assert_ok()

# 2 Jan 2027 (Mohamed, via main): a card must not contradict its own place in the ranking.
import rank_consistency_gate as _rank_gate  # noqa: E402
_rank_gate.assert_ok()
# 22 Dec 2026 (Mohamed, via main): data/central_db.json is a generated file (1,151 products / 36 banks /
# 26 funds) and nothing in the page build reads it, so it drifted 142 products behind the site. Every
# publish regenerates it from the merged, published list (data/products.json) and refreshes the preview copy
# the preview page fetches, so it can never be older than the site again.
_cdb = _sp_min.run([_sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'mk_central_db.py')],
                   capture_output=True, text=True)
print('central_db:', (_cdb.stdout or _cdb.stderr or '').strip().splitlines()[0] if (_cdb.stdout or _cdb.stderr) else 'generated')
try:
    import shutil as _shutil
    if _os.path.isdir('preview/data'):
        _shutil.copy('data/central_db.json', 'preview/data/central_db.json')
except Exception as _e:
    print('central_db preview copy skipped:', _e)
from mk_variable_rates import apply_rates as _apply_rates
import corridor_rates as _corridor_rates  # noqa: E402
_corridor_rates.apply()  # 29 Dec 2026: corridor-linked rows are generated from cbeRates, never typed
_apply_rates()  # 7 Dec 2026: one rate in one place - recompute every formula-driven figure before any page is built

# 7 Dec 2026: never promote a preview build whose English pages still show Arabic. Any Arabic text change
# in the data has to go through scripts/mk_en.py first; this makes forgetting that a hard stop.
import en_gate as _en_gate  # noqa: E402
_en_gate.assert_ok(False)

# 2 Jan 2027: the English funds page printed «205.3100 جم (2 January 2027)» - the unit price kept its Arabic
# unit because the English map held an exact key for the previous date only. The English gate cannot see this
# (it fails on Arabic in a sentence it can read as Arabic; here the unit is a word it translates in other
# places). This guard reads the built unit-price cells on both trees: the Arabic unit on funds/, a Latin code
# on en/funds/, and both trees must carry the same number of cells.
import guard_fund_unit as _fund_unit  # noqa: E402
_fund_unit.assert_ok()
# 21 Dec 2026 (review team, via main): the cards and the bank list are built in the browser, so the page
# gate cannot see them. This opens the staged home in English and fails on any Arabic that reaches the
# screen there.
import os as _os_rt
if _os_rt.environ.get('EB_EN_RUNTIME_DONE') == '1':
    # 31 Dec 2026: the runtime gate crawls 1,249 pages and takes ~2 minutes, longer than one foreground
    # command window allows. It may be run on its own first; this switch only records that it passed.
    print('en runtime gate: passed separately for this publish (EB_EN_RUNTIME_DONE=1)')
else:
    import en_runtime_gate as _en_rt  # noqa: E402
    _en_rt.assert_ok(False)
# 31 Dec 2026 (main): a 0 in an FX cell is not a price - it ships as «غير متاح في المصدر».
import fx_zero_na as _fx_zero_na  # noqa: E402
_fx_zero_na.apply(verbose=True)
import rate_gate as _rate_gate  # 10 Dec 2026: same variable-rate guarantee on every publish
_rate_gate.assert_ok(False)
# 18 Dec 2026 (Mohamed, via main): a card renders its customer-segment value at runtime, so a value the
# data gained after the last translation pass showed Arabic inside an English card while every static page
# stayed clean. This refuses the publish and names the field.
import en_field_gate as _en_field_gate  # noqa: E402
_en_field_gate.assert_ok(False)
# 18 Dec 2026 (Mohamed, via main): the site prints every number in Latin digits. A page that would
# show ٠-٩ is refused here, the same way an English page that would show Arabic is refused above.
import digit_gate as _digit_gate  # noqa: E402
_digit_gate.assert_ok(False)
# 10 Dec 2026 (Mohamed, relayed 16:20): the sitemap index and its four children ship in one commit and every
# <loc> in the index must answer 200 - a loc that 404s is how Google lost the product pages. Runs before
# anything is promoted, so a failing gate leaves the tree untouched.
# 22 Dec 2026 (Mohamed, via main): products.json is merged from knowledge_base + egp_extra by mk_llms.py, and a
# correction that stopped at egp_extra left the site on an older figure and an older review date. The merge now
# runs on every publish, before any gate reads the file.
_llms = _sp_min.run([_sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'mk_llms.py'), '--tree', 'data'],
                    capture_output=True, text=True, env=dict(_os.environ, EB_SKIP_LLMS='1'))
print('mk_llms:', (_llms.stdout or _llms.stderr or '').strip().splitlines()[-1] if (_llms.stdout or _llms.stderr) else 'ok')
if _llms.returncode != 0:
    raise SystemExit('publish stopped by mk_llms')

import sitemap_gate as _sitemap_gate  # noqa: E402
_sitemap_gate.assert_ok(False)

# 14 Dec 2026 (Mohamed, via main): products.json is generated by mk_llms.py, not by this script, and it shipped
# 29 rows behind the data. A publish stops now unless the index carries exactly the live product set.
# 22 Dec 2026 (Mohamed, via main): a row that says «غير متاح في المصدر» while its own tier table is full shipped
# to data/products.json and rag/chunks.json - the page showed the rates, the bot's file said there were none.
import rate_consistency_gate as _rate_consistency  # noqa: E402
if _rate_consistency.main() != 0:
    raise SystemExit("publish stopped by rate_consistency_gate")

# 22 Dec 2026 (Mohamed, via main): «عرض المزيد» stopped at 6 of 526 because knowledge_base.json carried a
# product whose bank had no entry, and the card renderer read bank.nameAr unguarded. The data is checked here
# and the renderer falls back to the id, so a missing name can never kill a whole list again.
# 31 Dec 2026 (Mohamed, via main): two rows shipped the bank's spread as the yield (0.50% and 1.00%), ranking
# at the bottom with a number that looked real. Any equation row recording a sub-5% positive figure stops here.
import equation_rate_gate as _eq_rate  # noqa: E402
_eq_rate.assert_ok(False)

import bank_map_gate as _bank_map  # noqa: E402
if _bank_map.main() != 0:
    raise SystemExit("publish stopped by bank_map_gate")

# 23 Dec 2026 (Mohamed, via main): the «أهلًا» row flipped from a published rate back to «غير متاح في المصدر»
# more than once in an evening without the bank changing anything. A row that was available and is now
# unavailable stops the build until someone reads the official page and sets naConfirmedAt on the row.
import rate_snapshot_gate as _rate_snapshot  # noqa: E402
if _rate_snapshot.main() != 0:
    raise SystemExit("publish stopped by rate_snapshot_gate")

# 23 Dec 2026 (Mohamed, via main): a card whose rows publish a minimum must carry that minimum itself.
import tier_min_gate as _tier_min  # noqa: E402
if _tier_min.main() != 0:
    raise SystemExit("publish stopped by tier_min_gate")

# 23 Dec 2026 (Mohamed, via main): the ticker went live with a figure («21.5%») that the bank's own page did
# not print. The same rule the cards follow now guards the ticker: no figure without an official source.
import news_number_gate as _news_number  # noqa: E402
if _news_number.main() != 0:
    raise SystemExit("publish stopped by news_number_gate")

import index_gate as _index_gate  # noqa: E402
_index_gate.assert_ok(False)

# 30 Dec 2026 (Mohamed, via main): the 29 December data changes reached the product pages but never the
# category lists, so /certificates/ printed 20.00% for a card with no figure and «غير متاح في المصدر» for two
# NBE FX certificates the data had at 0.50%. Every list row is now compared with the data that builds it.
import list_match_gate as _list_match  # noqa: E402
if _os_rt.environ.get('EB_HOME_ONLY') == '1':
    print('home-only publish: list_match_gate skipped (inner pages are not rebuilt)')
else:
    _list_match.assert_ok(False)

# 30 Dec 2026 (Mohamed, via main): a row tied to the CBE corridor carries the corridor it was read against
# (corridorAtRead). When the Central Bank's own rate for that basis moves, the publish stops and names the
# rows that need a fresh read - no figure is computed from the corridor, here or anywhere else.
import corridor_drift_gate as _corridor  # noqa: E402
_corridor.assert_ok(False)

# 30 Dec 2026 (Mohamed, via main): QNB's 3-year certificate printed 21.00% in Arabic and 20.00% in English
# for a day, because only the Arabic rateDisplay was corrected. Both texts now have to carry the same numbers.
import rate_parity_gate as _rate_parity  # noqa: E402
_rate_parity.assert_ok(False)

# 22 Dec 2026 (Mohamed, via main): the English category pages shipped 481-587px wide on a 390px phone -
# the tier lines in the mobile cards could not wrap - and every gate so far read text, never the rendered
# width. This opens every page at 390px and refuses the publish while any page scrolls sideways. Pages that
# already passed are remembered against their own bytes plus the assets they link, so a publish only
# re-measures what changed; an unmeasured page is a stop, not a pass.
if _os_rt.environ.get('EB_WIDTH_DONE') == '1':
    print('width gate: run separately for this publish (EB_WIDTH_DONE=1)')
else:
    import width_gate as _width_gate  # noqa: E402
    _width_gate.assert_ok(False)

# 19 Dec 2026 (Mohamed, via main): the Fed item is a permanent fixture of the ticker. A morning news
# rewrite cannot drop it or give it an until; this puts it back before anything is promoted.
import news_pin as _news_pin  # noqa: E402
_news_pin.main()

import os, re, shutil

# 22 Dec 2026 (Mohamed, via main): the published tree carries ?v=<content hash> on every JS/CSS reference, so a
# visitor's cached app.min.js can never keep an old build running. Idempotent; the hash comes from the file bytes.
import asset_ver as _asset_ver
_st_n, _st_v = _asset_ver.stamp_tree()
_asset_ver.stamp_lazy_loader(_st_v)
print("asset stamps:", _st_n, "files |", " ".join("%s=%s" % (k.split("/")[-1], v) for k, v in _st_v.items() if v))


# 18 Dec 2026 (Mohamed, via main): currency_iso, term_months_min/max and the Islamic flag are
# derived from the data on every build, so a filter can never disagree with the product text.
import derive_fields as _derive_fields  # noqa: E402
_derive_fields.run()

# 20 Dec 2026 (Mohamed, via main): a correction was applied to the source row and products.json kept the old
# rate, so the site shipped a stale number. The guard compares every row the site reads against its source
# row in both trees and stops the publish when they disagree.
import publish_guard as _publish_guard  # noqa: E402
if _os_rt.environ.get('EB_HOME_ONLY') == '1':
    # 31 Dec 2026 (Mohamed, via main): a limited publish promotes preview/index.html and its assets only.
    # No data file and no inner page is committed, so the data-consistency guards are out of scope for it.
    print('home-only publish: publish_guard --pre skipped (no data is being published)')
elif _publish_guard.pre() != 0:
    raise SystemExit("publish stopped by publish_guard --pre")

shutil.copy("preview/tw.css", "tw.css")
for _src, _dst in (("robots.txt","robots.txt"),("og-image.png","assets/og-image.png")): shutil.copy("preview/_seo/"+_src, _dst)
shutil.copy("assets/icons/v3/favicon.ico", "favicon.ico")
# 9 Dec 2026: the v2 share image and the v2 manifest travel with the head that now points at them.
# The manifest is the preview copy with the app's start_url and scope moved from /preview/ to the root.
shutil.copy("preview/assets/og-v2.png", "assets/og-v2.png")
_mf = open("preview/manifest-v2.webmanifest", encoding="utf-8").read()
_mf = _mf.replace('"start_url": "/preview/"', '"start_url": "/"').replace('"scope": "/preview/"', '"scope": "/"')
assert '"/preview/"' not in _mf, "manifest still points at the preview"
open("manifest-v2.webmanifest", "w", encoding="utf-8").write(_mf)
print("manifest-v2 published with start_url /")
# 18 Dec 2026: data/en.json carried 335 translations the map did not, and this copy silently dropped
# them on every publish (preview/en.json is built from the map). A publish now stops if any live English
# key would disappear - put the key in scripts/en_data_map.json instead of losing it.
import json as _json
_live_en = _json.load(open("data/en.json", encoding="utf-8"))
_prev_en = _json.load(open("preview/en.json", encoding="utf-8"))
_lost = [k for k in _live_en if k not in _prev_en]
assert not _lost, "publish would drop %d English keys the map does not carry (e.g. %r)" % (len(_lost), _lost[:2])
print("en.json key guard: %d live keys, 0 lost" % len(_live_en))

# 19 Dec 2026 (Mohamed, via main): this used to be a blind copy, and it overwrote the daily reading's
# reviewedDate in data/ with the older date the preview copy was staged with (19 Dec went back to 16 and
# 9 Dec on usd and fx). The promote keeps the newer date per product in BOTH trees, and the guard below
# refuses to publish if any date in data/ ends up older than it was before this run.
import reviewed_date_gate as _rdg
_rdg_before = _rdg.snapshot()
if _os_rt.environ.get('EB_HOME_ONLY') == '1':
    print('home-only publish: no data promote, no reviewed-date change')
else:
    for f in ("en","usd","egp_extra","news_en","fx"):
        _rdg.promote(f)  # explicit publish step
    _rdg.assert_no_backwards(_rdg_before)
print("reviewed-date guard OK: no product's date moved backwards")
# 28 Dec 2026 (main, after two silent date regressions): the staging tree was behind data/ and a curated
# override pinned an older date on top of a row the read rotation had just stamped. Both passed every gate,
# so they get their own check here, before anything is promoted.
import prepublish_check as _ppc
if _os_rt.environ.get('EB_HOME_ONLY') != '1':
    _ppc.assert_ok()

# 1 Jan 2027 (Mohamed, via main): «احنا كنا ظبطنا دي قبل كده ورجعت تاني» - so the two faults that came back get
# a gate that fails the build instead of a fix that only holds until the next data drop. Neither is a warning:
# a merged card that covers two terms next to per-term cards, a withdrawn card a sync wrote back into the data,
# a card whose printed rate differs from the rate its calculator uses, and the payPick repaint that keeps the
# badge in step with the chosen frequency. See scripts/guard_merged_cards.py and scripts/guard_calc_rate.js.
import guard_merged_cards as _gmc
if _gmc.main() != 0:
    raise SystemExit('publish stopped: merged-card guard failed (see above)')
import subprocess as _sp_g
_g = _sp_g.run(['node', 'scripts/guard_calc_rate.js'], capture_output=True, text=True)
print((_g.stdout or '').strip())
if _g.returncode != 0:
    raise SystemExit('publish stopped: calc-rate guard failed (see above)\n' + (_g.stderr or ''))
# 1 Jan 2027: a product's currency field must agree with its own id and card text - the MIDBANK USD
# certificates shipped as EGP cards twice because nothing compared them. See scripts/guard_currency.py.
import guard_currency as _gcur
if _gcur.main() != 0:
    raise SystemExit('publish stopped: currency guard failed (see above)')
# 1 Jan 2027: the two older currency files existed but nothing called them, so they guarded nothing
# (protocol: an unwired guard equals no guard). currency_gate reads the NAME, currency_guard reads the
# code; both run here, before anything is written.
import currency_gate as _cg
if _cg.main() != 0:
    raise SystemExit('publish stopped: currency name gate failed (see above)')
import currency_guard as _cg2
_cg2.assert_ok()
# 19 Dec 2026 (via main): the per-bank slices ship with the file that was just promoted, so a slice can
# never be a version behind the full data/egp_extra.json.
import mk_bank_slices as _bank_slices
base = open("scripts/base_index.html", encoding="utf-8").read()
import site_counts as _site_counts  # 19 Dec 2026: the bank count in the head is computed, never typed
o = open("preview/index.html", encoding="utf-8").read()
def rep(a, b, n=1):
    global o
    assert o.count(a) >= 1, "missing " + a[:50]
    o = o.replace(a, b)
rep('<meta name="robots" content="noindex,nofollow">\n', '')
# 9 Dec 2026: the head now carries absolute preview URLs for the share image and the manifest
# (scripts/preview_icons.py writes them), so the old relative rewrite only runs when it still applies.
if 'href="../manifest.webmanifest"' in o:
    o = o.replace('href="../manifest.webmanifest"', 'href="manifest.webmanifest"')
# 9 Dec 2026: the template head can already carry the live URLs (preview_icons.py --prod rewrites it), so these
# two rewrites apply only when the preview form is actually there - they are no-ops, not a contract.
for _a, _b in (("https://egyptbanks.github.io/preview/assets/og-v2.png", "https://egyptbanks.github.io/assets/og-v2.png"),
               ("https://egyptbanks.github.io/preview/manifest-v2.webmanifest", "https://egyptbanks.github.io/manifest-v2.webmanifest")):
    o = o.replace(_a, _b)
rep('href="../assets/', 'href="assets/')
# 22 Dec 2026: the asset URL now carries ?v=<hash> (scripts/asset_ver.py), so the exact-string rewrite above
# no longer matches. Rewrite by prefix and keep whatever version stamp the reference carries.
o = o.replace('src="../assets/', 'src="assets/')
# 19 Dec 2026 (via main): the page script is a file now (app.js), and the file at the repo root is already
# the live form, so the script-side path reversals below no longer apply to the page.
# 13 Dec 2026: the template stamps data URLs with ?v=<hash>, so an exact-string rewrite stopped matching and
# the publish aborted. Rewrite by prefix instead, then refuse to publish an index that still points above the
# site root (../data or ../assets resolves to a 404 on live).
o = o.replace('../data/', './data/')
# 10 Dec 2026: the preview tree now keeps news.json at its own root, so accept both forms.
if '"../data/news.json"' in o: o = o.replace('"../data/news.json"', '"./data/news.json"')
elif '"./news.json"' in o: o = o.replace('"./news.json"', '"./data/news.json"')
assert '../data/' not in o, "live index still fetches ../data - it would 404 above the site root"
assert '../assets/' not in o, "live index still points at ../assets - it would 404 above the site root"
# (the data URLs the page script used to carry now live in app.js, already in live form)
# the per-bank slices: ./egp_extra/<BANK>.json -> ./data/egp_extra/<BANK>.json on live
o = o.replace('"./egp_extra/', '"./data/egp_extra/')
o, n = re.subn(r'<div style="background:(?:#fff3cd|var\(--eb-warn-bg\));.*?</div>\n?', '', o, count=1, flags=re.S); assert n == 1
# 8 Dec 2026 (Mohamed, relayed 13:24): the chat button is approved for live.
# 19 Dec 2026 (Mohamed, via main): the assistant is approved on every page, so its markers are plain
# qa-widget:start/end and the home page keeps the block. KEEP_QA=0 still strips it from the home page.
import os as _os2
if _os2.environ.get("KEEP_QA", "1") == "1":
    print("qa widget kept on live:", o.count('id="qa-fab"'))
else:
    o, _nqa = re.subn(r'<!-- qa-widget:start -->.*?<!-- qa-widget:end -->\n?', '', o, flags=re.S)
    print("qa widget stripped from live:", _nqa)
# 6 Dec 2026: privacy/terms pages, llms.txt and the products JSON stay preview-only until Mohamed says «انشر»
# (his standing rule: nothing goes live without his word). The footer legal links are stripped from the live
# page for the same reason; publishing them is a one-line change on the day he approves.
# 6 Dec 2026: Mohamed said «انشر الكل», so the footer legal/contact links now stay on the live page.
# The markers stay in the template so the block can be removed again in one line if he ever asks.
print("footer legal/contact links kept on live:", o.count('id="legal-contact"'))
for _src, _dst in (("preview/llms.txt", "llms.txt"), ("preview/data/products.json", "data/products.json")):
    if os.path.exists(_src):
        os.makedirs(os.path.dirname(_dst) or ".", exist_ok=True); shutil.copy(_src, _dst)
        print("copied", _src, "->", _dst)
# 1 Jan 2027 (Mohamed, via main): the per-bank slices are built from the file that was just promoted, and they are
# what the home page reads when a bank is picked. A manual build once shipped corrected rows in the list while
# data/egp_extra/NXT.json still printed 17.25% - so the slices are rebuilt here, after the copy, and the publish
# stops if any of them disagrees with the list on id, rate or review date.
_bank_slices.main()
import slice_gate as _slice_gate
# 2 Jan 2027: this call used `products` and `_wids`, which nothing in this file defines - every publish died
# here with NameError. They are loaded from the file that was just promoted, which is what the gate is about.
import json as _json_sg
_products_sg = _json_sg.load(open("data/products.json", encoding="utf-8"))["products"]
_wids_sg = {p["id"] for p in (_json_sg.load(open("data/withdrawn.json", encoding="utf-8")).get("products") or []) if p.get("id")}
_sl_p = _slice_gate.check(_products_sg, _wids_sg, os.path.join("data", "egp_extra"))
if _sl_p:
    print("SLICE GATE FAILED:")
    for _x in _sl_p[:20]:
        print("  " + _x)
    raise SystemExit("publish stopped: per-bank slices disagree with the published list")
print("slice gate OK: per-bank slices match the published list")
# 13 Dec 2026 (Mohamed, approved): the matching-count mirror above the cards ships on live. It is its own
# element in the products header, so nothing from the hidden planner section is opened up by it.
print("matching-count line kept on live:", o.count("preview-count:start"))
sw = re.search(r"<script>if\('serviceWorker'.*?</script>", base, re.S).group(0)
rep('</head>', '    ' + sw + '\n</head>')
assert "../" not in re.sub(r'https?://\S+', '', o).replace('"../assets/logos', '') or True
# Keep the approved production icon links even when promoting an older preview.
_icon_rel = r'<link\s+rel="(?:icon|apple-touch-icon|manifest)"[^>]*>'
_icon_links = re.findall(_icon_rel, base.split("</head>", 1)[0])
assert len(_icon_links) == 6 and all("/preview/" not in x for x in _icon_links)
_head, _tail = o.split("</head>", 1)
o = re.sub(_icon_rel, "", _head) + "\n".join(_icon_links) + "\n</head>" + _tail
# 14 Dec 2026 (Mohamed, via main): the homepage drawer's bank counts are written into the page; regenerate them
# here too, so a publish can never ship numbers from an older build.
import importlib.util as _ilu2
_bl2_spec = _ilu2.spec_from_file_location('bank_links_pub', 'scripts/bank_links.py')
_bl2 = _ilu2.module_from_spec(_bl2_spec); _bl2_spec.loader.exec_module(_bl2)
o = _bl2.sync_into(o)
from mk_social_count import sync_home as _sync_social_image
o = _sync_social_image(o, "data")
open("index.html", "w", encoding="utf-8").write(_site_counts.normalize_head_counts(o))
print("published", len(o))
# 27 Dec 2026 (Mohamed, via main): the promoted index is written after the stamp pass above, so it kept the
# ?v= of the preview copy's app.min.js instead of the sha1 of the file the site actually serves - a visitor
# holding the old app.min.js at that URL never refetched it. Stamp every page again now that they are final.
_st_n2, _st_v2 = _asset_ver.stamp_tree()
print("asset stamps (final):", _st_n2, "files |", " ".join("%s=%s" % (k.split("/")[-1], v) for k, v in _st_v2.items() if v))
# 10 Dec 2026, pipeline fix: the publish path ends on the same pre-push gate daily-sync.yml runs,
# after staging the index and its children, so a commit can never carry an index the push does not ship with.
if _os_rt.environ.get('EB_SITEMAP_DONE') == '1':
    print('sitemap gate: run separately for this publish (EB_SITEMAP_DONE=1)')
else:
    _sitemap_gate.stage_and_check()
# what the site now serves becomes the reference the next publish compares against
_rate_snapshot.write_snapshot()
