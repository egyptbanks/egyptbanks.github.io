import json,os,re,collections
REPO='/tmp/gh/repo'
prod=json.load(open(REPO+'/data/products.json',encoding='utf-8'))
live={p['id'] for p in prod['products']}
w=json.load(open(REPO+'/data/withdrawn.json',encoding='utf-8'))
rows=w['products']
banks=set()
for d in os.listdir(REPO+'/banks'):
    if os.path.isdir(REPO+'/banks/'+d): banks.add(d.lower())

def parse(u):
    if not u: return None,None
    parts=[x for x in u.strip('/').split('/') if x]
    if len(parts)==2 and parts[0]=='banks': return parts[1].lower(),None
    if len(parts)==3 and parts[0]=='banks': return parts[1].lower(),parts[2]
    return None,None

red={r['id']:r.get('redirectTo') for r in rows if r.get('redirectTo')}
state=collections.Counter()
changes=[]
for r in rows:
    u=r.get('redirectTo')
    if not u: continue
    bank,pid=parse(u)
    if bank is None:
        state['bad-format']+=1; continue
    if pid is None:
        state['bank-page' if bank in banks else 'bank-page-missing']+=1; continue
    if pid in live:
        state['live']+=1; continue
    # chain resolution
    seen={r['id']}; cur=pid; hops=[]
    while cur and cur not in live and cur in red and cur not in seen:
        seen.add(cur); hops.append(cur); b2,p2=parse(red[cur]); cur=p2; bank=b2 or bank
    if cur in live:
        new='/banks/%s/%s/'%(bank,cur)
        r['redirectTo']=new; state['chain-resolved']+=1
        changes.append((r['id'],u,new,'chain'))
    else:
        new='/banks/%s/'%r['bankId'].lower()
        if new.split('/')[2] not in banks: new='/banks/%s/'%bank if bank in banks else None
        if new is None: state['unfixable']+=1; continue
        r['redirectTo']=new; state['to-bank-page']+=1
        changes.append((r['id'],u,new,'dead-end'))
json.dump(w,open(REPO+'/data/withdrawn.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(dict(state))
print('changes',len(changes))
for c in changes[:8]: print(' ',c)
