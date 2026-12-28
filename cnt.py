import json,os,bot,time
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
U={x["url"].rstrip("/") for x in json.load(open("flowers_ready.json"))}
S=[s for s in json.load(open("sources.json")) if s["url"].rstrip("/") in U]
def one(s):
    if "paslaugos" in s["url"]: time.sleep(3*S.index(s)%11)
    try: it=bot.collect(s)
    except Exception as e: return s,"ошибка "+str(e)[:80],[],[]
    if s["kind"]=="gallery": 
        sh=[]
        for x in it[:14]:
            if len(sh)<8: sh+=bot.fetch_photos(bot.load_page(x,s)[1],[p[2] for p in sh],limit=1)
        return s,f"работ {len(it)}",[],sh
    ps=[(i["title"][:40],i["link"],*(lambda r:(len(r[0]),len(r[1]),r[1]))(bot.load_page(i,s))) for i in it[:4]]
    sh=[]
    for p in ps[:3]: sh+=bot.fetch_photos(p[4],[q[2] for q in sh],limit=3)
    return s,f"статей {len(it)}",[p[:4] for p in ps],sh
with ThreadPoolExecutor(12) as p: R=list(p.map(one,S))
os.makedirs("preview",exist_ok=True);Q=[r for r in R if r[0]["kind"]=="site" or r[0]["name"] in("Cocktaildecor","Stellar Backdrops") or len(r[3])<4]
s=Image.new("RGB",(1520,len(Q)*160),"white");d=ImageDraw.Draw(s)
for j,r in enumerate(Q):
    d.text((4,j*160+1),r[0]["id"]+" "+r[0]["url"],fill="black",font_size=13)
    for i,q in enumerate(r[3][:8]): m=Image.open(BytesIO(q[1]));m.thumbnail((186,138));s.paste(m,(i*190,j*160+18))
s.save("preview/s.jpg",quality=80);open("preview/post.txt","w").write("ok")
print("CNT всего",len(S))
for r in R: print("CNT",r[0]["id"],r[0]["kind"],r[1],"фото",len(r[3]),r[2])
