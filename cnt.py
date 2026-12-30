import re,json,os,bot
from io import BytesIO
from urllib.parse import unquote,quote
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from PIL import Image,ImageDraw
W="""US|Boston Balloon Studio|https://bostonballoonstudio.com/portfolio
US|Emi Rose Events|https://emiroseevents.com/portfolio/
US|Petalloons|https://petalloons.com/
GB|HK Eventz|https://hkeventz.co.uk/gallery/
US|Pop & Flair|https://www.popandflair.com/our-work
|Dream On Events|https://dreamondesigns.com/portfolio.php
US|Arch & Bloom Studio|https://archandbloomstudio.com/custom-backdrops-flower-walls
US|Artistry Event Design|https://artistryeventdesign.com/gallery/organic-balloon-decor-88
|Fleurs et Formes|https://www.fleursetformesevents.com/portfolio
US|EOS Decorating|https://www.eosdecorating.com/gallery/balloonbackdrop
US|Balloon Elevations|https://www.balloonelevations.com/rentals-1
US|Balloon Couture by V|https://ballooncouturebyv.com/gallery
|Velvet House Co|https://www.velvethouseco.com/
GB|Fold and Flow Studio|https://foldandflow.studio/featured-work
MX|Frida Enamorada|https://www.fridaenamorada.com/blog/20-backdrops-originales-para-tu-boda-alternativa
AD|Jessma|https://jessma.net/
MX|DECORAzon a tu evento|https://www.decorazonatuevento.com/
PL|Sciankownia|https://sciankownia.com/
PL|Dekori|https://www.dekori.pl/dekoracje-eventowe/scianki-do-zdjec/
PL|Neon na wymiar|https://neonnawymiar.pl/realizacje/
PL|Przeplatane scianki|https://przeplatanemarzeniami.pl/realizacje/rodzaj/scianki/
AU|YM Sunshine Events|https://ymsunshineevents.com.au/
AU|Happy Balloons|https://happyballoons.com.au/
AU|Vinix Party|https://www.vinixparty.com.au/
AU|Pink and Ivory|https://www.pinkandivory.com/
AU|Balloon With Flowers|https://balloonwithflowers.com.au/
BR|Ivana Lanza|https://ivanalanza.com.br/
SG|The Wedding Props|https://theweddingprops.sg/services/wedding-arch/
AE|Balloon Decor UAE|https://balloondecoruae.com/
AE|Man of Events|https://manofevents.com/floral-backdrop-decoration-for-events-dubai/
IT|Creativa Events|https://creativaevents.com/
IT|Lidia Santagata|https://lidiasantagata.it/creazioni
IT|Palloncini WOW|https://pallonciniwow.it/
IT|Candyland Events|https://www.candylandevents.it/allestimentidipalloncini
CH|LED Studio|https://www.ledstudio.ch/photocall/
FR|Deco Events|https://deco-events.fr/
FR|Ce jour compte|https://cejourcompte.fr/realisation/anniversaire-31-ans-deborah
FR|Beasy Flower|http://www.beasyflower.fr/nos-realisations/
FR|My Light Paris|https://mylightparis.com/backdrops-neons-photocall/
FR|Eventcox|https://www.eventcox.fr/mur-vegetal
FR|L'Atelier Festif|https://www.latelierfestif.com/decoration-evenementielle/
GB|Dita Rosted|https://www.ditarosted.co.uk/decor-styling-prop-box
GB|Ace Celebrations|https://www.acecelebrations.com/
GB|Halcyon Halcyon|https://www.halcyonhalcyon.com/floral-design-and-event-styling
GB|RoshAnDia|https://www.roshandia.co.uk/
US|Muy Cool Party|https://www.muycoolparty.com/
US|Turquoise Sky Events|https://turquoiseskyevents.com/exhibition-stand-design/"""
IDEAS="""mirror-with-balloon-garland/921209842776 mirror-with-backdrop/927289892424 disco-ball-balloon-garland/904411671686 disco-ball-balloon-arch/959372464902 disco-ball-wall-backdrop/912467652649 pampas-grass-backdrop/908318532551 pampas-backdrop/935932668721 pampas-backdrop-decor/927864786350 pampas-grass-decor-birthday-party/900294857905 chiffon-backdrop/917976544659 flower-backdrop-with-neon-sign/952979510491 balloon-wall-with-neon-sign/923834641036 neon-sign-party-backdrop/948095257594 balloon-wall-decoration-with-neon-sign/927241710181 flower-wall-backdrop-with-balloons/897242663159""".split()
PINS="819936675942916758 162481499055599101 3025924745511871 712835447315302887 943293084474127990 121386152453355923 229754018511157536 300685712645090186 330592428921168247 688417493065469957 1006906429203365161 727120302379468131".split()
KW=re.compile(r"backdrop|balloon|ballon|globo|neon|disco|pampas|drap|mirror|acrylic|event|party|parties|deco|wedding|install|arch|stage|flower-wall|floral|photo|fotoz|фотоз|декор",re.I)
H=set(json.load(open("sources.json"))[i]["url"].rstrip("/") for i in range(len(json.load(open("sources.json")))))
def boards(u):
    try: t=bot.requests.get(u,headers=bot.BROWSER_HEADERS,timeout=25).text.replace("\\/","/").replace("\\u002F","/")
    except Exception as e: return []
    return [unquote(x) for x in re.findall(r'"(?:url|board_url)":\s*"(/[^/"]{3,40}/[^/"]{3,80}/)"',t) if not re.match(r"/(ideas|pin|search|today|business|_)",x)]
with ThreadPoolExecutor(6) as ex: L=list(ex.map(boards,["https://www.pinterest.com/ideas/"+i+"/" for i in IDEAS]+["https://www.pinterest.com/pin/"+p+"/" for p in PINS]))
C=Counter(b for l in L for b in set(l) if KW.search(b.split("/")[2]))
print("CNT страниц",[len(l) for l in L],"досок",len(C))
B=["/bacibooths/pampas-backdrop/","/flowerwallsusa/flower-wall-with-balloons/","/smoothweddingprop/acrylic-backdrop/"]+[b for b,_ in C.most_common(90)]
S=[dict(id="w%d"%i,name=n,country=c,country_name="",section="idea",kind="gallery",url=u) for i,(c,n,u) in enumerate(x.split("|") for x in W.splitlines())]
S+=[dict(id="p%d"%i,name=b,country="",country_name="",section="idea",kind="pinterest",url="https://www.pinterest.com"+b,board=True) for i,b in enumerate(dict.fromkeys(B)) if "https://www.pinterest.com"+b.rstrip("/") not in H]
def one(s):
    try: it=bot.collect(s)
    except Exception as e: return s,[],[],str(e)[:70]
    g=[]
    for x in it[:: max(1,len(it)//12)][:14]:
        if len(g)>=8: break
        try: g+=bot.fetch_photos([x["img"]] if x.get("img") else [],[p[2] for p in g],limit=1)
        except Exception: pass
    return s,it,g,""
with ThreadPoolExecutor(10) as ex: R=list(ex.map(one,S))
good=[r for r in R if len(r[2])>=5]
for s,it,g,e in R:
    if len(g)<5: print("CNT нет",s["name"],len(it),"фото",len(g),e)
os.makedirs("preview",exist_ok=True)
for k in range(0,len(good),8):
    im=Image.new("RGB",(1520,8*165),"white");d=ImageDraw.Draw(im)
    for j,(s,it,g,e) in enumerate(good[k:k+8]):
        d.text((4,j*165+1),f"{k+j}. [{s['country']}] {s['url'].encode('ascii','replace').decode()[:110]} | {len(it)}",fill="black",font_size=13)
        for i,q in enumerate(g):
            m=Image.open(BytesIO(q[1]));m.thumbnail((186,143));im.paste(m,(i*190,j*165+18))
    im.save(f"preview/s{k//8:02d}.jpg",quality=80)
json.dump([{**s,"n":len(it),"ex":[x["title"][:80] for x in it[:3]]} for s,it,g,e in good],open("preview/found.json","w"),ensure_ascii=False)
open("preview/post.txt","w").write("ok");print("CNT годных",len(good),"из",len(R))
