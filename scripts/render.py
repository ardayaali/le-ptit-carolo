"""Monte la vidéo verticale 1080x1920 -> work/video.mp4 (+ work/controle.jpg)
Entrées : work/script.json, work/voix.mp3, work/timeline.json, work/img/<scene>.jpg (+credits.json)
Usage : python3 scripts/render.py work"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = sys.argv[1] if len(sys.argv) > 1 else "work"
W, H, FPS = 1080, 1920, 30
S = json.load(open(f"{WORK}/script.json"))
T = json.load(open(f"{WORK}/timeline.json"))
CRF = f"{WORK}/img/credits.json"
CR = json.load(open(CRF)) if os.path.exists(CRF) else {}

FD = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Bold"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
fTitle, fCap, fKey, fSmall, fTag, fName = font(64, "ExtraBold"), font(66, "ExtraBold"), font(46, "ExtraBold"), font(26, "SemiBold"), font(30, "Bold"), font(52, "ExtraBold")
YEL, RED, DARK, INK = (255, 212, 0), (232, 65, 52), (17, 17, 17), (20, 20, 20)
COL = {"yellow": (YEL, INK), "red": (RED, "white"), "white": ("white", INK)}

if not os.path.exists(f"{ROOT}/assets/logo_bandeau_video.png"):   # logos recréés depuis logo_source.html
    subprocess.run(["node", f"{ROOT}/scripts/logos.js"], check=True)
LOGO = Image.open(f"{ROOT}/assets/logo_bandeau_video.png").convert("RGBA")
LOGO = LOGO.resize((int(LOGO.width * 84 / LOGO.height), 84), Image.LANCZOS)
BIG = Image.open(f"{ROOT}/assets/logo_profil_tiktok.png").convert("RGBA").resize((460, 460), Image.LANCZOS)
m = Image.new("L", BIG.size, 0); ImageDraw.Draw(m).ellipse([0, 0, *BIG.size], fill=255); BIG.putalpha(m)

def cover(im, scale=1.12):
    im = im.convert("RGB"); r = max(W * scale / im.width, H * scale / im.height)
    return im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)

def shade():
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(130 * max(0, 1 - y / 520) + 185 * max(0, (y - H * 0.42) / (H * 0.58))))
    return Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [g.resize((W, H))])
SHADE = shade()

def dark_bg():
    im = Image.new("RGBA", (W, H), DARK + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        v = int(14 * y / H); d.rectangle([0, y, W, y + 4], fill=(17 + v, 17 + v, 20 + v))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([140, -420, 940, 380], fill=YEL + (38,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120))); return im
DARKBG = dark_bg()

def box(d, cx, y, text, f, bg, fg, padx=24, pady=12):
    tw = d.textlength(text, font=f); a, de = f.getmetrics()
    d.rounded_rectangle([cx - tw / 2 - padx, y, cx + tw / 2 + padx, y + a + de + 2 * pady], 10, fill=bg)
    d.text((cx - tw / 2, y + pady), text, font=f, fill=fg); return y + a + de + 2 * pady

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + ([cur] if cur else [])

def caption(img, cy, text):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    lines = wrap(d, text, fCap, 960)
    cy -= (len(lines) - 1) * 80          # ancré par le bas : ne déborde jamais sur les encadrés
    for k, ln in enumerate(lines):
        tw = d.textlength(ln, font=fCap); d.text((W / 2 - tw / 2, cy + k * 80), ln, font=fCap, fill=(0, 0, 0, 210))
    L = L.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(L)
    for k, ln in enumerate(lines):
        tw = d.textlength(ln, font=fCap)
        d.text((W / 2 - tw / 2, cy + k * 80), ln, font=fCap, fill="white", stroke_width=3, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)

def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(" ".join(x[2] for x in cur)) > 15 or w[2][-1:] in ".,!?:;":
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for k, c in enumerate(out):
        end = out[k + 1][0][0] if k + 1 < len(out) else c[-1][1] + 0.5
        res.append((c[0][0] - 0.05, end, " ".join(x[2] for x in c).strip(".,;:")))
    return res

scenes = []
for sc, tl in zip(S["scenes"], T["scenes"]):
    p = f"{WORK}/img/{sc['id']}.jpg"
    scenes.append(dict(sc=sc, start=tl["start"], end=tl["end"], caps=chunks(tl["words"]),
                       bg=cover(Image.open(p)) if os.path.exists(p) else None))
total = T["duration"]; N = int(total * FPS)

out = f"{WORK}/video.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", f"{WORK}/voix.mp3", "-af", "apad", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
checks = []
for i in range(N):
    t = i / FPS
    cur = next((s for s in scenes if s["start"] <= t < s["end"]), scenes[-1])
    sc, lt = cur["sc"], t - cur["start"]; D = max(0.1, cur["end"] - cur["start"]); p = min(1, lt / D)
    kind = sc.get("type", "photo")
    if cur["bg"] is not None:
        b = cur["bg"]; z = 1 + 0.08 * p; bw, bh = min(b.width, int(W * 1.12 / z)), min(b.height, int(H * 1.12 / z))
        x, y = (b.width - bw) // 2, (b.height - bh) // 2
        img = b.crop((x, y, x + bw, y + bh)).resize((W, H), Image.BILINEAR).convert("RGBA"); img.alpha_composite(SHADE)
    else:
        img = DARKBG.copy()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, int(W * t / total), 8], fill=YEL)                       # barre de progression
    img.alpha_composite(LOGO, (36, 40))                                       # logo
    if cur["bg"] is not None and sc["id"] in CR:                              # crédit photo
        lab = ("Illustration · " if sc.get("illus") else "Photo · ") + CR[sc["id"]]["credit"]
        d.text((W - 36 - d.textlength(lab, font=fSmall), 70), lab, font=fSmall, fill=(255, 255, 255))
    y = 150
    if sc.get("loc"):
        d.text((40, y), "● " + sc["loc"], font=fTag, fill="white"); y += 50
    if sc.get("src"):
        tw = d.textlength("Source : " + sc["src"], font=fSmall)
        d.rounded_rectangle([36, y, 36 + tw + 28, y + 44], 10, fill=(0, 0, 0)); d.text((50, y + 8), "Source : " + sc["src"], font=fSmall, fill="white")
    if sc.get("illus") and cur["bg"] is not None:
        t2 = Image.new("RGBA", (360, 36)); ImageDraw.Draw(t2).text((0, 0), "Image d'illustration", font=font(24, "SemiBold"), fill=(255, 255, 255, 210))
        img.alpha_composite(t2.rotate(90, expand=1), (16, 760))
    capy, keyy = 1170, 1300
    if kind == "hook":
        yy = 1000
        chip = "● " + sc.get("chip", "CE MATIN")
        tw = d.textlength(chip, font=fTag); d.rounded_rectangle([W / 2 - tw / 2 - 16, yy - 66, W / 2 + tw / 2 + 16, yy - 14], 10, fill=YEL)
        d.text((W / 2 - tw / 2, yy - 60), chip, font=fTag, fill=INK)
        for ln in sc.get("title", []):
            yy = box(d, W / 2, yy, ln, fTitle, RED, "white", pady=8)
        if lt > 0.8 and sc.get("key"):
            box(d, W / 2, yy + 18, sc["key"], fKey, "white", INK)
    elif kind == "card":
        yy = 560
        for ln in wrap(d, sc.get("name", ""), fName, 900):
            yy = box(d, W / 2, yy, ln, fName, "white", INK, pady=10) + 6
        for ln in wrap(d, sc.get("sub", ""), fTag, 880):
            tw = d.textlength(ln, font=fTag); d.text((W / 2 - tw / 2, yy + 14), ln, font=fTag, fill=(225, 225, 225)); yy += 42
        keyy, capy = yy + 70, 1250
    elif kind == "outro":
        img.alpha_composite(BIG, (W // 2 - 230, 430)); keyy, capy = 960, 1250
    for k, (txt, col) in enumerate(sc.get("keys", [])):
        if lt > 0.5 + k * D * 0.38:
            bg, fg = COL.get(col, COL["yellow"])
            for ln in wrap(d, txt, fKey, 940):
                keyy = box(d, W / 2, keyy, ln, fKey, bg, fg) + 8
            keyy += 8
    if kind != "hook":
        c = [x for x in cur["caps"] if x[0] <= t < x[1]]
        if c: caption(img, capy, c[-1][2])
    frame = img.convert("RGB")
    if abs(t - (cur["start"] + D * 0.7)) < 0.5 / FPS: checks.append(frame.resize((270, 480)))
    ff.stdin.write(frame.tobytes())
ff.stdin.close(); ff.wait()
if checks:
    sheet = Image.new("RGB", (270 * min(4, len(checks)), 480 * ((len(checks) + 3) // 4)))
    for k, c in enumerate(checks): sheet.paste(c, ((k % 4) * 270, (k // 4) * 480))
    sheet.save(f"{WORK}/controle.jpg")
size = os.path.getsize(out) / 1e6
print(f"OK {out} : {total:.1f} s, {size:.1f} Mo, planche de contrôle : {WORK}/controle.jpg")
