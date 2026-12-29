import re,bot,os,json,requests
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
V="""UxdRpha-AJI SUPD2qVANgI vsptvTHHLuc 6oyqy9uhgw8 NzAGKJKBvSg Xz6llyIdhyc CkRQVNNRGTY vO-I29ueT8o UlL8X7YQOPw KZXDlZDzwSU _xTx_5_reDw ypYRpe-_4qs j-vbEB0DdjQ 6QYyBC6dYzg 2zBCV6NMJEc _tls2RKybQE H108pqABHVs LRPCtvNZBQU YhzHwPUbL2s ooFfuPlR850 DDiw2NeANvM s_qzxNFh78k AnTyZTojxCY itUrvftLdag J9B5s1j4DHQ 0rIFFVZdQu8 USlpmwtvCiM COKF9nRTzDM 5OHRaTWwbJ8 BL_IS6oEqss uY1dSjC7MPo Z9Y4CkQ8iXw a05UsNmS3BU ik8LdMy4lu0 mHXvaKGiMBY 3NOrKO26prY Kx3tIc6sxcw Dc4uu7GYNJE _463zez-cCE Vx_JiJgb9HU OiH6rif6OLA HI2fgdStgd4 zCTHNkUbSRk bJob5LPvXh8 Fyo_LHtTsRw nEG3vd7Luc0 5aBk_4sdeY8 fUvHCJpIYMA JuZJcZXEFKw E3-w-wfVam4 FBZcsW1btcc eFNsU49ycIc""".split()
U=[f"https://www.youtube.com/watch?v={v}" for v in V]+["https://www.youtube.com/@BashBesties"]
def ch(u):
    try:
        t=requests.get(u,headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
        m=re.search(r'"(?:externalId|externalChannelId|channelId)":"(UC[\w-]{22})"',t);return u,m.group(1) if m else "",len(t)
    except Exception as e: return u,"",str(e)[:60]
with ThreadPoolExecutor(6) as p: C=list(p.map(ch,U))
for c in C:
    if not c[1]: print("CNT нет канала",c)
HAVE=set(["UCnzCe1mc44iUsmvHbkrhR4g", "UCaKVviH79k2X_caij_6yUew", "UCn59K_K5dym6eHDBNFIxafw", "UCFBbckHYDY_F17nEeK6zKVw", "UC9KeAIXquKHZ2y2Wyenulgw", "UC0s5xTa-V4_fOYHtmgMlDAA", "UCXWIyXpRf4bAq-3fFzMCQPA", "UCZaWBd6VqKj_mRLNBdllxpQ", "UC5IW8Ara-vEGuaupcAj7-7w", "UCOOISv2NsoDaQQNMN8pEZdA", "UCu2txLVCYP14NhJcRq57WEQ", "UC3jjMI9XwpP7yU4pvhdwHZg", "UCuzMQPlA7CriUHypXddcLlA", "UCEZ9eKo65k9z1X8rI3ufLBQ", "UCMyjyTXqClhnxEQ2jW61iFw", "UCNPj3yj_2bgLwsFQp5J-k2w", "UCSZtSAptH6MjAn88QPaB8-Q", "UCwcpaqYaOohrp9hTX5tqMhw", "UC7eg27xCaEMFYQF1tXqy50g", "UCNkIuavfBBro5W4imW-FFbg", "UCprGlC3bmw2PwORsTmKuqmg", "UC2SM_-Qo5A16DPCIaiQEwig", "UC1YLfCZlstM5Hp95siGbrTw", "UCNVPHeBs0Gnmpkqs66dWOwQ", "UC3BxVTKWKr84j0sZ8HXlIWA", "UCDL3Iqh7jKEbMyv1XwJaHJg", "UCWjU1Gt5aPfwU_RYe7g9h6g", "UCDBwKuwUOkuh1drLcHExY8g", "UCPCKznwUDbNzcrqpeYKwo7A", "UCBa63sMeS0-9PnHRzeKY6RQ", "UCS8zdLYoCdEfSrvAIQp7SVg", "UCPjkbYJfHks9R5kM4-bFYNw", "UCvOz-Vn6Y4LPNZqydWkhf1w", "UC-6sZTL1FOiVx3va4YeQv4w", "UC4YL00-41lY3ozanMIkMwig", "UCfU447GfYSp3YgL6sT8hK6g", "UChpXqNnE80IvvXFhw6A7oEA", "UCjys2luiSWh9HCVEUm0Z6VA", "UCzFmyb7TW6Xzxjm771TSwQA", "UCu-nkH21oS3P-R9KOE9Dk-w", "UCuf7nbaW5G6497b7lxaDwxA", "UCwcHwe0uDbS2Wskl_evQ9Eg", "UCfoRe4iY71B95fFmxPqsUGQ", "UCB58t1963-HQLAVkEmrET7A", "UCFwJSCz4EqDVg50nykVImdQ", "UC5iMKRJBWeOQIA5MtPzoVgA", "UChK3YdJlPuWoTTswDL5mAag", "UCfcJeUvljH71AtTll8kJbcQ", "UCmdZeEecEPgX5D1mY5eIh_w", "UCfcvmc7DLUm99J26JdlaPBw", "UCqH4rHC66WZhEk8opzXY4iw", "UC5t-ii_MfpEFXgbV2NeV3Sw", "UCXSZDDiw2XLAjaTa0nZnHhg"])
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
