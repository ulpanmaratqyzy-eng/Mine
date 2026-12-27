"""agents.json -> .claude/skills/*/SKILL.md + ofis/index.html"""
import json, pathlib
here = pathlib.Path(__file__).parent
A = json.loads((here / "agents.json").read_text())
for a in A:
    d = here.parent / ".claude/skills" / a["id"]
    d.mkdir(parents=True, exist_ok=True)
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(a["steps"], 1))
    (d / "SKILL.md").write_text(f"""---
name: {a['id']}
description: {json.dumps(a['name'] + '. ' + a['does'] + ' Таргетологтың агенті, осы жұмыс сұралғанда қолдан.', ensure_ascii=False)}
---

# {a['name']}

{a['does']}

## Қадамдар

{steps}

## Шектеу

{a['limit']}

## Ортақ ереже

- Пайдаланушының тілінде (әдетте қазақша), қарапайым сөзбен жауап бер.
- Дерек жетпесе, ойдан қоспа: сұра немесе «белгісіз» деп жаз.
- Ақша жұмсау, жарнаманы қосу, бюджет өзгерту, біреуге хат жіберу алдында нақты не болатынын жазып, рұқсат сұра.
- Пароль мен карта дерегін сұрама.
""")
t = (here / "template.html").read_text()
data = json.dumps(A, ensure_ascii=False, indent=1).replace("<", "\\u003c")
(here / "index.html").write_text(t.replace("/*AGENTS*/[]", data))
