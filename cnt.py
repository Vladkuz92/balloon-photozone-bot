import bot
u="https://uamedia.ca/articles/aerodyzayn-u-kanadi-istoriya-myballoons-ca/"
src=[s for s in bot._load("sources.json",[]) if s["name"]=="MyBalloons"][0]
t,urls=bot.load_page({"link":u,"title":"","text":""},src)
print("CNT адресов",len(urls)); p=bot.fetch_photos(urls,[],limit=60,tries=80); print("CNT годных",len(p),"МБ",sum(len(x[1]) for x in p)/1e6)
