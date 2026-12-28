import feedback as F
fb,c,g=F.collect(True)
u=F.call("getUpdates",offset=0,limit=100,allowed_updates=F.UPDATES) or []
for x in u:
    k=[z for z in x if z!="update_id"][0];m=x[k];up=m.get("reply_to_message") or {}
    print("CNT",k,{"chat":"канал" if m["chat"]["id"]==c else "группа" if m["chat"]["id"]==g else m["chat"]["type"],"id":m.get("message_id"),"auto":m.get("is_automatic_forward"),"orig":(m.get("forward_origin") or {}).get("message_id"),"thread":m.get("message_thread_id"),"reply":up.get("message_id"),"reply_orig":(up.get("forward_origin") or {}).get("message_id"),"text":len(m.get("text") or ""),"react":[F._emoji([r["type"]])[0]+str(r["total_count"]) for r in m.get("reactions",[])]})
print("CNT roots",fb["roots"]);print("CNT notes",[(n["post"],len(n["text"]),n["kind"]) for n in fb["notes"]]);print("CNT marks",[(v["post"],v["n"]) for v in [*fb["counts"].values(),*fb["people"].values()]])
print("CNT react",(F.call("getChat",chat_id=c) or {}).get("available_reactions","все"))
