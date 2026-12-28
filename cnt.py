import re,json,os,bot
from urllib.parse import urlparse,unquote
from concurrent.futures import ThreadPoolExecutor
src=json.load(open("allsites.json"))
BAD={"pin","pinterest","search","ideas","explore","about","_","business","login","categories","source","today","video","settings","js","v3","widgets","password","topics","news_hub","resource"}
RX=re.compile(r"(?:https?:)?(?:\\?/){2}(?:[a-z]{2,3}\.)?pinterest\.(?:com?(?:\.[a-z]{2})?|[a-z]{2})\\?/([A-Za-z0-9_%.\-]+)(?:\\?/([A-Za-z0-9_%\-]+))?",re.I)
def one(r):
    c,name,u=r;out={}
    root=f"{urlparse(u).scheme}://{urlparse(u).netloc}/"
    for x in dict.fromkeys([u,root]):
        try: t=bot.get(x,18).text
        except Exception: continue
        for a,b in RX.findall(t):
            a=unquote(a)
            if a.lower() not in BAD and len(a)>2: out[a.lower()]=a
    return [(c,name,v) for v in out.values()]
with ThreadPoolExecutor(30) as p: R=[z for x in p.map(one,src) for z in x]
print("CNT сайтов",len(src),"профилей",len({z[2].lower() for z in R}))
for z in R: print("CNT P|"+"|".join(z))
