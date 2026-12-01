"""Cale chaque mot du script sur la voix (Whisper) -> work/timeline.json
Usage : python3 scripts/align.py work"""
import json, sys, subprocess, unicodedata, re, difflib
import numpy as np
from faster_whisper import WhisperModel

WORK = sys.argv[1] if len(sys.argv) > 1 else "work"
S = json.load(open(f"{WORK}/script.json"))
audio = f"{WORK}/voix.mp3"
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio]))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768

model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(pcm, language="fr", word_timestamps=True)
ww = []
for s in segs:
    for w in s.words:
        if ww and not w.word.startswith(" "):          # "t" + "'attend" -> "t'attend"
            ww[-1] = [ww[-1][0], float(w.end), ww[-1][2] + w.word]
        else:
            ww.append([float(w.start), float(w.end), w.word.strip()])

def norm(x):
    x = unicodedata.normalize("NFD", x.lower())
    x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", x)

toks = []  # [scene_index, texte, start, end]
for si, sc in enumerate(S["scenes"]):
    for t in sc["text"].split():
        toks.append([si, t, None, None])

A = [norm(t[1]) for t in toks]
B = [norm(w[2]) for w in ww]
for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
    for k in range(blk.size):
        toks[blk.a + k][2], toks[blk.a + k][3] = ww[blk.b + k][0], ww[blk.b + k][1]

# interpolation des mots non reconnus (chiffres, noms propres...)
first = ww[0][0] if ww else 0.0
last = ww[-1][1] if ww else dur
i = 0
while i < len(toks):
    if toks[i][2] is not None:
        i += 1; continue
    j = i
    while j < len(toks) and toks[j][2] is None:
        j += 1
    t0 = toks[i - 1][3] if i > 0 else first
    t1 = toks[j][2] if j < len(toks) else last
    if t1 < t0: t1 = t0
    tot = sum(len(toks[k][1]) for k in range(i, j)) or 1
    c = t0
    for k in range(i, j):
        d = (t1 - t0) * len(toks[k][1]) / tot
        toks[k][2], toks[k][3] = c, c + d
        c += d
    i = j

total = dur + 0.6
scenes = []
for si, sc in enumerate(S["scenes"]):
    words = [[t[2], t[3], t[1]] for t in toks if t[0] == si]
    start = 0.0 if si == 0 else max(0.0, words[0][0] - 0.12)
    scenes.append({"id": sc["id"], "start": start, "words": words})
for si, sc in enumerate(scenes):
    sc["end"] = scenes[si + 1]["start"] if si + 1 < len(scenes) else total
json.dump({"duration": total, "scenes": scenes}, open(f"{WORK}/timeline.json", "w"), ensure_ascii=False, indent=1)
print("OK timeline :", [(s["id"], round(s["start"], 2), round(s["end"], 2)) for s in scenes])
