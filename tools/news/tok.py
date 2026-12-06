"""뉴스 문장을 낱말로 나누고 발음·성조를 붙여요.
사용: python tools/news/tok.py news/src/2026-12-07.json   → 사전에 없는 낱말을 보여 줘요 (0개가 되어야 해요)
없는 낱말은 tools/news/man.json 에 {"낱말": [["한글 발음", ...], ["성조", ...]]} 로 넣어요. 성조: 0 평성, 1 1성(낮음), 2 2성(내림), 3 3성(높음), 4 4성(올림)"""
import json, re, os, sys
from pythainlp.tokenize import word_tokenize
from pythainlp.util import dict_trie
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIC = {k: (v[0], v[1]) for k, v in json.load(open(f"{HERE}/dic.json", encoding="utf-8")).items()}
try:
    s = open(f"{ROOT}/www/index.html", encoding="utf-8").read()
    for w in json.loads(re.search(r"^const WORDS = (\[.*\]);", s, re.M).group(1)): DIC.setdefault(w["th"], (w["kr"], w["t"]))
except Exception as e: print("WORDS 못 읽음", e, file=sys.stderr)
for k, v in json.load(open(f"{HERE}/man.json", encoding="utf-8")).items(): DIC[k] = (v[0], [str(x) for x in v[1]])
TRIE = dict_trie(set(DIC) | {"ๆ", "ฯ"})
def pron(tok):
    if tok in DIC: return DIC[tok]
    ok, ot, i = [], [], 0
    while i < len(tok):
        for j in range(len(tok), i, -1):
            if tok[i:j] in DIC: k, t = DIC[tok[i:j]]; ok += k; ot += t; i = j; break
        else: return None
    return ok, ot
def tokens(th):
    T, unk, prev = [], [], None
    for t in word_tokenize(th, custom_dict=TRIE, engine="newmm", keep_whitespace=True):
        if t.isspace(): T.append([" ", [], [], 0]); continue
        if t == "ๆ" and prev: T.append(["ๆ", list(prev[0]), list(prev[1]), 0]); continue
        if not re.search("[ก-๙]", t) or t == "ฯ": T.append([t, [], [], 0]); continue
        p = pron(t)
        if p is None: unk.append(t); T.append([t, ["?"], ["0"], 0]); continue
        T.append([t, list(p[0]), [str(x) for x in p[1]], 0]); prev = p
    return T, unk
def check(src):
    bad = []
    for n, it in enumerate(src["items"]):
        for f in ("x", "k"):
            if not it.get(f): bad.append(f"{n+1}번 문장: '{f}' 없음")
        _, u = tokens(it.get("x", ""))
        for x in u: bad.append(f"{n+1}번 문장 사전에 없는 낱말: {x}  ({it['x']})")
        for w in it.get("w", []):
            if w[0] not in it.get("x", ""): bad.append(f"{n+1}번 문장: 설명 낱말 {w[0]} 이(가) 문장에 없음")
    return bad
if __name__ == "__main__":
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    bad = check(src)
    for b in bad: print(b)
    print("문제", len(bad))
    sys.exit(1 if bad else 0)
