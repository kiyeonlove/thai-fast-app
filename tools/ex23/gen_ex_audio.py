"""새 예문(2·3번째) 태국어 소리를 구글 음성(gTTS)으로 만들어 www/audio/ex/{번호}b.ogg, {번호}c.ogg 로 저장해요.
이미 있는 파일은 건너뛰어서, 중간에 끊겨도 다시 돌리면 이어서 만들어요. (빌드 서버에서 실행)"""
import os, sys, time, subprocess, threading, queue
from gtts import gTTS
src = os.environ.get("SRC", "tools/ex23/sent.tsv"); out = "www/audio/ex"
todo = []
for ln in open(src, encoding="utf-8"):
    k, t = ln.rstrip("\n").split("\t", 1)
    if not os.path.exists(f"{out}/{k}.ogg"): todo.append((k, t))
SH, NSH = int(os.environ.get("SHARD", "0")), int(os.environ.get("NSHARD", "1"))
todo = todo[SH::NSH]
print("todo", len(todo), flush=True)
q = queue.Queue(); [q.put(x) for x in todo]
fail = []; done = [0]; lock = threading.Lock()
deadline = time.time() + float(os.environ.get("MAX_MIN", "300")) * 60
def work():
    while time.time() < deadline:
        try: k, t = q.get_nowait()
        except queue.Empty: return
        mp3 = f"/tmp/{k}.mp3"
        for n in range(6):
            try:
                gTTS(t, lang="th", slow=False, timeout=20).save(mp3); break
            except Exception as e:
                time.sleep(5 * (n + 1))
        else:
            fail.append(k); continue
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ac", "1", "-c:a", "libopus", "-b:a", "16k", f"{out}/{k}.ogg"], check=True)
        os.remove(mp3)
        with lock:
            done[0] += 1
            if done[0] % 500 == 0: print("done", done[0], flush=True)
ts = [threading.Thread(target=work) for _ in range(int(os.environ.get("THREADS", "6")))]
[t.start() for t in ts]; [t.join() for t in ts]
print("made", done[0], "fail", len(fail), "left", q.qsize(), flush=True)
