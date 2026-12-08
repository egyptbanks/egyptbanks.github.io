# Colour-token sweep: replaces colour literals in the CSS of the page templates with CSS variables.
# Values are preserved exactly, except neutral structural borders (-> --eb-border #E2E8F0).
import re

TOKENS = [
 ('--eb-ink',        '#262A30'), ('--eb-ink-deep',   '#1C2026'), ('--eb-ink-dark',  '#15181B'),
 ('--eb-ink-900',    '#111827'), ('--eb-ink-800',    '#1F2937'), ('--eb-ink-750',   '#23282E'),
 ('--eb-ink-700',    '#303640'),
 ('--eb-grey-600',   '#4B5563'), ('--eb-grey-500',   '#5F656E'), ('--eb-grey-400',  '#9CA3AF'),
 ('--eb-grey-450',   '#9A8F84'), ('--eb-grey-350',   '#7A6F66'), ('--eb-grey-300',  '#6B6B6B'),
 ('--eb-brown',      '#4A3A30'),
 ('--eb-bg',         '#FAFAFA'), ('--eb-bg-2',       '#F9FAFB'), ('--eb-bg-3',      '#F8F9FA'),
 ('--eb-bg-4',       '#F3F4F6'),
 ('--eb-cream',      '#F1EDE7'), ('--eb-cream-2',    '#EAE4DB'), ('--eb-cream-3',   '#F0EBE2'),
 ('--eb-cream-4',    '#F2EEE6'), ('--eb-cream-5',    '#F6F2EC'), ('--eb-cream-6',   '#F4F1EC'),
 ('--eb-cream-7',    '#F1EDE5'), ('--eb-cream-8',    '#E9E4DA'), ('--eb-cream-9',   '#E8E2D8'),
 ('--eb-cream-10',   '#EAE6E0'), ('--eb-cream-11',   '#ECEEF0'),
 ('--eb-white',      '#FFFFFF'),
 ('--eb-gold',       '#C59B27'), ('--eb-gold-hi',    '#E6C25A'), ('--eb-gold-lo',   '#8A6A1F'),
 ('--eb-gold-2',     '#D4A73A'), ('--eb-gold-3',     '#E7D2A0'), ('--eb-gold-4',    '#DCC47E'),
 ('--eb-gold-5',     '#F6E3A1'), ('--eb-gold-6',     '#9A7A15'), ('--eb-gold-7',    '#B8941F'),
 ('--eb-gold-8',     '#7A6420'), ('--eb-gold-9',     '#8A6A12'), ('--eb-gold-10',   '#F0C36D'),
 ('--eb-edge',       '#B8BDC3'),
 ('--eb-border',     '#E2E8F0'),
]
VALUE2TOK = {}
for n, v in TOKENS:
    VALUE2TOK.setdefault(v.lower(), n)

BORDER_MOVE = {'#d9d3c9', '#e4ded4', '#dcd6cc', '#d8d8d8', '#e5e7eb', '#d1d5db', '#f3f4f6', '#bcc2cc'}
BORDER_PROPS = ('border', 'outline', 'column-rule', 'divide')

ROOT = (":root{"
        + "".join(f"{n}:{v};" for n, v in TOKENS)
        + "--eb-border-rgb:226 232 240}"
        + "/* colour tokens. Values are the live palette; only --eb-border changed to #E2E8F0. */")

DECL = re.compile(r'([-a-zA-Z][-a-zA-Z0-9]*)\s*:\s*([^;{}<>"\'\\\n]*)')
HEX = re.compile(r'#[0-9A-Fa-f]{6}\b')

def fix_value(prop, val):
    def sub(m):
        h = m.group(0).lower()
        if prop.startswith(BORDER_PROPS) and h in BORDER_MOVE:
            return 'var(--eb-border)'
        tok = VALUE2TOK.get(h)
        return f'var({tok})' if tok else m.group(0)
    return HEX.sub(sub, val)

def transform(text):
    out, last, n = [], 0, 0
    for m in DECL.finditer(text):
        prop, val = m.group(1).lower(), m.group(2)
        if '#' not in val:
            continue
        new = fix_value(prop, val)
        if new == val:
            continue
        start, end = m.span(2)
        out.append(text[last:start]); out.append(new); last = end; n += 1
    out.append(text[last:])
    return ''.join(out), n

def run(path, root_anchor=None):
    s = open(path, encoding='utf-8').read()
    s, n = transform(s)
    if root_anchor:
        assert root_anchor in s, (path, root_anchor)
        s = s.replace(root_anchor, root_anchor + ROOT, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print(f"{path}: declarations changed={n}, hex left={len(HEX.findall(s))}")
    return n

if __name__ == '__main__':
    t = 0
    t += run('scripts/base_index.html', root_anchor='<style>')
    t += run('scripts/mk_pages.py', root_anchor='CSS = ("')
    t += run('scripts/build_preview.py')
    print('total declarations changed:', t)
