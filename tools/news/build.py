"""news/src/*.json → news/{날짜}.json (발음·성조 + 태국어·한국어 소리) 와 news/index.json 을 만들어요. (빌드 서버에서 실행)"""
import json, os, sys, glob, base64, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tok import tokens, check
from gtts import gTTS
def ogg(text, lang):
    for n in range(6):
        try: gTTS(text, lang=lang, slow=False, timeout=20).save("/tmp/n.mp3"); break
        except Exception as e: print("재시도", lang, e); time.sleep(5 * (n + 1))
    else: return ""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/n.mp3", "-ac", "1", "-c:a", "libopus", "-b:a", "20k", "/tmp/n.ogg"], check=True)
    return base64.b64encode(open("/tmp/n.ogg", "rb").read()).decode()
force = set(sys.argv[1:])
for f in sorted(glob.glob("news/src/*.json")):
    d = os.path.basename(f)[:-5]; out = f"news/{d}.json"
    if os.path.exists(out) and d not in force and os.path.getmtime(out) >= os.path.getmtime(f): continue
    src = json.load(open(f, encoding="utf-8"))
    for b in check(src): print("주의:", d, b)
    items = []
    for it in src["items"]:
        T, _ = tokens(it["x"])
        items.append({"x": it["x"], "k": it["k"], "w": it.get("w", []), "T": T, "a": ogg(it["x"], "th"), "ka": ogg(it["k"], "ko")})
    json.dump({"d": d, "t": src.get("t", ""), "items": items, "src": src.get("src", [])}, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("만듦", out)
days = []
for f in sorted(glob.glob("news/2*.json"), reverse=True):
    j = json.load(open(f, encoding="utf-8")); days.append({"d": j["d"], "t": j.get("t", "")})
json.dump({"days": days}, open("news/index.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("날짜", len(days))
