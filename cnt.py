import re,bot,io
from PIL import Image
for u in ("https://www.pinterest.com/qualatex/feed.rss","https://www.pinterest.com/balloonmarket/feed.rss","https://www.pinterest.com/anagramballoons/feed.rss","https://www.pinterest.com/burtonandburton/feed.rss","https://www.pinterest.com/burtonandburton/balloons.rss","https://www.pinterest.com/sempertex/feed.rss","https://www.pinterest.com/bonnyboballoons/feed.rss","https://www.pinterest.com/balloontime/feed.rss","https://www.pinterest.com/houseofparty/feed.rss"):
    try:
        r=bot.requests.get(u,headers=bot.BROWSER_HEADERS,timeout=20);t=r.text
        im=re.findall(r'https://i\.pinimg\.com/[^"&\s<]+',t);print("CNT",u,r.status_code,len(t),"items",t.count("<item>"),"img",len(im),re.findall(r"<title>(.*?)</title>",t)[:5])
        for x in im[:2]:
            for v in (x,re.sub(r"pinimg\.com/[^/]+/","pinimg.com/736x/",x),re.sub(r"pinimg\.com/[^/]+/","pinimg.com/originals/",x)):
                q=bot.requests.get(v,headers=bot.BROWSER_HEADERS,timeout=15)
                try: print("CNT  ",v[-70:],q.status_code,Image.open(io.BytesIO(q.content)).size)
                except Exception as e: print("CNT  ",v[-70:],q.status_code)
        l=re.findall(r"<link>(https://www\.pinterest\.com/pin/\d+)",t)
        if l:
            q=bot.requests.get(l[0],headers=bot.BROWSER_HEADERS,timeout=15);print("CNT   пин",l[0],q.status_code,len(q.text),re.findall(r'(?:og:title|og:description|og:see_also|pinterestapp:source)"[^>]*content="([^"]*)|content="([^"]*)"[^>]*og:(?:title|description)',q.text)[:4])
    except Exception as e: print("CNT !!",u,str(e)[:80])
