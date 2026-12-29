import re,bot,requests,feedparser
for u in ("https://www.youtube.com/@BalloonSage","https://www.youtube.com/user/askmeforaballoon"):
    t=requests.get(u,headers=bot.BROWSER_HEADERS,cookies={"SOCS":"CAI"},timeout=25).text
    print("CNT",u,re.findall(r'"externalId":"(UC[\w-]{22})"',t)[:3],re.findall(r'rel="canonical" href="([^"]+)',t),re.findall(r'<title>([^<]+)',t),list(dict.fromkeys(re.findall(r'"channelId":"(UC[\w-]{22})"',t)))[:5])
