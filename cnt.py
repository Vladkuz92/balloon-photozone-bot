import re,bot,os,json,requests
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
V="""scdFeqklMrk UQgibWSbt8Y POaCc-30Kog kSts_z7rFoI hk9P3vWJu_k QXKao-KXa7M hhAfAHwb5mg ZwM_lsFTELg cEXnfTSvbgg LOtp7N8bbzs 5TS5aGzopZM wD6pp_9F88s MgOp9FLug3Q oMkKljaAUIE yY-dQXGCBnM ksSSOd13o9w Xi9tKAIe-Y4 J4SCxtdEOX8 UdA0wZHWpxY mPb5DtANCr8 MhttBknG4aw fFvLqKZQNYI I5xRHMwMnvg _t-vC5qASxU CgS_CgLPJX0 BXhX5TGaiCE qFxK6mgdWEs GpSQEEOMKpc uBix-gBNh94 YbT4dXhFvaE EFadU7d3C8k ziAAXOzw61w jsqCWgLAldU Brcvo_w77OI 091BCv0uKYQ TsnJkucU4Qk 6k9jx1yNojM XKEqtkXhKpA pSzf3gXlVmI nQNA6HxzWfA iC8gszKYLio g0EU3Lvlrwo oMN4b_JWBvs ehhdzFubMDY cb8s1a3QzDA 9Hfm8t3Isxo FsFUr3aP0zg mGyOxs6FNyw h6BOZEggQVc 527CtwCzQaY h4hwWbo42Yk ObdIdS52zw8 1VgAyQBfsxg ssFP481je1U 3tqch1Sq8Ho 6wLqkRizUvQ 26yepOlVedU 2HsUKEr0lzs IrTLw5sEV6s 7reenYV3TQY rkjvfLLpkv0 3j88PNOF4XM HYj637inhQI yGkXf_prE-Q x-jNKoui5_8 d1ASTkhhUjc Ro0FQtY7aUI _rmiUA8O9GE""".split()
U=[f"https://www.youtube.com/watch?v={v}" for v in V]+["https://www.youtube.com/"+x for x in ("@yumi_market","@Baloncuabla","channel/UCqH4rHC66WZhEk8opzXY4iw","@SempertexVideo","@BashBesties","playlist?list=PL94N0c-eBJondfhhIwUej0Oykb0XsRjkX","@qualatex")]
def ch(u):
    try:
        t=requests.get(u,headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
        m=re.search(r'"(?:externalId|externalChannelId|channelId)":"(UC[\w-]{22})"',t);return u,m.group(1) if m else "",len(t)
    except Exception as e: return u,"",str(e)[:60]
with ThreadPoolExecutor(6) as p: C=list(p.map(ch,U))
for c in C:
    if not c[1]: print("CNT нет канала",c)
HAVE=set()
for x in json.load(open("sources.json")):
    if x["kind"]=="youtube": HAVE.add(ch(x["url"])[1])
ids=[i for i in dict.fromkeys(c[1] for c in C if c[1]) if i not in HAVE]
BW=re.compile("balloon|globo|bal[aã]o|bal[oõ]es|balon|ballon|palloncin|кул|шар|풍선|バルーン|arco|garland|arch",re.I)
import feedparser
def one(i):
    o=dict(id=i,s=[])
    try:
        r=bot.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={i}");f=feedparser.parse(r.content);o["name"]=f.feed.get("title","");it=bot.feed_items(r.content)
        o["n"]=len(it);o["last"]=it[0]["date"] if it else "";o["long"]=sum(len(x["text"])>=300 for x in it)
        o["b"]=sum(bool(BW.search(x["title"])) for x in it);o["covers"]=0
        o["t"]=[(("S " if "/shorts/" in x["link"] else "")+x["title"][:60],len(x["text"])) for x in it]
        for x in sorted(it,key=lambda x:(not BW.search(x["title"]),len(x["text"])<300)):
            if len(o["s"])>=7: break
            q=bot.fetch_photos(bot.load_page(x,{"kind":"youtube"})[1],[z[2] for z in o["s"]],limit=1);o["s"]+=q
        try:
            a=requests.get(f"https://www.youtube.com/channel/{i}/about",headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
            m=re.search(r'"country":"([^"]+)"',a);o["c"]=m.group(1) if m else "?"
        except Exception: o["c"]="?"
    except Exception as e: o["err"]=str(e)[:80]
    return o
with ThreadPoolExecutor(6) as p: R=list(p.map(one,ids))
os.makedirs("preview",exist_ok=True)
for k in range(0,len(R),9):
    s=Image.new("RGB",(1330,9*160),"white");d=ImageDraw.Draw(s)
    for j,o in enumerate(R[k:k+9]):
        d.text((4,j*160+1),f"{k+j} {o.get('name','?')} {o.get('c','')} last {o.get('last')} long {o.get('long')}/{o.get('n')}".encode("ascii","replace").decode(),fill="black",font_size=13)
        for i,q in enumerate(o["s"]): m=Image.open(BytesIO(q[1]));m.thumbnail((186,138));s.paste(m,(i*190,j*160+18))
    s.save(f"preview/s{k//9}.jpg",quality=78)
json.dump([{k:v for k,v in o.items() if k!="s"} for o in R],open("preview/ch.json","w"),ensure_ascii=False)
open("preview/post.txt","w").write("ok");print("CNT каналов",len(R))
for i,o in enumerate(R): print("CNT",i,o.get("name"),"| про шары",o.get("b"),"|",o.get("c"),"|",o.get("last"),"длинных",o.get("long"),"/",o.get("n"),o.get("err",""),o.get("t",[])[:5])
