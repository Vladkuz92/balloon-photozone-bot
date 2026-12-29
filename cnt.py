import json,os,bot
S=[s for s in json.load(open("sources.json")) if s.get("active")];B={s["id"]:s for s in S}
os.makedirs("preview",exist_ok=True)
for n,i,v in (("a","noozay-decor","uSdTMQCebng"),("b","video-aulas-decoracao","d1-O4RKC8fc")):
    try:
        it=next(x for x in bot.collect(B[i]) if v in x["link"]);t,u=bot.load_page(it,B[i]);p=bot.fetch_photos(u,[])
        ch=bot.ask_gemini(bot.write_prompt(it,B[i],t,"technique",len(p)),"fit",images=[bot.small(q[1]) for q in p])
        print("CNT",n,ch.get("fit"),ch.get("reason"));open(f"preview/{n}.txt","w").write("\n\n".join(bot.build_post(ch,"technique",[(bot.source_label(B[i]),it["link"])])))
        open(f"preview/{n}00.jpg","wb").write(bot.small(p[0][1],900))
    except Exception as e: print("CNT",n,"ошибка",type(e).__name__,str(e)[:200])
open("preview/post.txt","w").write("ok")
