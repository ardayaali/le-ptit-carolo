"""Télécharge une photo libre de droits (Openverse) par scène + planche contact à vérifier.
Usage : python3 scripts/images.py work"""
import json, sys, os, time
if os.path.exists("/root/.ccr/ca-bundle.crt"):
    os.environ.setdefault("REQUESTS_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
import requests
from PIL import Image, ImageDraw

WORK = sys.argv[1] if len(sys.argv) > 1 else "work"
S = json.load(open(f"{WORK}/script.json"))
os.makedirs(f"{WORK}/img", exist_ok=True)
CRF = f"{WORK}/img/credits.json"
CR = json.load(open(CRF)) if os.path.exists(CRF) else {}
H = {"User-Agent": "LePtitCaroloBot/1.0"}

for sc in S["scenes"]:
    qs = sc.get("image_query")
    if not qs or os.path.exists(f"{WORK}/img/{sc['id']}.jpg"):
        continue
    qs = [qs] if isinstance(qs, str) else qs
    ok = False
    for q in qs:
        try:
            r = requests.get("https://api.openverse.org/v1/images/", headers=H, timeout=30,
                             params=dict(q=q, page_size=20, license_type="commercial")).json()
        except Exception as e:
            print("recherche échouée", q, e); continue
        for it in r.get("results", []):
            if (it.get("width") or 0) < 640:
                continue
            try:
                c = requests.get(f"https://api.openverse.org/v1/images/{it['id']}/thumb/?full_size=true", headers=H, timeout=60)
            except Exception:
                continue
            if c.status_code != 200 or len(c.content) < 30000:
                continue
            open(f"{WORK}/img/{sc['id']}.jpg", "wb").write(c.content)
            lic = f"CC {it['license'].upper()} {it.get('license_version') or ''}".strip()
            CR[sc["id"]] = {"credit": f"{(it.get('creator') or '?')[:28]}, {lic}", "title": it.get("title"),
                            "src": it.get("foreign_landing_url"), "query": q}
            ok = True
            break
        time.sleep(0.5)
        if ok:
            break
    print(sc["id"], "image trouvée" if ok else "AUCUNE image (fond sombre)")
json.dump(CR, open(CRF, "w"), ensure_ascii=False, indent=1)

# planche contact pour vérification visuelle
ids = [sc["id"] for sc in S["scenes"] if os.path.exists(f"{WORK}/img/{sc['id']}.jpg")]
if ids:
    sheet = Image.new("RGB", (330 * min(4, len(ids)), 290 * ((len(ids) + 3) // 4)), "white")
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(ids):
        im = Image.open(f"{WORK}/img/{i}.jpg").convert("RGB"); im.thumbnail((320, 240))
        x, y = (n % 4) * 330, (n // 4) * 290
        sheet.paste(im, (x, y)); d.text((x + 2, y + 246), f"{i} | {CR[i].get('query','')}"[:50], fill="black")
        d.text((x + 2, y + 262), (CR[i].get("title") or "")[:50], fill="gray")
    sheet.save(f"{WORK}/img/planche.jpg")
    print("Planche à vérifier :", f"{WORK}/img/planche.jpg")
