"""Voix de secours GRATUITE (Microsoft Edge, voix belge) si ElevenLabs est indisponible.
Usage : python3 scripts/tts_secours.py work"""
import json, sys, os, subprocess, asyncio
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"], check=False)
import certifi
ca = "/root/.ccr/ca-bundle.crt"
if os.path.exists(ca):
    pem = open(ca).read()
    if pem.strip()[:200] not in open(certifi.where()).read():
        with open(certifi.where(), "a") as f: f.write("\n" + pem)
import edge_tts
WORK = sys.argv[1] if len(sys.argv) > 1 else "work"
S = json.load(open(f"{WORK}/script.json"))
texte = " ".join(sc["text"] for sc in S["scenes"])
asyncio.run(edge_tts.Communicate(texte, "fr-BE-GerardNeural", rate="+8%").save(f"{WORK}/voix.mp3"))
print("voix de secours ->", f"{WORK}/voix.mp3")
