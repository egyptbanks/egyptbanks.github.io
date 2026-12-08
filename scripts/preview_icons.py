"""Points the preview tree at the v2 icon set, the preview manifest and the preview share image.
Run after mk_pages: live pages are built separately and are not touched."""
import os, re, glob

BASE = "https://egyptbanks.github.io"
SUB = [
    (r'(<link[^>]+rel="icon"[^>]+href=")[^"]*favicon-32\.png(")', r'\g<1>' + BASE + '/assets/icons/v2/icon-32.png' + r'\g<2>'),
    (r'(<link[^>]+rel="icon"[^>]+href=")[^"]*favicon-48\.png(")', r'\g<1>' + BASE + '/assets/icons/v2/icon-48.png' + r'\g<2>'),
    (r'(<link[^>]+rel="apple-touch-icon"[^>]+href=")[^"]*(")', r'\g<1>' + BASE + '/assets/icons/v2/apple-touch-icon.png' + r'\g<2>'),
    (r'(<link[^>]+rel="manifest"[^>]+href=")[^"]*(")', r'\g<1>' + BASE + '/preview/manifest-v2.webmanifest' + r'\g<2>'),
    (r'(<meta[^>]+property="og:image"[^>]+content=")[^"]*(")', r'\g<1>' + BASE + '/preview/assets/og-v2.png' + r'\g<2>'),
    (r'(<meta[^>]+name="twitter:image"[^>]+content=")[^"]*(")', r'\g<1>' + BASE + '/preview/assets/og-v2.png' + r'\g<2>'),
]

def run():
    n = 0
    for p in glob.glob("preview/**/*.html", recursive=True):
        s = open(p, encoding="utf-8").read()
        o = s
        for pat, rep in SUB:
            s = re.sub(pat, rep, s)
        if '<link rel="icon" type="image/x-icon"' not in s:
            s = s.replace("</head>", '<link rel="icon" type="image/x-icon" href="%s/assets/icons/v2/favicon.ico">\n</head>' % BASE, 1)
        if s != o:
            open(p, "w", encoding="utf-8").write(s); n += 1
    print("preview icon/meta rewrite:", n, "files")

if __name__ == "__main__":
    run()
