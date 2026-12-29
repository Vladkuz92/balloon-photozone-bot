"""Пометки в открытом репозитории - только нейтральные; подробные - в документах проекта.
Собирает SOURCES.md из sources.json и report.json. Запуск: python make_sources_md.py"""
import json

src = json.load(open("sources.json", encoding="utf-8"))
last = {r["id"]: r["last"] for r in json.load(open("report.json", encoding="utf-8"))}
on, off = [s for s in src if s["active"]], [s for s in src if not s["active"]]
head = open("SOURCES.md", encoding="utf-8").read().split("\n**")[0]
out = [head, f"**27.12.2026: рабочих {len(on)} из {len(src)}.** Проверка с серверов GitHub: сайт открывается, есть записи и крупные фото. "
       "",
       "«Последняя» - дата самой свежей записи, «-» - сайт дат не показывает.\n"]


def row(s, end):
    return f"| {s['country_name'] or '?'} | [{s['name']}]({s['url']}) | {end}"


for key, name in (("idea", "Студии с настоящими работами (идеи, мир, сравнение)"), ("trend", "Тренды и цвета"),
                  ("news", "Новости"), ("technique", "Видео"), ("event", "События")):
    part = sorted((s for s in on if s["section"] == key), key=lambda s: (not s["country_name"], s["country_name"], s["name"]))
    out += [f"## {name} ({len(part)})\n", "| Страна | Источник | Последняя | Заметка |", "|---|---|---|---|"]
    out += [row(s, f"{last.get(s['id']) or '-'} | {s.get('note') or ''} |") for s in part] + [""]
out += [f"## Отключены ({len(off)})\n", "| Страна | Источник | Причина |", "|---|---|---|"]
out += [row(s, f"{s.get('note') or 'не подошло'} |") for s in off]
open("SOURCES.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
