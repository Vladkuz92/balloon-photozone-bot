import json,bot
S={s["name"]:s for s in json.load(open("sources.json"))}
for n,u,t in (("Colossal",None,"round-and-round"),("Gemar USA News",None,"premium-balloon-murals")):
    s=S[n];it=[i for i in bot.collect(s) if t in i["link"]]
    if not it: print("CNT нет",n);continue
    it=it[0];text,urls=bot.load_page(it,s);v=bot.PAGE_VIDEOS[it["link"]];ph=bot.fetch_photos(urls,[],limit=6)
    c=bot.ask_gemini(bot.write_prompt(it,s,text,"news",len(ph),"",v),"fit",images=[bot.small(p[1]) for p in ph])
    print("CNT",n,[x[0] for x in v],"->",c.get("video"),c.get("fit"),c.get("headline"),"|",c.get("reason"))
    if c.get("headline"):
        k=c.get("video");print("CNT",repr(bot.build_post(c,"news",[(bot.source_label(s),it["link"])],v[k][1] if type(k) is int and 0<=k<len(v) else "")[0][:900]))
