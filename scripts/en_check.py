import json,re,sys
M=json.load(open('preview/en.json'))
banks=set(sys.argv[1:])
ex=json.load(open('preview/egp_extra.json'));us=json.load(open('preview/usd.json'))
miss=[]
def chk(s):
    if not isinstance(s,str) or not re.search('[\u0600-\u06FF]',s):return
    m=re.sub(r'\d[\d,\.]*','#',s.strip())
    if s.strip() not in M and m not in M and m not in miss: miss.append(m)
for p in ex['products']+us['products']:
    if p['bankId'] not in banks: continue
    for k in('name','rateTypeLabel','rateDisplay','duration','payout','minAmount','redemption','periodicFees','sourceLabel','sourceType'):chk(p.get(k))
    for n in p.get('notes',[]):chk(n)
    for t in p.get('tiers') or []:chk(t['label']);chk(t['rate'])
print(json.dumps(miss,ensure_ascii=False,indent=0))
