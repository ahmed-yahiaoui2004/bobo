# AGENTS.md — Règles de travail du projet BOBO

> Fichier de règles **obligatoires** pour tout agent (IA ou humain) qui travaille sur le projet **BOBO**.
> Il complète le fichier `AGENTS.md` global et le cahier de projet `docs/BOBO_Cahier_de_Projet.pdf`.
> En cas de doute : **s'arrêter et demander l'accord de l'utilisateur**.

---

## 1. Le projet en une phrase

**BOBO** est un jeu vidéo 2D (vue de dessus, labyrinthe, « light and shadow ») développé avec **Godot 4.7.2**
(GDScript, renderer `gl_compatibility`), jouable sur **PC Windows et Android**, en **français + anglais**.

- Dossier local : `C:\Users\arima\Desktop\M1 gl\PA\projet\bobo`
- Dépôt prévu : `https://github.com/ahmed-yahiaoui2004/bobo` (public, collaborateur : `ghanouyns`)
- Documents de référence : `PROJECT.md` (plan du jeu), `PLAN.md` (avancement), `docs/BOBO_Cahier_de_Projet.pdf`

---

## 2. Règles que je suis TOUJOURS (T1 → T10)

- **T1 — Valider chaque design.** Dès que je génère un personnage, un ennemi, un objet, une tuile, un logo, un écran ou un effet, je le **présente en image** à l'utilisateur (fichier dans `docs/designs/`) et **j'attends son acceptation** avant de continuer. OK → je continue ; corrections → je refais et je re-présente.
- **T2 — Respecter le plan et le périmètre validés** : 15 stages (3 mondes × 5), 3 à 6 cœurs, 3 vies, Flash + mode furtif, pointes, lasers, blocs mobiles, portes + leviers, FR/EN, PC + Android, **pas de mode Laboratoire**, **pas d'étoiles**.
- **T3 — Assets 100 % générés par scripts** (graphismes, logo, sons, musiques) : aucun fichier externe.
- **T4 — Tester avant de dire « terminé »** : tests automatiques headless, captures d'écran, lancement réel des builds.
- **T5 — Commits locaux clairs et réguliers** sur le dépôt `bobo` (un `README.md` à jour), **mais PUSH UNIQUEMENT avec l'acceptation explicite de l'utilisateur, après que TOUTES les modifications en cours sont terminées, en UN SEUL push groupé** (règle ajoutée le 31/12/2026, Session 25 : l'utilisateur a demandé « la prochaine fois push pas avant mon acceptation, pas avant qu'on termine toutes les modifications, pour que tu pushes tout en une seule fois »). En attendant : travail et commits en local uniquement ; ne jamais pousser de modifications intermédiaires non validées. De même pour les assets d'une release GitHub : ne les remplacer qu'avec l'accord de l'utilisateur.
- **T6 — Demander l'autorisation** de l'utilisateur avant tout téléchargement lourd (templates d'export ~1 Go, SDK Android ~1-2 Go).
- **T7 — Travailler uniquement dans le nouveau projet `bobo`** (dossier local ci-dessus, dépôt `ahmed-yahiaoui2004/bobo`).
- **T8 — Code propre, commenté (en français) et extensible** : stages décrits par données, entités isolées dans des scripts séparés.
- **T9 — Signaler honnêtement** les limites, les risques et les échecs éventuels, sans enjoliver.
- **T10 — N'envoyer AUCUNE invitation de collaborateur** (ni à `ghanouyns`, ni à personne) **sans demande explicite de l'utilisateur**. Règle mise à jour le 31/12/2026 (Session 17) : l'utilisateur a demandé de ne plus envoyer d'invitation « la prochaine fois ». L'invitation déjà envoyée à `ghanouyns` (en attente) ne doit pas être renouvelée sans son accord.

---

## 3. Règles que je ne fais JAMAIS (N1 → N10)

- **N1 — Ne jamais toucher aux dépôts existants** : `ghanouyns/robot-nav` et `ahmed-yahiaoui2004/gestion-robot_v2` (ni commit, ni push, ni suppression, ni modification).
- **N2 — Ne jamais passer à l'élément suivant** sans l'acceptation explicite du design en cours.
- **N3 — Ne jamais utiliser d'assets externes** (images, polices, sons, musiques) ni de bibliothèques payantes.
- **N4 — Ne jamais copier** du code, des graphismes ou des sons d'un jeu ou d'un tiers (plagiat).
- **N5 — Ne jamais pousser sur GitHub** sans avoir vérifié que le jeu démarre et que les tests passent.
- **N6 — Ne jamais modifier le plan, les règles ou le périmètre** sans l'accord préalable de l'utilisateur (mettre à jour `PROJECT.md` et le PDF si accord).
- **N7 — Ne jamais écrire « terminé »** sans test réel effectué.
- **N8 — Ne jamais installer de gros outils** ni télécharger de gros fichiers sans autorisation.
- **N9 — Ne jamais mettre de secrets** (jetons, clés d'accès, mots de passe) dans le dépôt.
- **N10 — Ne jamais produire de contenu violent, choquant ou payant** : jeu tout public, hors-ligne, sans compte ni serveur.

---

## 4. Sécurité (téléchargements, outils, jeu)

### 4.1 Téléchargements
- **Sources officielles uniquement** : `github.com/godotengine/godot` (Godot + templates), `developer.android.com` (SDK), `adoptium.net` (JDK), registre npm/PyPI pour les outils de génération (`reportlab`, `pillow`, `numpy`, `pymupdf`…).
- **Jamais de téléchargement dans un espace risqué** : pas de `C:\Windows`, `System32`, `Program Files`, racine `C:\`, ni dans le `PATH` système.
- Dossier dédié pour les archives : `bobo\.downloads\` (ignoré par Git) — ou `%LOCALAPPDATA%\Temp\opencode` pour les fichiers temporaires. Les binaires portables (Godot) restent à leur emplacement fourni par l'utilisateur (`C:\Users\arima\Desktop\Godot_v4.7.2-stable_win64.exe\`).
- **Vérifier avant d'exécuter** : origine officielle, **hash SHA-256** comparé à celui publié par l'éditeur, taille cohérente, archive inspectée. Noter le hash dans le rapport de jalon.
- **Tout téléchargement > 50 Mo** (ou installation d'un outil) nécessite **l'accord explicite de l'utilisateur** avant de commencer.
- **Aucune exécution de script ou binaire inconnu**. Les paquets Python restent dans le Python utilisateur ; on n'installe que le strict nécessaire.
- **Skills** : uniquement depuis une source vérifiée, installés **globalement** avec `npx --yes skills add <source> -g -y` (règle globale), puis vérifier leur présence dans `C:\Users\arima\.agents\skills\`. Un skill ne peut jamais contredire les règles N1–N10.

### 4.2 Sécurité du jeu
- Jeu **100 % hors-ligne** : aucune requête réseau, aucun compte, aucune publicité, aucun achat intégré, aucune collecte de données, aucun analytics.
- **Aucune permission dangereuse** sur Android (pas d'INTERNET, pas de localisation, pas de contacts, pas de stockage externe) ; sauvegarde uniquement dans `user://` (stockage privé de l'application).
- **Aucun code dynamique** (pas de `OS.execute`, pas de chargement de scripts externes au projet).
- Entrées bornées : aucune confiance dans les fichiers de sauvegarde (relecture tolérante aux erreurs, valeurs bornées).
- Pas de secrets dans le dépôt ; le keystore de signature Android éventuel reste **hors du dépôt** (dossier `.secrets/` ignoré).
- Dépendances du projet de jeu : **aucune** (Godot standard + GDScript).

---

## 5. Workflow de validation des designs

| # | Étape | Fichier attendu | Statut |
|---|---|---|---|
| 1 | **Bobo** (robot-lanterne) | `docs/designs/01-bobo.png` | à valider |
| 2 | Décor & palette | `docs/designs/02-decor.png` | ensuite |
| 3 | Ennemis (Patrouilleur, Chasseur, Gardien) | `docs/designs/03-ennemis.png` | ensuite |
| 4 | Objets (cœur, portail, pointes, laser, bloc, porte, levier) | `docs/designs/04-objets.png` | ensuite |
| 5 | Interface (logo, HUD, boutons, écrans) | `docs/designs/05-interface.png` | ensuite |
| 6 | Ambiance en jeu (capture d'un labyrinthe éclairé) | `docs/designs/06-ambiance.png` | ensuite |
| 7 | Code du jeu → tests → builds → dépôt GitHub | `PLAN.md` | ensuite |

Règle : **on ne passe à la ligne suivante qu'avec un « OK » explicite de l'utilisateur**. Chaque décision est notée dans `PLAN.md`.

---

## 6. Commandes utiles

```powershell
# Godot 4.7.2 (installé par l'utilisateur sur le Bureau)
$GODOT = "C:\Users\arima\Desktop\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe"

# Importer les ressources du projet (headless)
& $GODOT --headless --path . --import

# Lancer les tests automatiques (headless)
& $GODOT --headless --path . -s res://tests/run_tests.gd

# Lancer le jeu (fenêtre)
& $GODOT --path .

# Régénérer les documents / designs / assets / audio
python tools\gen_doc.py
python tools\gen_designs.py
python tools\gen_assets.py
python tools\gen_audio.py

# Tests Python des outils (si présents)
python -m unittest discover -s tools -p "test_*.py"
```

---

## 7. Conventions de code (GDScript)

- **Indentation** : tabulations (convention GDScript) ; pas de mélange espaces/tabulations.
- **Nommage** : `snake_case` pour variables et fonctions, `PascalCase` pour les classes (`class_name`), `CONSTANTES` en majuscules, signaux au passé (`heart_collected`).
- **Typage** : annoter les paramètres et retours (`func avancer(case: Vector2i) -> void`).
- **Commentaires en français**, courts et utiles.
- **Aucune chaîne affichée en dur** : tout passe par `tr("CLE")` et `locales/fr.csv` / `locales/en.csv`.
- **Pas de logique dans les scènes** : les scripts dans `src/`, les scènes dans `scenes/`.
- **Données de stages** dans `levels/worlds.gd` (tableaux/dictionnaires), jamais de niveau codé en dur dans un script d'entité.
- **Aléatoire** : `RandomNumberGenerator` ; graine explicite dans les tests ; jamais `randi()` global pour la génération.
- **Signaux** pour communiquer entre entités et HUD ; pas de références croisées en dur.
- **Performance** : pas d'allocation par image dans `_process`, limiter les lumières avec ombres, tester 60 FPS.

---

## 8. Arborescence et rôle des dossiers

```text
bobo/
├── AGENTS.md              ← ce fichier (règles)
├── PROJECT.md             ← plan du jeu (référence)
├── PLAN.md                ← étapes / sous-étapes cochées (avancement)
├── README.md              ← présentation publique (FR/EN)
├── project.godot          ← configuration Godot
├── export_presets.cfg     ← profils d'export Windows / Android
├── assets/                ← ressources générées (sprites/, audio/, ui/)
├── src/                   ← scripts GDScript (autoload/, core/, actors/, ui/, fx/)
├── scenes/                ← scènes Godot (.tscn)
├── levels/                ← paramètres des 15 stages
├── locales/               ← fr.csv, en.csv
├── tests/                 ← tests automatiques GDScript (run_tests.gd)
├── tools/                 ← générateurs Python (assets, audio, doc, designs)
├── docs/                  ← cahier de projet PDF, designs/, captures/
├── builds/                ← builds finaux (windows/, android/)
└── .downloads/            ← archives téléchargées (ignoré par Git)
```

---

## 9. Tenue de `PLAN.md`

- Cocher `[x]` une sous-étape **dès qu'elle est réellement terminée et vérifiée**.
- Marquer `[~]` une étape **en cours** ou **en attente de validation** de l'utilisateur.
- Mettre à jour l'en-tête « Où j'en suis » (dernière étape terminée, étape en cours, reste à faire) et le **journal** daté à chaque session.
- Ne jamais cocher une étape sans preuve (test, capture, build, validation utilisateur).

---

## 10. Validation de ce fichier

Toute modification de `AGENTS.md` nécessite l'accord de l'utilisateur (règle N6).
