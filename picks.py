import json,os
from PIL import Image,ImageDraw,ImageFont
P="""Греция|Fillo Flowerstudio|GR|gallery|https://www.fillo.gr/portfolio|2 0
Греция|Lily Fleur|GR|site|https://lilyfleur.gr/portfolio/|2 1
Греция|Manfler|GR|site|https://manfler.com/portfolio|2 2
Италия|Vincenzo Dascanio|IT|gallery|https://www.vincenzodascanio.it/|1 0
Италия|Floreventi|IT|site|https://www.floreventi.com/en/portfolio/|2 5
Италия|Leandro Flowers|IT|gallery|https://www.leandroflowers.com/wedding/|2 6
Италия|FedeFloralDesign|IT|gallery|https://www.fedefloraldesign.com/|2 7
Италия|Giuseppina Comoli|IT|gallery|https://www.giuseppinacomoli.it/it_IT/home/matrimoni/cerimonia_civile|2 43
Франция|Florésie|FR|gallery|https://www.floresie.com/wedding|1 8
Великобритания|Simon Lycett|GB|gallery|https://www.simonlycett.co.uk/gallery|1 14
Великобритания|Larry Walshe|GB|gallery|https://www.larrywalshe.com/|1 12
Великобритания|The Backdrop Boutique|GB|gallery|https://www.thebackdropboutique.co.uk/|2 13
Великобритания|Midlands Flower Wall|GB|gallery|https://midlandsflowerwallco.co.uk/flower-wall-hire/|2 14
Ирландия|Frog Prince|IE|gallery|https://www.frogprince.ie/gallery/|2 44
Ирландия|Appassionata Flowers|IE|gallery|https://www.appassionata.ie/order-event-occasion-flowers|1 18
Литва|Orinta (Dekori)|LT|gallery|https://paslaugos.lt/orinta-baliukoniene-ov331|3 1
Литва|Gėlių fone|LT|gallery|https://paslaugos.lt/geliu-fone-gv1157|3 4
Литва|Diana|LT|gallery|https://paslaugos.lt/diana-dp314|3 5
Польша|Bride Vibes|PL|gallery|https://bridevibes.pl/portfolio/|2 28
Украина|Cocktaildecor|UA|gallery|https://cocktaildecor.com.ua/oformlennya-vesilly|2 30
Украина|Pava|UA|gallery|https://pavadecor.lpg.tf/|2 29
Украина|Tasay|UA|gallery|https://www.tasay.com.ua/vesillya/|2 32
Турция|Davetim Organizasyon|TR|gallery|https://davetimorganizasyon.com/nisan-organizasyonu|2 22
Турция|Marry Me Events|TR|gallery|https://marryme-events.com/|3 15
Турция|Dona Organizasyon|TR|gallery|https://www.donaorganizasyon.com/galeri/|3 17
Турция|Karem Events|TR|gallery|https://www.karemevents.com/|3 20
ОАЭ|EventChic Designs|AE|gallery|https://www.eventchicdesigns.com/weddings|1 37
ОАЭ|Carousel|AE|site|https://carousel.ae/wedding-portfolio/|2 45
Марокко|Boutique Souk|MA|site|https://boutiquesouk.com/|1 57
ЮАР|Okasie|ZA|gallery|https://okasie.co.za/Events|1 56
Индия|Devika Narain|IN|gallery|https://www.devikanarainandcompany.com/|1 39
Индия|House of Homes|IN|gallery|https://houseofhomes.in/floral-decoration-service/|1 41
Индия|DreamzKraft|IN|site|https://dreamzkraft.com/wedding-stories/|2 48
Сингапур|Floral Rhapsody|SG|gallery|https://floralrhapsody.squarespace.com/venue-styling|1 43
Сингапур|Fiore Dorato|SG|gallery|https://fioredorato.com.sg/pages/weddings|1 45
Сингапур|Bucket Full of Roses|SG|site|https://bucketfullofroses.com/portfolio/|2 50
Филиппины|Khim Cruz|PH|gallery|https://www.khimcruz.com/weddings/|1 48
Тайвань|Far Weddings|TW|site|https://vocus.cc/salon/farweddings|1 49
Вьетнам|Two Girls & Some Flowers|VN|gallery|https://twogirlsandsomeflowers.com/wedding-florals-decor-vietnam/|2 41
Япония|Dramatic Flowers|JP|gallery|https://www.dramaticflowers.jp/service/event2/index.html|2 36
Япония|Flower Creation Room|JP|site|https://flowercreationroom.com/works/|2 38
Австралия|Mondo Floral Designs|AU|gallery|https://www.mondofloraldesigns.com.au/|1 50
Новая Зеландия|Bloom & Co|NZ|gallery|https://bloomandco.co.nz/pages/portfolio|2 10
Новая Зеландия|Stellar Backdrops|NZ|gallery|https://www.stellarbackdrops.com/backdrops|2 8""".split("\n")
R=[x.split("|") for x in P]
json.dump([dict(name=n,country=c,country_name=cn,section="idea",kind=k,url=u) for cn,n,c,k,u,_ in R],open("flowers_ready.json","w"),ensure_ascii=False,indent=1)
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",24)
pages=[];N=9
for k in range(0,len(R),N):
    part=R[k:k+N];s=Image.new("RGB",(1520,len(part)*185+10),"white");d=ImageDraw.Draw(s)
    for j,(cn,n,c,kd,u,w) in enumerate(part):
        a,b=map(int,w.split());im=Image.open(f"/home/claude/preview/f{a}/s{b//9:02d}.jpg");y=(b%9)*160+18
        d.text((6,j*185+6),f"{k+j+1}. {cn} - {n}",fill="black",font=f);s.paste(im.crop((0,y,1520,y+139)),(0,j*185+40))
    pages.append(s)
pages[0].save("/home/claude/preview/Mastera-cvety-i-tkani.pdf",save_all=True,append_images=pages[1:],resolution=110)
pages[2].save("/tmp/p2.jpg");print(len(R),len(pages));print(chr(10).join(f"{i}. {r[0]}: {r[1]} {r[4]}" for i,r in enumerate(R,1)))
have={s["url"].split("//")[1].replace("www.","").split("/")[0] for s in json.load(open("sources.json")) if s["active"]}
print([r[1] for r in R if r[4].split("//")[1].replace("www.","").split("/")[0] in have])
