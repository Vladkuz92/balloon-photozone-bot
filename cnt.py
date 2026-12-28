import bot
assert bot.DRY_RUN
for name in ("Miss Globos","Tabatha","Art Ballon"):
    src=[s for s in bot._load("sources.json",[]) if s["name"]==name][0]
    lib={"items":{},"crawled":{}};bot.crawl([src],lib)
    if lib["items"]: break
print("CNT",name)

st={"posted":[],"slots":[],"photo_hashes":[]}
works=bot.gallery_set(list(lib["items"].values())[0],src,lib,st);print("CNT работ",len(works))
c,t,ph,used=bot.gallery_post(works,src,"idea",lib);print("CNT bad",c.get("bad"),[w["photo"] for w in c["works"]])
bot.publish(t,ph)
