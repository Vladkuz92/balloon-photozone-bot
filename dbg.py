import re,bot,core
from concurrent.futures import ThreadPoolExecutor
U="""https://www.designboom.com/tag/set-design/
https://www.designboom.com/tag/fashion-show/
https://www.designboom.com/tag/pop-up/
https://www.designboom.com/tag/installation/
https://www.designboom.com/design/
https://theimpression.com/category/fashion-show-sets/
https://theimpression.com/
https://theimpression.com/best-fashion-show-sets-spring-2027/
https://www.bizbash.com/catering-design/event-design-decor
https://www.bizbash.com/event-design
https://frameweb.com/projects
https://frameweb.com/article
https://design-milk.com/tag/installation/
https://design-milk.com/
https://retaildesignblog.net/
https://retaildesignblog.net/category/window-display/
https://www.thebwd.com/
https://worldbranddesign.com/
https://www.yatzer.com/
https://www.yatzer.com/tags/installation
https://wedvibes.media/
https://weddedwonderland.com/
https://aeworld.com/
https://www.archdaily.com/tag/installation
https://www.archdaily.com/tag/pop-up
https://www.wallpaper.com/tag/fashion-shows
https://www.wallpaper.com/fashion-beauty/best-runway-show-sets-fashion-week-ss-2027
https://www.thisiscolossal.com/tags/flowers/
https://mymodernmet.com/category/installation/
https://www.salonemilano.it/en/articles
https://www.bureaubetak.com/
https://www.prodject.com/
https://spaconandx.com/
https://mazarine.com/en/
https://www.earlyhourslondon.com/
https://edlibby.com/
https://eventeleven.com/
https://www.kmevents.com/
https://azumamakoto.com/
https://www.harlequin-design.com/""".split()
def f(u):
    try: r=bot.get(u)
    except Exception as e: return u,"!"+str(e)[:60]
    p=r.text;fd=re.findall(r"(?is)<link\b[^>]+application/(?:rss|atom)\+xml[^>]*>",p)
    o=[]
    for t in fd[:3]:
        m=re.search(r'href=["\']?([^"\'> ]+)',t)
        if not m: o.append(("bad",t[:80]));continue
        h=m.group(1)
        try:o.append((h[:70],len(bot.feed_items(bot.get(bot.urljoin(r.url,h)).content))))
        except Exception as e:o.append((h[:70],str(e)[:30]))
    try: it=bot.collect(dict(id="x",name="x",country="",country_name="",section="trend",kind="site",url=u,world=True))
    except Exception as e: it=[];o.append(str(e)[:50])
    src=dict(kind="site",section="trend",name="x",url=u)
    ph=[]
    for i in it[:3]:
        try: ph.append(len(bot.fetch_photos(bot.load_page(i,src)[1],[],limit=9,tries=20)))
        except Exception as e: ph.append(str(e)[:20])
    links=len(re.findall(r"<a\b[^>]+href",p))
    return u,r.url if r.url!=u else "",len(p),"links",links,"feeds",o,"items",len(it),"photos",ph,[(i["title"][:30],i["date"][5:]) for i in it[:3]],"" if len(it)>3 else [bot.urlparse(x).path[:50] for x in re.findall(r'<a\b[^>]+href=["\']([^"\'#]+)',p)[25:33]]
with ThreadPoolExecutor(8) as p:
    for x in p.map(f,U): print('CNT',*x)
