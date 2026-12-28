import re,bot,os,io
from PIL import Image
r=bot.get("https://www.addtoevent.co.uk/suppliers/the-arch-room-balloons",20);t=r.text
im=[x for x in dict.fromkeys(re.findall(r'[^"\'\s(]*sites/default/files/[^"\'\s)]+',t))]
print("CNT ATE",len(im),im[:12])
i=t.find("styles/large/public",20000)
for m in list(re.finditer(r"sites/default/files/styles",t))[8:14]: print("CNT  ..",repr(t[max(0,m.start()-160):m.start()+120]))
for x in im[:40:6]:
    u=x if x.startswith("http") else "https://www.addtoevent.co.uk"+x
    for v in (u.replace("&amp;","&"),re.sub(r"/styles/[^/]+/public/","/",u).split("?")[0]):
        try:
            q=bot.requests.get(v,headers=bot.BROWSER_HEADERS,timeout=15);print("CNT   size",v[-70:],q.status_code,Image.open(io.BytesIO(q.content)).size)
        except Exception as e: print("CNT   size",v[-70:],str(e)[:50])
r=bot.get("https://www.eventsense.co.uk/listing/bella-balloons-1",20)
for it in bot.gallery_items(r.text,r.url)[:12]:
    try:
        q=bot.requests.get(it["img"],headers=bot.BROWSER_HEADERS,timeout=15);print("CNT ES",it["img"][-60:],Image.open(io.BytesIO(q.content)).size)
    except Exception as e: print("CNT ES",it["img"][-60:],str(e)[:50])
print("CNT ES cdn",sorted(set(re.findall(r'https://cdn\.eventsense\.co\.uk/[^"\'\s)\\]+',r.text)))[:20])
for u in ("https://paslaugos.lt/balionai-helio-balionai","https://paslaugos.lt/fotosieneles-nuoma","https://paslaugos.lt/fotosieneles-nuoma?page=2"):
    r=bot.get(u,20);v=[x for x in dict.fromkeys(re.findall(r'href="(/[a-z0-9-]+-[a-z]{2}\d{2,4})"',r.text))];print("CNT P",u,len(v),v[:40],sorted(set(re.findall(r"page=(\d+)",r.text))))
