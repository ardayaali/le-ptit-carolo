# Le P'tit Carolo 🌅⛰️
*Par un Carolo, pour les Carolos* — l'actu de Charleroi en 1 minute, chaque matin sur TikTok.

Chaque matin vers 6 h 35 (heure de Bruxelles), une tâche planifiée Claude :
1. cherche l'actu de Charleroi, écrit le script ;
2. génère la voix avec ElevenLabs ;
3. cale les sous-titres (Whisper), trouve des photos libres de droits, monte la vidéo 1080x1920 ;
4. l'envoie par mail, avec la légende TikTok, les sources et les crédits photos.

- `QUOTIDIEN.md` : la procédure suivie chaque matin
- `scripts/` : `align.py` (sous-titres), `images.py` (photos), `render.py` (montage), `tts_secours.py` (voix gratuite de secours)
- `assets/logo_source.html` : source des logos ; les PNG sont recréés automatiquement par `scripts/logos.js`
- `exemple/script_exemple.json` : format du script
