"""새 예문(new.json)을 www/exc*.json 에 합쳐서 낱말마다 예문 3개 [기존, 새2, 새3] 로 만들어요.
소리 파일(www/audio/ex/{번호}b.ogg 등)이 있는 예문만 넣어요."""
import json, re, os
s = open("www/index.html", encoding="utf-8").read()
W = json.loads(re.search(r"^const WORDS = (\[.*\]);", s, re.M).group(1))
new = json.load(open("tools/ex23/new.json", encoding="utf-8"))
tot = add = miss = dup = 0
for c in range((len(W) + 99) // 100):
    p = f"www/exc{c}.json"; d = json.load(open(p, encoding="utf-8"))
    for i in range(c * 100, min(len(W), c * 100 + 100)):
        th = W[i]["th"]
        if th not in d: continue
        cur = d[th] if isinstance(d[th], list) else [d[th]]
        cur = cur[:1]
        for j, e in zip("bc", new.get(str(i), [])):
            f = f"audio/ex/{i}{j}.ogg"
            if not os.path.exists("www/" + f): miss += 1; continue
            if any(x["x"] == e["x"] for x in cur): dup += 1; continue
            e = dict(e); e["a"] = f; cur.append(e); add += 1
        d[th] = cur; tot += 1
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("words", tot, "added", add, "no-audio", miss, "dup", dup)
