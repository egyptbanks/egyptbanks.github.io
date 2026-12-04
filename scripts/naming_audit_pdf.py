import json,re,hashlib,html,sys
rows=json.load(open('/tmp/allrows.json',encoding='utf-8'))
M=json.load(open('/tmp/gh/repo/scripts/naming_map.json',encoding='utf-8'))
def tok(t):
    t=re.sub(r'[\u064B-\u0652\u0640\u200e\u200f\u202a-\u202e]','',t).replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي')
    t=re.sub(r'\(.*?\)','',t); t=re.sub(r'[^\w\u0600-\u06FF ]',' ',t)
    return [''.join(sorted(w)) for w in t.split() if w]
cache={}
def lines(u):
    h=hashlib.md5(u.encode()).hexdigest()[:12]
    try: t=open(f'/tmp/pdfs/{h}.txt',encoding='utf-8',errors='ignore').read()
    except: return None
    if u in cache: return cache[u]
    L=[]
    for x in t.split('\n'):
        x=re.sub(r'\s{3,}','  ',x.strip())
        for seg in re.split(r'\s{2,}',x):
            if len(seg)>=4 and re.search(r'[\u0600-\u06FF]',seg): L.append(seg)
    cache[u]=L; return L
out={'EXACT':[], 'DIFF':[], 'NOMATCH':[], 'NOPDF':[]}
for b,i,n,u in rows:
    if b not in sys.argv[1:]: continue
    L=lines(u)
    name=M.get(i,{}).get('name',n)
    if L is None: out['NOPDF'].append((b,i,name)); continue
    ct=set(tok(name))
    best=(0,'')
    for x in L:
        xt=set(tok(x))
        if not xt: continue
        s=len(ct&xt)/len(ct|xt)
        if s>best[0]: best=(s,x)
        if ct and ct<=xt and len(xt)<=len(ct)+1: best=(1.0,x); break
    k='EXACT' if best[0]>=0.99 else 'DIFF' if best[0]>=0.5 else 'NOMATCH'
    out[k].append((b,i,name,best[1][:70],round(best[0],2)))
for k,v in out.items():
    print('##',k,len(v))
    for r in v: print(*r,sep=' | ')
