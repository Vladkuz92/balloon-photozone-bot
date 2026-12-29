import re,bot,os,json,requests
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
V="""78SIuT4eOn4 Ln1sOWE6lGI no-a8TLVJgk fxNk2kTmSog M_c5dc5O3k8 s-nHMQbZPuo H2LgnQihjOY heRlWRLWxT4 yZXHn0Spf8Y S1dg2S8hqG0 OO0eEwLByyk 4NcGYg48clI rvsopsI8xaQ _QDPGHczblA JPgl-pwVbhI OFcnQjDhQUE flqnsHpgWQo W60SqO1Y9OA -G2AbNfKYis lDq2osdFubk 4vz3x5GMM0s h0lMMUBrm3k hkQUMFG8ca8 _R2F8mDcviE OeuLJ-brRYs ipWMX4sfKAI XpNdjaYbHyE Sv8eBx4UhjQ zqMhP-8kgf0 vWj78lryZpY 2abGGJe7No0 T7h8IEXUuhY ooobquMwa44 gRxbeawNqHE FhwxRNSWhvs doeTLlkBV3Y Ic6yS9-yZOk 9iibfZI5INs tHNWelOXxyY cTFjM3W-RcQ bhu68KDHMZ8 fVHvUrRHm50 MlYef6yf8j0 N5aBmYlB18s aPXPCZw8Z3A EV0zS4LE4MQ WQJ8t5pNJak dkgZJCL2KZo 3O_2RsMVkCc 6-Nah2Z4OUo Et1u-8QZjd4 DpHq3HMnp3Q uLNNsCkp5Ak""".split()
U=[f"https://www.youtube.com/watch?v={v}" for v in V]+["https://www.youtube.com/user/FlowerSchool","https://www.youtube.com/@floristsreview"]+["https://www.youtube.com/@"+h for h in ("YesEventDecor","CustomEventCreations","ShipOurWedding","CVLinens","efavormart","FlowerMoxie","TeamFlower","lalithaslastingimpressions","EventsByEastern","BashBesties")]
def ch(u):
    try:
        t=requests.get(u,headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
        m=re.search(r'"(?:externalId|externalChannelId|channelId)":"(UC[\w-]{22})"',t);return u,m.group(1) if m else "",len(t)
    except Exception as e: return u,"",str(e)[:60]
with ThreadPoolExecutor(6) as p: C=list(p.map(ch,U))
for c in C:
    if not c[1]: print("CNT нет канала",c)
ids=list(dict.fromkeys(c[1] for c in C if c[1]))
import feedparser
def one(i):
    o=dict(id=i,s=[])
    try:
        r=bot.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={i}");f=feedparser.parse(r.content);o["name"]=f.feed.get("title","");it=bot.feed_items(r.content)
        o["n"]=len(it);o["last"]=it[0]["date"] if it else "";o["long"]=sum(len(x["text"])>=300 for x in it)
        o["t"]=[(("S " if "/shorts/" in x["link"] else "")+x["title"][:60],len(x["text"])) for x in it]
        for x in it:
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
for i,o in enumerate(R): print("CNT",i,o.get("name"),"|",o.get("c"),"|",o.get("last"),"длинных",o.get("long"),"/",o.get("n"),o.get("err",""),o.get("t",[])[:5])
