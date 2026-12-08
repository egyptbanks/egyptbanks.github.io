"""Fills the static bank links block on the homepage template (SEO internal links). Run before build_preview.py."""
import json,re
kb=json.load(open("data/knowledge_base.json",encoding="utf-8")); ex=json.load(open("preview/egp_extra.json",encoding="utf-8"))
banks=dict(kb["banks"])
for b,v in ex.get("banks",{}).items(): banks.setdefault(b,{}).update(v)
ids=sorted({p["bankId"] for p in kb["products"]+ex["products"]})
links=" &nbsp;|&nbsp; ".join('<a href="banks/%s/" style="color:#262A30">%s</a>'%(b.lower(),banks[b]["nameAr"]) for b in ids)
s=open("scripts/base_index.html",encoding="utf-8").read()
s=re.sub(r'(<!--seo-links-start-->.*?<p style="line-height:2.2;font-size:.9rem">).*?(</p></details></nav><!--seo-links-end-->)',lambda m:m.group(1)+links+m.group(2),s,flags=re.S)
s=s.replace("@@BANKS@@",links)
open("scripts/base_index.html","w",encoding="utf-8").write(s); print(len(ids),"banks")
