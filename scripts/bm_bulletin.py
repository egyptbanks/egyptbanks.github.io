# Single source of truth for the Banque Misr price bulletin currently in use.
# Bump BOTH values when the bank reissues the bulletin, then run
# scripts/check_bm_bulletin.py: it fails the build while any BM row still cites
# an older edition than the numbers it carries.
BM_BULLETIN_DATE = "13 ديسمبر 2026"
BM_BULLETIN_LABEL = "نشرة أسعار العائد الرسمية لبنك مصر (13 ديسمبر 2026)"
BM_BULLETIN_URL = "https://www.banquemisr.com/-/media/Interest-rates/Interest-rates-AR.pdf"
