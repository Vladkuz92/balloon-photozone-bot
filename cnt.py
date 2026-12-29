import os,json,bot
N=[s["id"] for s in json.load(open("youtube_ready.json"))]
S=[s for s in json.load(open("sources.json")) if s.get("active")];B={s["id"]:s for s in S}
lib,state=bot.load_library(),bot.load_state()
for s,it,e in bot.crawl(S,lib,N): print("CNT",s["name"],"видео",len(it),e,"с описанием от 300:",sum(len(i.get("text",""))>=300 for i in it))
os.makedirs("preview",exist_ok=True)
real=bot.candidates
def only(ids):
    def f(style,by,l,st): return bot.interleave([i for i in l["items"].values() if i["src"] in ids and len(i.get("text",""))>=300],40)
    return f
for n,ids in (("a",["custom-event-creations","noozay-decor"]),("b",["video-aulas-decoracao","fiva-story","wf-decor-flowers"])):
    bot.candidates=only(ids)
    try:
        r=bot.make_post("technique",B,lib,state)
        if not r: print("CNT",n,"нет поста");continue
        ch,text,ph,used=r
        open(f"preview/{n}.txt","w").write(str(text)+"\n\n"+json.dumps([u[0]["link"] for u in used])+"\nТЕКСТ ИСТОЧНИКА: "+used[0][0]["text"])
        for k,p in enumerate(ph): open(f"preview/{n}{k:02d}.jpg","wb").write(bot.small(p[1],700))
        print("CNT",n,used[0][1]["name"],"фото",len(ph),ch["headline"])
    except Exception as e: print("CNT",n,"ошибка",type(e).__name__,str(e)[:200])
open("preview/post.txt","w").write("ok")
