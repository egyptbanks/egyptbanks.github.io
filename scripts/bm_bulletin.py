# Single source of truth for the Banque Misr price bulletin currently in use.
# 27 Dec 2026: the bank reissued the bulletin dated 23 December 2026 (it was 13 December when the pin was set).
# Every figure was re-read from that edition before the pin moved - see the weekly review of 27 Dec.
# Bump BOTH values when the bank reissues the bulletin, then run
# scripts/check_bm_bulletin.py: it fails the build while any BM row still cites
# an older edition than the numbers it carries.
BM_BULLETIN_DATE = "23 ديسمبر 2026"
BM_BULLETIN_LABEL = "نشرة أسعار العائد الرسمية لبنك مصر (23 ديسمبر 2026)"
BM_BULLETIN_URL = "https://www.banquemisr.com/-/media/Interest-rates/Interest-rates-AR.pdf"
