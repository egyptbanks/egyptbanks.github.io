Naming audit state (4 Dec 2026, preview only, nothing published):
- Rule: title = bank official name; descriptor in `subtitle`. Map in scripts/naming_map.json, applied by `python3 scripts/naming.py` (run AFTER any generator script). EN pairs in scripts/en_naming.json (loaded by en_ui.py).
- Done: all banks en_check clean; 282 names mapped; ARAB +5 products (mk_arab_dec4.py).
- PDF check done for ADIB, UB, FAB (scripts/naming_audit_pdf.py; /tmp/pdfs may be gone: re-download). KFH PDF has no text layer: render pages with pdftoppm and read visually.
- Still to verify via real browser/pages: CIB (8 pages), NXT (6), QNB (21), SAIB (8), EGBANK, EGPOST (2), UB html, BM islamic/other pages, KFH pdf, ADIB sukuk names, FAB brand names (Advance/Prosper/Advantage) vs FAB site.
Phase3: browser-verified QNB(20 pages), CIB(5), SAIB(7), NXT(6) via cloud browser; EGBANK English-only. Applying scripts/naming_add3.py
