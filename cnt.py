import bot,re,json
from urllib.parse import urljoin,urlparse
S="""https://prestonbailey.com/ https://prestonbailey.com/portfolio/ https://mindyweiss.com/ https://davidstarkdesign.com/work/ https://davidstarkdesign.com/personal-celebrations/ https://www.colincowie.com/wedding-and-event-galleries/ https://www.davidtutera.com/gallery https://www.davidtutera.com/ https://jovemeyer.com/events-gallery https://jovemeyer.com/weddings-gallery https://jovemeyer.com/journal https://www.rafanellievents.com/portfolio/ https://www.rafanellievents.com/services/social/ https://thelane.com/category/real-weddings/""".split()
for u in S:
    try:
        r=bot.get(u);t=r.text[:2000000];h=urlparse(r.url).hostname
        L=list(dict.fromkeys(urljoin(r.url,x) for x in re.findall(r'<a\b[^>]*href=["\']([^"\'#]+)',t)));L=[x for x in L if urlparse(x).hostname==h]
        it=bot.collect({"kind":"site","url":u,"name":"x"})
        print("CNT",u,"фото",len(bot.gallery_items(t,r.url)),"записей",len(it),[(i["title"][:30],i["link"]) for i in it[:6]],"| ссылки",len(L),[urlparse(x).path for x in L][:45])
        for i in it[1:3]:
            x,p=bot.load_page(i,{"kind":"site"});print("CNT   ",i["link"],len(x),"фото",len(p))
    except Exception as e: print("CNT",u,"ошибка",str(e)[:90])
