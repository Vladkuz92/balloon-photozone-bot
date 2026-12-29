import re,bot,requests,json,os
for x in json.load(open("sources.json")):
    if x["id"] in("balloontime","don-t-forget-the-balloons","balloon-sage","ask-me-for-a-balloon","inflatedecoratecelebrate","balloons4you"):
        for n in range(3):
            t=requests.get(x["url"],headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
            m=re.search(r'"(?:externalId|externalChannelId|channelId)":"(UC[\w-]{22})"',t)
            if m: break
        c=m and m.group(1); f=c and __import__("feedparser").parse(bot.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={c}").content)
        print("CNT",x["id"],c,f and f.feed.get("title"),f and len(f.entries),n)
