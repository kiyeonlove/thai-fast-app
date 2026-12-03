"""say.json 의 태국어 글을 구글 음성(gTTS)으로 mp3 로 만들어 www/audio 에 넣어요 (빌드 서버에서 실행)."""
import json, os, sys, time
from gtts import gTTS
app = sys.argv[1]
texts = json.load(open(f"{app}/say.json", encoding="utf-8"))
os.makedirs(f"{app}/www/audio", exist_ok=True)
for n, t in enumerate(texts):
    out = f"{app}/www/audio/{n:02d}.mp3"
    for k in range(4):
        try:
            gTTS(t, lang="th", slow=False).save(out); break
        except Exception as e:
            print("retry", t, e); time.sleep(3 * (k + 1))
    else:
        raise SystemExit(f"음성 실패: {t}")
print("audio", len(texts))
