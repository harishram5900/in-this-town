"""Make an "In This Town" video: free voice -> word timings -> 3D town scene -> MP4.
usage: python make.py story.json output_folder        needs: Python 3.10+, `pip install edge-tts`, Node 22+, FFmpeg"""
import asyncio, json, os, shutil, subprocess, sys
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = {"town", "hero", "folks", "dog", "boss", "glow", "choice"}
story = json.load(open(sys.argv[1], encoding="utf8")); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
bad = [l["shot"] for l in story["lines"] if l["shot"] not in SHOTS]
if bad: raise SystemExit(f"unknown shot(s) {bad}; use {sorted(SHOTS)}")
if story.get("accessory") not in ("crown", "tophat", "shades", "balloon"): raise SystemExit("accessory must be crown, tophat, shades or balloon")

async def say(text, path):
    for attempt in range(4):
        try:
            words = []
            talk = edge_tts.Communicate(text, story.get("voice", "en-US-AndrewMultilingualNeural"), rate=story.get("rate", "+12%"), boundary="WordBoundary")
            with open(path, "wb") as f:
                async for c in talk.stream():
                    if c["type"] == "audio": f.write(c["data"])
                    elif c["type"] == "WordBoundary": words.append((c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7, c["text"]))
            if words: return words
        except Exception as e:
            print("voice service hiccup, retrying:", type(e).__name__)
        await asyncio.sleep(2 + attempt * 2)
    raise SystemExit("the voice service did not answer; try again in a minute")

async def main():
    t = 0.15; words = []; shots = []; parts = []
    for i, line in enumerate(story["lines"]):
        mp3 = os.path.join(OUT, f"line{i}.mp3"); w = await say(line["text"], mp3)
        start, end = max(0.0, w[0][0] - 0.03), w[-1][1] + 0.18
        wav = os.path.join(OUT, f"line{i}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", f"atrim={start}:{end},asetpts=PTS-STARTPTS,apad,atrim=0:{end - start}", "-ar", "48000", "-ac", "1", wav], check=True)
        shots.append([0 if i == 0 else round(t - 0.06, 3), line["shot"]])
        shown = line["text"].split()
        for j, (a, b, txt) in enumerate(w):
            words.append([round(t + a - start, 3), round(t + b - start, 3), shown[j] if len(shown) == len(w) else txt])
        parts.append((t, wav)); t += end - start + 0.12
    dur = round(int((t + 1.2) * 30 + 0.999) / 30, 3)
    inputs = []; chain = []
    for i, (at, wav) in enumerate(parts):
        inputs += ["-i", wav]; chain.append(f"[{i}]adelay={int(at * 1000)}[a{i}]")
    mix = ";".join(chain) + ";" + "".join(f"[a{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{dur},loudnorm=I=-15:TP=-1.5[out]"
    voice = os.path.join(OUT, "voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", mix, "-map", "[out]", "-ar", "48000", voice], check=True)
    html = open(os.path.join(HERE, "template", "scene.html"), encoding="utf8").read()
    html = html.replace("__STORY__", json.dumps(story)).replace("__TIMING__", json.dumps({"words": words, "shots": shots})).replace("__DUR__", str(dur))
    proj = os.path.join(OUT, "scene"); os.makedirs(proj, exist_ok=True); open(os.path.join(proj, "index.html"), "w", encoding="utf8").write(html)
    silent = os.path.join(OUT, "silent.mp4")
    npx = shutil.which("npx.cmd") or shutil.which("npx")
    subprocess.run([npx, "--yes", "hyperframes@0.9.49", "render", ".", "-o", silent], check=True, cwd=proj, env=dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_NO_TELEMETRY="1"))
    final = os.path.join(OUT, "in_this_town.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice]
    if story.get("music"):     # your own licensed track, mixed quietly under the voice
        cmd += ["-stream_loop", "-1", "-i", story["music"], "-filter_complex", "[2]volume=0.18[m];[1][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print("DONE", final, dur, "s")

asyncio.run(main())
