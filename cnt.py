import re,bot,html
from urllib.parse import urljoin
def L(u):
    r=bot.get(u,20);t=r.text;return t,[urljoin(r.url,html.unescape(x)) for x in dict.fromkeys(re.findall(r'href="([^"#]+)"',t))]
for u in ("https://www.eventsource.ca/event-decor/balloons","https://minupidu.ee/ru/kuulutuse-kategooria/oformlenie-i-poligrafiya/dekor-pomeshhenij-i-shary/","https://www.poptop.uk.com/","https://pulmad.ee/","https://www.precos.lv/","https://svatba.cz","https://www.eventective.com/birmingham-al/"):
    try: t,l=L(u)
    except Exception as e: print("CNT !!",u,str(e)[:80]);continue
    print("CNT",u,len(t),len(l),"стр",sorted(set(re.findall(r"page[=/](\d+)",t)))[:9])
    print("CNT  ",[x for x in l if re.search(r"eventsource\.ca/[a-z-]+$|/profile|/vendor|minupidu\.ee/\w+/[a-z0-9-]+/$|balloon|decor|dekor|vyzdob|dekorats|noform",x)][:45])
