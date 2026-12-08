# Second pass: white, 3-digit greys, widget pos/neg and QA banner colours; plus tw.css border utilities.
import re
EXTRA = [('--eb-grey-850','#222222'), ('--eb-grey-750','#555555'), ('--eb-grey-650','#777777'),
         ('--eb-pos','#8DF0B0'), ('--eb-neg','#FFA3A3'),
         ('--eb-warn-bg','#FFF3CD'), ('--eb-warn-text','#6B4E00'), ('--eb-warn-border','#E0B84C'),
         ('--eb-edge-rgb','184 189 195')]
V2T = {v.lower(): n for n, v in EXTRA}
DECL = re.compile(r'([-a-zA-Z][-a-zA-Z0-9]*)\s*:\s*([^;{}<>"\'\\\n]*)')
HEX = re.compile(r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b')
BORDER = ('border', 'outline', 'column-rule', 'divide')

def fix(prop, val):
    def sub(m):
        h = m.group(0).lower()
        if h == '#fff': return 'var(--eb-white)'
        if h == '#eee': return 'var(--eb-border)' if prop.startswith(BORDER) else m.group(0)
        if h in V2T: return f'var({V2T[h]})'
        return m.group(0)
    return HEX.sub(sub, val)

def pass_file(path):
    s = open(path, encoding='utf-8').read()
    out, last, n = [], 0, 0
    for m in DECL.finditer(s):
        prop, val = m.group(1).lower(), m.group(2)
        if '#' not in val: continue
        new = fix(prop, val)
        if new == val: continue
        a, b = m.span(2)
        out.append(s[last:a]); out.append(new); last = b; n += 1
    out.append(s[last:])
    s = ''.join(out)
    # extend the :root block with the extra tokens (append before the closing brace of the marker block)
    marker = '/* colour tokens.'
    if marker in s and '--eb-warn-bg' not in s:
        add = ''.join(f'{k}:{v};' for k, v in EXTRA)
        i = s.index(marker)
        j = s.index('}', i)
        s = s[:j] + add + s[j:]
    open(path, 'w', encoding='utf-8').write(s)
    print(f'{path}: +{n} declarations, hex left={len(HEX.findall(s))}')

for f in ['scripts/base_index.html', 'scripts/mk_pages.py', 'scripts/build_preview.py']:
    pass_file(f)

# tw.css: border utilities read the border token triplet (keeps Tailwind's opacity mechanism)
p = 'preview/tw.css'
s = open(p, encoding='utf-8').read()
subs = [
 ('border-color:rgb(229 231 235/var(--tw-border-opacity,1))', 'border-color:rgb(var(--eb-border-rgb)/var(--tw-border-opacity,1))'),
 ('border-color:rgb(209 213 219/var(--tw-border-opacity,1))', 'border-color:rgb(var(--eb-border-rgb)/var(--tw-border-opacity,1))'),
 ('border-color:rgb(243 244 246/var(--tw-border-opacity,1))', 'border-color:rgb(var(--eb-border-rgb)/var(--tw-border-opacity,1))'),
 ('border-color:rgba(229,231,235,.6)', 'border-color:rgb(var(--eb-border-rgb)/.6)'),
 ('border-color:rgba(229,231,235,.8)', 'border-color:rgb(var(--eb-border-rgb)/.8)'),
 ('border-color:rgb(184 189 195/var(--tw-border-opacity,1))', 'border-color:rgb(var(--eb-edge-rgb)/var(--tw-border-opacity,1))'),
 ('border-color:rgba(184,189,195,.3)', 'border-color:rgb(var(--eb-edge-rgb)/.3)'),
 ('border-color:rgba(184,189,195,.4)', 'border-color:rgb(var(--eb-edge-rgb)/.4)'),
 ('border-color:rgba(184,189,195,.6)', 'border-color:rgb(var(--eb-edge-rgb)/.6)'),
]
n = 0
for a, b in subs:
    n += s.count(a)
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print(f'{p}: {n} border utilities now read tokens')
