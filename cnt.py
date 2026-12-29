import os,json,datetime as dt
os.environ["POST_STYLE"]="idea";os.environ["DRY_RUN"]="true"
import bot,core,shutil
S=[s for s in json.load(open("sources.json")) if s["active"]];lib=json.load(open("library.json"));st=json.load(open("posted.json"))
lib.setdefault("crawled",{})
bot.crawl(S,lib,ids=[s["id"] for s in S if s["section"] in("trend","news","event")])
by={s["id"]:s for s in S}
os.makedirs("preview",exist_ok=True);log=[]
ORD=os.environ.get("STY","video,news,trend,idea").split(",")
for n in ORD:
    pool=bot.candidates(n,by,lib,st);print("CNT",n,"материалов",len(pool))
    if n in("news","trend"):
        for it in pool: print("CNT   ",it["src"],it["date"],it["title"][:80])
    try: r=bot.make_post(n,by,lib,st)
    except Exception as e: print("CNT ошибка",n,str(e)[:200]);continue
    if not r: print("CNT нет поста",n);continue
    c,text,ph,used=r
    open(f"preview/{n}.txt","w").write(text[0]+"\n\n----РАЗБОР----\n"+text[1]+"\n\nФОТО "+str(len(ph)))
    for i,p in enumerate(ph[:12]): open(f"preview/{n}{i:02d}.jpg","wb").write(p[1])
    print("CNT пост",n,used[0][1]["name"],used[0][0]["link"],"фото",len(ph))
open("preview/post.txt","w").write("x")
