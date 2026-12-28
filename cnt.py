import re,bot,os
for u in ("https://www.eventsense.co.uk/listing/bella-balloons-1","https://www.addtoevent.co.uk/suppliers/the-arch-room-balloons","https://minupidu.ee/ru/kuulutuse-kategooria/foto-i-video/fotozony/","https://bridee.sk/dodavatelia/balonova-vyzdoba-miloore","https://paslaugos.lt/fotosieneles-nuoma","https://paslaugos.lt/","https://svetki.com/lv/categories/decor-styling-balloon-decorations","https://www.addtoevent.co.uk/listings/balloon-decorations"):
    try: r=bot.get(u,20)
    except Exception as e: print("CNT",u,e);continue
    t=r.text;im=re.findall(r'https?:[^"\'\s\\)]+?\.(?:jpe?g|png|webp)',t);print("CNT",u,len(t),"img",len(set(im)),sorted(set(im),key=len)[:4],"next",t.count("_next/image"),"gal",len(bot.gallery_items(t,u)))
    print("CNT  links",[x for x in dict.fromkeys(re.findall(r'href="([^"]+)"',t)) if re.search("balloon|balion|balon|fotos|/ee|kuulutus|suppliers/|listing/|page=",x)][:14])
