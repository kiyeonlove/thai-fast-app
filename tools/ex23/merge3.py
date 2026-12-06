"""예문이 2개뿐인 낱말에 새로 쓴 3번째 예문(new3.json)을 붙여요. 소리는 www/audio/ex/{번호}d.ogg."""
import json, re, os
s = open("www/index.html", encoding="utf-8").read()
W = json.loads(re.search(r"^const WORDS = (\[.*\]);", s, re.M).group(1))
new = json.load(open("tools/ex23/new3.json", encoding="utf-8"))
add = miss = dup = 0
for c in range((len(W) + 99) // 100):
    p = f"www/exc{c}.json"; d = json.load(open(p, encoding="utf-8")); ch = False
    for i in range(c * 100, min(len(W), c * 100 + 100)):
        th = W[i]["th"]; e = new.get(str(i))
        if not e or th not in d: continue
        cur = d[th] if isinstance(d[th], list) else [d[th]]
        if len(cur) >= 3: continue
        f = f"audio/ex/{i}d.ogg"
        if not os.path.exists("www/" + f): miss += 1; continue
        if any(x["x"] == e["x"] for x in cur): dup += 1; continue
        e = dict(e); e["a"] = f; cur.append(e); d[th] = cur; add += 1; ch = True
    if ch: json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("added", add, "no-audio", miss, "dup", dup)
