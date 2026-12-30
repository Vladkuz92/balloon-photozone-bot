import json,bot,core
from concurrent.futures import ThreadPoolExecutor
S=[s for s in json.load(open("sources.json")) if s["active"] and s["section"] in("news","event","trend") and s["kind"]!="youtube"]
def one(s):
    try: items=bot.collect(s)
    except Exception as e: return s,"!"+str(e)[:50]
    items=sorted(items,key=lambda i:i["date"],reverse=True)[:6];o=[]
    for i in items:
        try: bot.load_page(i,s); v=bot.PAGE_VIDEOS.get(i["link"],[])
        except Exception as e: v=[("ERR "+str(e)[:40],"")]
        o.append((i["link"][:80],v[:3]))
    return s,o
with ThreadPoolExecutor(6) as p: R=list(p.map(one,S))
a=b=0
for s,o in R:
    if isinstance(o,str): print("CNT",s["name"],o);continue
    n=sum(1 for _,v in o if v);a+=len(o);b+=n
    if n: print("CNT",s["section"],s["name"],n,"/",len(o),[x for x in o if x[1]][:3])
print("CNT ИТОГО страниц",a,"с видео",b)
import requests,re
t=requests.get("https://balloonstory.com/",headers=core.BROWSER_HEADERS,timeout=20).text
print("CNT BS",list(dict.fromkeys(re.findall(r"https?:[^\"'\s<>]{5,150}(?:\.mp4|vimeo|youtu)[^\"'\s<>]{0,60}",t)))[:8])
c={"headline":"Баланс природных фактур и неона в оформлении","summary":"Использование сухоцветов, макраме и льна в паре с неоном и пайетками создает актуальный контраст между эко-стилем и современным глянцем.","body":"**На что обратить внимание**\n- **Макраме и сухие пальмовые листья** в сочетании с тонким неоном превращают детскую зону в стильный бохо-объект.\n- **Мелкие букеты**, закрепленные прямо на жестком заднике, работают как паттерн и заменяют привычные гирлянды.\n- **Глянцевые пайетки и неон** вместе усиливают игру света.\n- **Крупные плюшевые игрушки** становятся частью композиции."}
print("CNT",json.dumps(bot.polish(c,"mix"),ensure_ascii=False))
