import bot,json,re,os
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from newsc import L
S=[]
for r in L.splitlines():
    s,c,cn,n,u=r.split("|");S.append(dict(id=re.sub(r"\W+","-",n.lower()).strip("-"),name=n,country=c,country_name=cn,section=s,kind="site",url=u,active=True,note=""))
json.dump(S,open("newsc.json","w"),ensure_ascii=False)
def one(s):
    try: bot.is_russian=lambda u,t="": False; it=bot.collect(s)
    except Exception as e: return s,[],[],str(e)[:90]
    ph=[];tx=[]
    for x in it[:6]:
        if len(ph)>=6: break
        try:
            t,u=bot.load_page(x,s);tx.append(len(t));ph+=bot.fetch_photos(u,[p[2] for p in ph],limit=2,tries=5)
        except Exception as e: tx.append(-1)
    return s,it,ph,tx
with ThreadPoolExecutor(8) as p: R=list(p.map(one,S))
os.makedirs("preview",exist_ok=True)
for k in range(0,len(R),9):
    im=Image.new("RGB",(1330,9*170),"white");d=ImageDraw.Draw(im)
    for i,(s,it,ph,tx) in enumerate(R[k:k+9]):
        d.text((4,i*170+2),f"{k+i} "+s["url"],fill="black")
        for j,p in enumerate(ph[:7]):
            q=Image.open(BytesIO(p[1]));q.thumbnail((186,150));im.paste(q,(j*190,i*170+16))
    im.save(f"preview/s{k//9}.jpg",quality=80)
for i,(s,it,ph,tx) in enumerate(R):
    print("CNT",i,s["name"],len(it),"фото",len(ph),tx,"| датированных",sum(bool(x["date"]) for x in it),max([x["date"] for x in it] or [""]))
    for x in it[:5]: print("CNT    ",x["date"],x["title"][:85])
open("preview/post.txt","w").write("x")
