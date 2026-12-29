"""Voice for a cartoon reel with word times (free edge-tts). python voice.py content/cartoon/<id>"""
import asyncio, json, runpy, sys, time
from pathlib import Path
import edge_tts

d = Path(sys.argv[1]); S = runpy.run_path(str(d / "story.py"))
out = d / "voice"; out.mkdir(exist_ok=True)
src = "\n".join([S["VOICE"], S["RATE"]] + [v for _, v, _ in S["LINES"]])
if (out / "src.txt").exists() and (out / "src.txt").read_text() == src:
    raise SystemExit(0)                               # this voice is already made


async def speak(text, path):
    words = []
    with open(path, "wb") as f:
        async for c in edge_tts.Communicate(text, S["VOICE"], rate=S["RATE"], boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append([c["text"], c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7])
    return words

allw = {}
for i, vo, _ in S["LINES"]:
    for k in range(20):
        try:
            allw[i] = asyncio.run(speak(vo, out / f"{i}.mp3")); break
        except Exception as e:
            print("retry", type(e).__name__); time.sleep(min(8 * (k + 1), 40))
    else:
        raise SystemExit("voice failed")
    print(i, len(allw[i]), len(vo.split()))
(out / "words.json").write_text(json.dumps(allw, ensure_ascii=False))
(out / "src.txt").write_text(src)
