# Procédure quotidienne – Le P'tit Carolo

Tu produis la vidéo TikTok du jour (verticale, 35 à 42 s) sur l'actualité locale de **Charleroi**
(et communes voisines : Marcinelle, Gosselies, Jumet, Gilly, Montignies, Marchienne, Couillet, Châtelet, Fleurus, Courcelles...),
puis tu l'envoies par mail à l'adresse donnée dans la consigne de la tâche. Tu travailles seul : ne pose aucune question.

Dossier de travail : `work/` à la racine du dépôt (le créer). Toutes les commandes se lancent depuis la racine du dépôt.

## 0. Préparation (1 min)
```bash
mkdir -p work/img
pip install -q faster-whisper requests pillow
TZ=Europe/Brussels date "+%A %d %B %Y"   # date du jour
```

## 1. Recherche de l'actu (10 min max)
- Sources à lire (WebSearch + WebFetch, ou l'agent web-fetch) :
  L'Avenir (lavenir.net/regions/charleroi), Sudinfo / La Nouvelle Gazette (sudinfo.be, rubrique Charleroi),
  DH (dhnet.be/regions/charleroi), RTBF (rubrique Hainaut / Charleroi), Télésambre (telesambre.be),
  Ville de Charleroi (charleroi.be/actualites), Sporting Charleroi, Spirou Basket.
- Garde **4 sujets** (5 maximum) publiés dans les dernières 24-36 h ou qui concernent **aujourd'hui**. Varie les thèmes :
  ville / politique communale, mobilité / travaux / métro / TEC, économie / emploi, sport (Zèbres, Spirou), sortie ou info pratique.
- Chaque fait (chiffre, nom, date, lieu) doit venir d'une page que tu as **réellement lue**. Note l'URL.
- Faits divers : **jamais** de nom ou d'initiales de particulier (victime, suspect, témoin). Pas de détails sordides.
- Politique : ton neutre, pas d'opinion.
- S'il y a trop peu d'actu carolo, complète avec 1 sujet belge qui concerne directement les Carolos (« ce que ça change pour toi à Charleroi »).

## 2. Script → `work/script.json`
Même format que `exemple/script_exemple.json`. Structure :
1. `hook` (type `hook`) : texte « Ce qui t'attend ce <jour> <date> à Charleroi. » ; `title` = 2-3 lignes courtes (≤ 18 caractères chacune)
   qui résument les 2 sujets forts ; `chip` = « CE MATIN » ; `key` = « <Jour> <date> ».
2. 4 scènes sujet : type `photo` (avec `image_query` = 1 à 3 recherches en anglais ou français, lieux ou objets, jamais une personne)
   ou type `card` (fond sombre, `name` = titre court, `sub` = précision). Chaque scène : `src` (média), `keys` = 1 ou 2 encadrés
   (**≤ 30 caractères** chacun, couleurs `yellow` / `white` / `red` ; `red` seulement pour une mauvaise nouvelle), `loc` facultatif (ex. « Ville Basse · Charleroi »),
   `illus: true` si la photo n'est qu'une illustration.
3. `outro` (type `outro`) : « Abonne-toi au P'tit Carolo : l'actu de Charleroi, chaque matin. » ; keys `[["Par un Carolo, pour les Carolos", "yellow"]]`.
- **Total des textes : 85 à 110 mots.** Phrases courtes, tutoiement, ton carolo fier et direct, chiffres clés. Écris les nombres en chiffres.
- Les `id` des scènes : `hook`, `s1`, `s2`, `s3`, `s4`, (`s5`), `outro`.

## 3. Voix ElevenLabs → `work/voix.mp3`
- Outil `creative_generate_speech` : `prompt` = les textes de toutes les scènes, dans l'ordre, séparés par un espace ;
  `model_id` = `eleven_v4` ; `voice_id` = `j1qkMM79X5JLC4ZM86vA` ; **`generations_count` = 1**.
- Attends `poll_after_seconds` puis appelle `creative_get_flow_run_status` (flow_id + session_ids) jusqu'à `all_completed` ou `has_failures`.
- Télécharge `content_url` : `curl -sL -o work/voix.mp3 "<content_url>"`.
- **Ne relance jamais une génération** (chaque appel coûte des crédits). Si les outils ElevenLabs sont absents ou si la génération
  échoue : `python3 scripts/tts_secours.py work` (voix gratuite) et signale-le dans le mail.

## 4. Sous-titres, images, montage
```bash
python3 scripts/align.py work      # cale chaque mot sur la voix -> work/timeline.json (~20 s)
python3 scripts/images.py work     # photos libres de droits -> work/img/ + work/img/planche.jpg
```
- **Regarde `work/img/planche.jpg`** (outil Read). Supprime (`rm work/img/<id>.jpg`) toute image hors sujet, trompeuse,
  d'un autre pays, ou montrant une personne reconnaissable : la scène passera sur fond sombre, c'est très bien.
  Tu peux aussi changer `image_query` et relancer `images.py` (il ne retélécharge que les images manquantes).
```bash
python3 scripts/render.py work     # -> work/video.mp4 + work/controle.jpg (~2-3 min)
```
- **Regarde `work/controle.jpg`** : aucun texte ne doit déborder ni se chevaucher. Sinon raccourcis le `title` / les `keys`
  dans `script.json` et relance **seulement** `render.py` (ne régénère pas la voix : le texte parlé ne doit pas changer).

## 5. Envoi du mail (Gmail `send_message`)
- Objet : `Le P'tit Carolo – vidéo du <jour> <date>`
- Pièce jointe : `work/video.mp4` (mimeType `video/mp4`, filename `ptit_carolo_<AAAA-MM-JJ>.mp4`), via une référence de fichier
  `sha256:<empreinte>:<chemin absolu>` (empreinte : `sha256sum work/video.mp4`). Taille < 25 Mo.
- Corps (texte simple, en français) :
  1. « Ta vidéo du jour est prête. Relis-la avant de publier. »
  2. **Légende TikTok proposée** (1-2 phrases + `#charleroi #carolo #actu #belgique #pourtoi`).
  3. Le texte lu par la voix.
  4. **Sources** : titre + URL de chaque article utilisé.
  5. Crédits photos (contenu de `work/img/credits.json` : auteur, licence, lien).
  6. « Rappel : coche l'option "Contenu généré par IA" sur TikTok. » + voix utilisée (ElevenLabs ou voix de secours).
- Ne publie rien ailleurs, ne pousse rien sur GitHub.

## En cas de blocage
Envoie quand même un mail « Le P'tit Carolo – problème du jour » qui explique simplement ce qui a bloqué, avec le script s'il existe.
