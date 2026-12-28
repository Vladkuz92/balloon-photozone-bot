import os,json,bot,core,traceback
IDS="preston-bailey mindy-weiss david-stark colin-cowie david-tutera jove-meyer rafanelli-events the-lane".split()
S=[s for s in json.load(open("sources.json")) if s.get("active")];B={s["id"]:s for s in S}
lib,state=bot.load_library(),bot.load_state()
for s,it,e in bot.crawl(S,lib,IDS): print("CNT",s["name"],len(it),e,[i["title"][:25] for i in it[:4]])
os.makedirs("preview",exist_ok=True);log=[]
real=bot.candidates
def only(ids):
    def f(style,by,l,st): return bot.interleave([i for i in l["items"].values() if i["src"] in ids and not bot.already_posted("" if i.get("img") else i["title"],i["link"],st)],40)
    return f
T=[("b",["david-tutera","rafanelli-events","colin-cowie","david-stark"],"idea"),("c",["the-lane"],"idea")]
for n,ids,style in T:
    bot.candidates=only(ids)
    if n=='c': lib['items']={k:v for k,v in lib['items'].items() if 'istanbul' in k or 'florence' in k}
    try:
        r=bot.make_post(style,B,lib,state)
        if not r: print("CNT",n,"нет поста");continue
        ch,text,ph,used=r
        open(f"preview/{n}.txt","w").write(str(text)+"\n\n"+json.dumps([u[0]["link"] for u in used]))
        for k,p in enumerate(ph): open(f"preview/{n}{k:02d}.jpg","wb").write(bot.small(p[1],700))
        print("CNT",n,used[0][1]["name"],"фото",len(ph),ch["headline"])
    except Exception as e: print("CNT",n,"ошибка",type(e).__name__,str(e)[:200])
open("preview/post.txt","w").write("ok")
