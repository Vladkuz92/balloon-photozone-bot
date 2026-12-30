import traceback
try: exec(open('dbg.py').read())
except Exception: print('CNT DBG',traceback.format_exc()[-300:])
import json,re,os,time,bot,core
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
rows=[l.strip().split("|",3) for l in open("big2.txt") if l.count("|")==3]
IDX=re.compile(r"/(works?|projects?|portfolio|cases?|case-studies|our-work|realisations|gallery|galleries|events|installations|achievements|weddings|exhibitions|selected-work)/?$",re.I)
def idxs(url):
    try: page=bot.get(url).text
    except Exception: return []
    h=(urlparse(url).hostname or "").replace("www.","")
    L=[urljoin(url,x) for x in re.findall(r'href=["\']([^"\'#?]+)',page)]
    return list(dict.fromkeys(x for x in L if h in (urlparse(x).hostname or "") and IDX.search(urlparse(x).path)))[:3]
def one(r):
    t,c,n,u=r;best=None;err=""
    for url in [u]+(idxs(u) if t=="S" else []):
        for kind in ("site","gallery") if t=="S" else ("site",):
            src=dict(id=n,name=n,country=c,country_name=c,section="trend" if t=="M" else "idea",kind=kind,url=url,world=True)
            try: items=bot.collect(src)
            except Exception as e: err=err or str(e)[:70];continue
            items=[i for i in items if core.normalize_link(i["link"])!=core.normalize_link(url)]
            shots=[];good=0;ex=[]
            if kind=="gallery":
                for it in items[:24]:
                    try: s=bot.fetch_photos(bot.load_page(it,src)[1],[p[2] for p in shots],limit=1,tries=2)
                    except Exception: s=[]
                    shots+=s
                    if len(shots)>=8: break
                score=len(shots)/2;good=len(shots)
            else:
                for it in sorted(items,key=lambda i:i["date"],reverse=True)[:5]:
                    try: s=bot.fetch_photos(bot.load_page(it,src)[1],[p[2] for p in shots],limit=6,tries=16)
                    except Exception: s=[]
                    if len(s)>=3: good+=1
                    shots+=s[:2];ex.append(it["title"][:45])
                score=good*2
            if score and (not best or score>best["score"]):
                best=dict(name=n,country=c,url=url,kind=kind,n=len(items),good=good,score=score,ex=ex,t=t,last=max([i["date"] for i in items] or [""]),shots=shots[:8])
    return r,best,err
with ThreadPoolExecutor(10) as p: R=list(p.map(one,rows))
os.makedirs("preview",exist_ok=True);ok=[b for _,b,_ in R if b]
for r,b,e in R:
    if not b: print("CNT НЕТ",r[2],e)
for k in range(0,len(ok),8):
    S=Image.new("RGB",(1520,1320),"white");d=ImageDraw.Draw(S)
    for j,b in enumerate(ok[k:k+8]):
        d.text((4,j*165+1),f"{k+j}. [{b['country']}] {b['name']} | {b['url'][:80]} | {b['kind']} n{b['n']} good{b['good']} {b['last']}".encode("latin1","replace").decode("latin1"),fill="black")
        for m,s in enumerate(b["shots"]):
            im=Image.open(BytesIO(s[1]));im.thumbnail((186,143));S.paste(im,(m*190,j*165+17))
    S.save(f"preview/s{k//8:02d}.jpg",quality=80)
for b in ok: del b["shots"]
json.dump(ok,open("preview/found.json","w"),ensure_ascii=False,indent=0);open("preview/post.txt","w").write("x")
print("CNT годных",len(ok),"из",len(rows))
