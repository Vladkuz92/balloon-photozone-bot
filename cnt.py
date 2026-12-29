import re,bot,os,json,requests
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
V="""gi9NcIjE5fE 6J3hqtdPOak 4M_VFq8dq7g KYj0FT0SMQQ t9_TmLbTHQo acDMIU7bpsI NOmYtGLCA1s FSgdg-K4irI 1m-a_GwOqg8 opgIMaXeY_o yZwB9QYiYA0 NF6Xg0g18Zo wocSpRLsp08 JQxqiweyiRc q0zoEicvFeY UKFuL73DETg nyNhYDIFeHY GVO3CWRydKg q5_HmVPWGKM lAmN1BEdtUw 9fHBybOZVn0 JZUv8B2YUdk Cx4BF0R_Uqc ce-tMPDuu5o ytuG9dO26Cc 0q_DwkmZ8GE 9SXWpnaj9-0 mHrwVlZiYIg CZ0MHyACOe4 mxhqMGiKrVQ Y6Fj5XrRVYU -GhKSKsb6oY jwkUSuo_ZUE dfaxnc_Qb9s""".split()
U=[f"https://www.youtube.com/watch?v={v}" for v in V]+["https://www.youtube.com/@decorcuoikimhy","https://www.youtube.com/channel/UCEHTVv_kRZ8-A_t2kYRMYRg"]+["https://www.youtube.com/playlist?list="+x for x in ("PLENtlax46i3JcZzgCnyhpVlxfZHgZwo0Y","PL_qcDVuV-7Tu56NRvoFodNOLSeRmOI7_S")]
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
