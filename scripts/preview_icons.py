"""Points the v2 icon set, the v2 manifest and the v2 share image at one tree.
Default: the preview tree. `--prod`: the published tree at the repo root, with the live paths.
Run after mk_pages (and after publish.py, which copies the share image and the root manifest)."""
import re, glob, sys

BASE = "https://egyptbanks.github.io"
PROD = "--prod" in sys.argv
MANIFEST = BASE + ("/manifest-v3.webmanifest" if PROD else "/preview/manifest-v2.webmanifest")
OG = BASE + ("/assets/og-v2.png" if PROD else "/preview/assets/og-v2.png")
SUB = [
    (r'(<link[^>]+rel="icon"[^>]+href=")[^"]*favicon-32\.png(")', r'\g<1>' + BASE + '/assets/icons/v3/icon-32.png' + r'\g<2>'),
    (r'(<link[^>]+rel="icon"[^>]+href=")[^"]*favicon-48\.png(")', r'\g<1>' + BASE + '/assets/icons/v3/icon-48.png' + r'\g<2>'),
    (r'(<link[^>]+rel="apple-touch-icon"[^>]+href=")[^"]*(")', r'\g<1>' + BASE + '/assets/icons/v3/apple-touch-icon.png' + r'\g<2>'),
    (r'(<link[^>]+rel="manifest"[^>]+href=")[^"]*(")', r'\g<1>' + MANIFEST + r'\g<2>'),
    (r'(<meta[^>]+property="og:image"[^>]+content=")[^"]*(")', r'\g<1>' + OG + r'\g<2>'),
    (r'(<meta[^>]+name="twitter:image"[^>]+content=")[^"]*(")', r'\g<1>' + OG + r'\g<2>'),
]

def pages():
    if not PROD:
        return [p for p in glob.glob("preview/**/*.html", recursive=True) if not p.startswith("preview/seal/")]
    out = []
    for p in glob.glob("**/*.html", recursive=True):
        if p.startswith(("preview/", "docs/", "backups/", ".git/")):
            continue
        out.append(p)
    return out

def run():
    n = 0
    for p in pages():
        s = open(p, encoding="utf-8").read()
        o = s
        s = s.replace(BASE + "/assets/icons/v2/", BASE + "/assets/icons/v3/")
        for pat, rep in SUB:
            s = re.sub(pat, rep, s)
        if '<link rel="icon" type="image/x-icon"' not in s:
            s = s.replace("</head>", '<link rel="icon" type="image/x-icon" href="%s/assets/icons/v3/favicon.ico">\n</head>' % BASE, 1)
        if s != o:
            open(p, "w", encoding="utf-8").write(s); n += 1
    print(("prod" if PROD else "preview") + " icon/meta rewrite:", n, "files")

if __name__ == "__main__":
    run()
