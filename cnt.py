import time,bot,core
assert bot.DRY_RUN
u="https://uamedia.ca/articles/aerodyzayn-u-kanadi-istoriya-myballoons-ca/"
src=[s for s in bot._load("sources.json",[]) if s["name"]=="MyBalloons"][0]
it={"link":u,"title":"Як звичайна кулька довела українку до Нью-Йоркського тижня моди?","text":"","date":"2026-11-02"}
t,urls=bot.load_page(it,src);p=bot.fetch_photos(urls,[],limit=bot.MAX_PHOTOS,tries=bot.MAX_PHOTOS+20)
im=[bot.small(x[1],480) for x in p];t0=time.time()
c=bot.ask_gemini(bot.write_prompt(it,src,t,"world",len(p)),"fit",images=im)
print("CNT годных",len(p),"КБ",sum(map(len,im))//1000,"сек",round(time.time()-t0),"fit",c.get("fit"),"выбрано",len(c["photos"]),c["photos"])
good=[p[n] for n in dict.fromkeys(c["photos"]) if 0<=n<len(p)]
bot.publish(bot.build_post(c,"world",[("x",u)]),good)
from PIL import Image,ImageDraw
from io import BytesIO
s=Image.new("RGB",(1400,(len(p)+6)//7*200),"white");d=ImageDraw.Draw(s)
for i,x in enumerate(p):
    m=Image.open(BytesIO(x[1]));m.thumbnail((190,175));X,Y=i%7*200,i//7*200;s.paste(m,(X,Y+18));d.text((X+2,Y+1),f"{i} {'ВЗЯТО' if i in c['photos'] else '-'}",fill="green" if i in c['photos'] else "red",font_size=14)
s.save("preview/all.jpg",quality=85)
