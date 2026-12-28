import feedback as F
fb,c,g=F.collect(True)
for n,x in(("канал",c),("группа",g)): print("CNT",n,(F.call("getChat",chat_id=x) or {}).get("available_reactions","нет поля = все"))
print("CNT counts",[(k.split(":")[0]==str(c),v["post"],v["n"]) for k,v in fb["counts"].items()])
print("CNT people",[(k.split(":")[0]==str(c),v["post"],v["n"]) for k,v in fb["people"].items()])
print("CNT roots",list(fb["roots"].values()),"notes",[(n["post"],len(n["text"]),n["kind"],n["id"].split(":")[0]==str(c)) for n in fb["notes"]])
