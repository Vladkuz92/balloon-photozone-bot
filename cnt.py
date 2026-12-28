import bot,os,shutil
assert bot.DRY_RUN
S=[s for s in bot._load("sources.json",[]) if s["kind"]=="pinterest"]
lib={"items":{},"crawled":{}}
R=bot.crawl(S,lib,ids=[s["id"] for s in S])
print("CNT профилей",len(S),"с пинами",sum(len(r[1])>=5 for r in R),"слабые",[(r[0]["name"],len(r[1]),r[2][:40]) for r in R if len(r[1])<5])
st={"posted":[],"slots":[],"photo_hashes":[]}
for n,i in enumerate(("pin-slepyninairina","pin-studiodekoracjibalonowych")):
    src=[s for s in S if s["id"]==i][0]
    works=bot.gallery_set([x for x in lib["items"].values() if x["src"]==i][0],src,lib,st);print("CNT работ",i,len(works))
    z=bot.gallery_post(works,src,"idea",lib)
    if not z: print("CNT нет");continue
    c,t,ph,used=z;print("CNT bad",c.get("bad"),[w["photo"] for w in c["works"]])
    bot.publish(t,ph)
    shutil.copytree("preview",f"pv{n}",dirs_exist_ok=True);shutil.rmtree("preview")
os.makedirs("preview",exist_ok=True)
for n in (0,1):
    if os.path.isdir(f"pv{n}"): shutil.move(f"pv{n}",f"preview/{n}")
open("preview/post.txt","w").write("ok")
