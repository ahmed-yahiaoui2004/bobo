# PROJECT.md — Plan du jeu BOBO

> Plan de référence du projet (miroir lisible du cahier `docs/BOBO_Cahier_de_Projet.pdf`).
> Toute évolution du plan nécessite l'accord de l'utilisateur (règle N6).
> L'avancement est suivi dans `PLAN.md` ; les règles de travail dans `AGENTS.md`.

---

## 1. Identité du projet

| | |
|---|---|
| **Titre / héros** | **BOBO** — le jeu s'appelle BOBO et le robot-lanterne s'appelle Bobo |
| **Genre** | Action-puzzle **lumière & ombres**, 2D vue de dessus, labyrinthe |
| **Moteur** | **Godot 4.7.2 stable**, GDScript, renderer `gl_compatibility` |
| **Plateformes** | PC (Windows) + Android, une seule base de code |
| **Écrans** | Responsive **paysage et portrait** (base 1280 × 720, étirement `canvas_items` / `expand`) |
| **Langues** | **Français + anglais** (détection auto + sélecteur dans les réglages) |
| **Contenu** | **3 mondes × 5 stages = 15 labyrinthes** |
| **Session** | Hors-ligne, sauvegarde locale (`user://save.json`), aucun compte, aucun serveur |
| **Dépôt** | `https://github.com/ahmed-yahiaoui2004/bobo` (public) — collaborateur invité : `ghanouyns` |
| **Dossier local** | `C:\Users\arima\Desktop\M1 gl\PA\projet\bobo` |
| **Origine** | Évolution autonome de l'idée « Robot Navigateur v2 — Neon Grid » (Python/Tkinter). A* sert au tap-to-move et à l'IA des chasseurs ; BFS/A* ne sont plus une obligation de gameplay. |
| **Dépôts existants** | `ghanouyns/robot-nav` et `ahmed-yahiaoui2004/gestion-robot_v2` restent **intacts** (règle N1). |

---

## 2. Gameplay

### 2.1 Boucle d'un stage
1. **Départ** — Bobo apparaît au point de départ d'un labyrinthe généré aléatoirement, plongé dans le noir.
2. **Exploration** — seule la lanterne de Bobo révèle murs et sol autour de lui ; la caméra suit Bobo de près ; hors de sa lumière, **noir total** (aucune mémoire, pas de mini-carte).
3. **Cœurs** — Bobo doit retrouver **tous les cœurs de lumière** (3 à 6 selon le stage), placés **aléatoirement** dans des impasses / recoins éloignés et espacés.
4. **Escalade** — chaque cœur ramassé rend les ombres plus dangereuses : les ennemis accélèrent et de nouveaux apparaissent loin de Bobo.
5. **Sortie** — quand tous les cœurs sont trouvés, le **portail de sortie** (placé à l'endroit le plus éloigné du départ) s'ouvre ; l'atteindre termine le stage.
6. **Déblocage** — un stage réussi débloque le suivant ; le monde suivant s'ouvre avec **3 stages terminés sur 5**.

### 2.2 Règles et paramètres

| Élément | Règle |
|---|---|
| Labyrinthe | Généré par algorithme **à chaque partie** (nouveau labyrinthe + nouveaux cœurs à chaque tentative) ; graine aléatoire (imposée dans les tests) |
| Algorithme | Labyrinthe parfait (creusement type *recursive backtracker*) + quelques boucles dans les grands labyrinthes pour permettre l'esquive |
| Taille | **Progressive** : ~21 × 15 cases (premier stage) → ~45 × 33 (dernier) |
| Cœurs de lumière | **3 à 6** selon le stage, placés au hasard dans des impasses / cellules éloignées et espacées ; **tous obligatoires** |
| Sortie | Cellule la plus éloignée du départ (distance BFS) ; **verrouillée** tant qu'il manque un cœur |
| Détecteur de proximité | Pulsation / vignette qui s'intensifie quand Bobo approche d'un cœur ; flèche discrète vers le cœur le plus proche après quelques secondes de recherche |
| Vies | **3 vies** par stage. Touché = −1 vie, brève invulnérabilité, recul ; **les cœurs déjà ramassés restent acquis**. 0 vie = stage échoué → réessayer (nouveau labyrinthe) |
| Flash | Onde de lumière (rayon ~3,5 cases) qui **étourdit 3 s et repousse** les ennemis ; recharge ~4 s (jauge HUD) |
| Mode furtif | Bobo **éteint sa lanterne** : vision minuscule, vitesse −15 %, mais les Chasseurs et Gardiens ne le détectent plus à distance (seulement au contact) ; bascule libre |
| Étoiles / score | **Pas d'étoiles** ; terminer débloque le stage suivant ; meilleur temps conservé à titre indicatif |
| Mode Laboratoire | **Non** |

### 2.3 Contrôles

| Action | PC | Mobile (tactile) | Manette |
|---|---|---|---|
| Se déplacer | Clic sur une case (chemin A*), ZQSD / WASD / flèches | Tap sur une case (A*) + joystick virtuel | Stick ou croix directionnelle |
| Flash | Espace ou E | Bouton « Flash » | A |
| Mode furtif | Maj ou F | Bouton « Furtif » | X |
| Pause | Échap | Bouton pause | Start |
| Plein écran | F11 / Alt + Entrée | — | — |

Le tap-to-move calcule le chemin avec **A*** sur la grille ; si un bloc mobile ou une porte modifie le chemin, l'itinéraire est recalculé.

### 2.4 Ennemis (IA)

| Ennemi | Comportement | Détection | Réponse de Bobo |
|---|---|---|---|
| **Patrouilleur** | Suit les couloirs, tourne aux intersections ; vitesse lente à moyenne | Contact | Esquiver, Flash |
| **Chasseur** | Poursuit Bobo avec **A*** dans les couloirs ; abandonne après ~3 s sans le voir et retourne patrouiller | Rayon ~6 cases | Flash, mode furtif, esquive |
| **Gardien** | Monte la garde autour d'un cœur (petite ronde) ; s'active quand Bobo approche | Courte portée autour du cœur | Flash, furtif, timing |

**Escalade** : à chaque cœur ramassé, la vitesse des ennemis augmente et un ennemi supplémentaire apparaît loin de Bobo (nombre de départ selon le stage).

### 2.5 Obstacles

| Obstacle | Comportement | Effet sur Bobo |
|---|---|---|
| **Pièges à pointes** | Dalles qui sortent et rentrent en rythme (avec pré-alerte lumineuse) | Toucher une pointe sortie = −1 vie |
| **Faisceaux laser** | Émetteurs muraux ; faisceaux qui s'allument et s'éteignent en rythme | Traverser un faisceau actif = −1 vie |
| **Blocs mobiles** | Blocs glissant sur un rail, bloquent les couloirs ; A* en tient compte | Bloquent le passage (pas de dégât) |
| **Portes + leviers** | Une porte ferme un couloir ; un levier à trouver dans le labyrinthe l'ouvre | Le levier ouvre la ou les portes associées |

---

## 3. Les 15 stages (3 mondes × 5)

Légende : **P** = Patrouilleur · **C** = Chasseur (A*) · **G** = Gardien. Valeurs de départ, ajustées pendant l'équilibrage.

| Monde | Stage | Taille | Cœurs | Ennemis | Nouveauté / obstacles |
|---|---|---|---|---|---|
| AUBE | 1-1 | 21 × 15 | 3 | — | Premiers pas dans le noir : labyrinthe seul, aucun ennemi |
| AUBE | 1-2 | 23 × 15 | 3 | 1 P | Les premiers rôdeurs : arrivée des Patrouilleurs |
| AUBE | 1-3 | 25 × 17 | 3 | 1 P + 1 C | Le chasseur : premier Chasseur (poursuite A*) |
| AUBE | 1-4 | 25 × 17 | 4 | 2 P + 1 C | Éteindre la lumière : découverte du mode furtif |
| AUBE | 1-5 | 27 × 19 | 4 | 2 P + 1 C | Pièges d'ombre : arrivée des pièges à pointes |
| CRÉPUSCULE | 2-1 | 29 × 21 | 4 | 2 P + 1 C + 1 G | Les gardiens : un Gardien défend un cœur |
| CRÉPUSCULE | 2-2 | 31 × 21 | 4 | 2 P + 1 C + 1 G | Engrenages : arrivée des blocs mobiles |
| CRÉPUSCULE | 2-3 | 33 × 23 | 5 | 2 P + 2 C + 1 G | Zone minée : pointes + chasseurs |
| CRÉPUSCULE | 2-4 | 35 × 25 | 5 | 3 P + 2 C + 1 G | Derrière la porte : portes + leviers |
| CRÉPUSCULE | 2-5 | 37 × 25 | 5 | 3 P + 2 C + 2 G | Le crépuscule : pointes, blocs et portes combinés |
| ÉCLIPSE | 3-1 | 39 × 27 | 5 | 3 P + 2 C + 2 G | Lignes de feu : arrivée des faisceaux laser |
| ÉCLIPSE | 3-2 | 41 × 27 | 5 | 3 P + 3 C + 2 G | Danse des ombres : lasers + blocs mobiles |
| ÉCLIPSE | 3-3 | 41 × 29 | 5 | 4 P + 3 C + 2 G | Le dédale : pointes + lasers + leviers |
| ÉCLIPSE | 3-4 | 43 × 31 | 6 | 4 P + 4 C + 2 G | Course contre l'ombre : tous les dangers, rythme accru |
| ÉCLIPSE | 3-5 | 45 × 33 | 6 | 5 P + 4 C + 3 G | Le Réveil de l'Ombre : final, toutes les mécaniques au maximum |

Chaque monde est introduit par une carte (nom, ambiance, nouveau mécanisme). La fin du monde 3 affiche un écran de fin et les crédits.

---

## 4. Direction artistique « Light and Shadow »

- **Clair-obscur** : nuit profonde, lumière chaude de la lanterne, halos doux, ombres marquées.
- **Lumières réelles Godot 2D** : `CanvasModulate` (nuit), `PointLight2D` (lanterne, flash, lasers, portail), `LightOccluder2D` sur les murs (ombres portées).
- **Noir total** hors de la lumière de Bobo ; lisibilité d'abord (dangers et cœurs ont une lueur reconnaissable).
- **Style** : géométrique et vectoriel lissé (suréchantillonnage ×3), cohérent PC + mobile.

### 4.1 Palette de référence

| Rôle | Couleur | Code |
|---|---|---|
| Fond / nuit | Bleu nuit profond | `#050816` → `#0B1230` |
| Sol | Bleu ardoise sombre | `#0C1530` |
| Murs | Bleu nuit + arêtes | `#16203F` / `#2C3E6B` |
| Bobo | Ivoire + lanterne ambre + halo cyan | `#E8F4FF` · `#FFC857` · `#00E5FF` |
| Cœurs de lumière | Or / ambre | `#FFD166` |
| Portail de sortie | Vert néon | `#38F5A5` |
| Ennemis d'ombre | Violet nuit + contour magenta + yeux blancs | `#1A0F2E` · `#FF3CAC` |
| Dangers | Rouge corail | `#FF5C7A` |

### 4.2 Éléments à produire (100 % scripts)

| Famille | Contenu |
|---|---|
| Personnages | Bobo (4 directions : repos, marche ×2, flash, furtif, dégât) · Patrouilleur · Chasseur · Gardien |
| Objets | Cœur de lumière (pulsation) · portail fermé/ouvert · levier · porte · piège à pointes (repos/sorti) · bloc mobile · émetteur laser + faisceau |
| Décors | Tuiles de sol (variantes) · murs avec bords/angles automatiques |
| Effets | Textures de halo (lanterne, flash) · particules (étincelles, poussière, ondes) · vignette · brouillard |
| Interface | Logo BOBO · icônes (vies, flash, furtif, cœurs, chrono, pause, son, cadenas) · boutons/panneaux · fonds d'écrans |
| Audio | ~20 SFX + 4 musiques en boucle (menu, mondes 1, 2, 3) · volumes réglables · bouton mute |

**Ordre de validation** : 1 Bobo → 2 Décor & palette → 3 Ennemis → 4 Objets → 5 Interface → 6 Ambiance en jeu → 7 Code.

---

## 5. Écrans et menus

1. **Titre** — logo BOBO animé, lumière de lanterne, boutons : Jouer, Réglages, Crédits, Quitter.
2. **Sélection des stages** — 3 sections (AUBE, CRÉPUSCULE, ÉCLIPSE) × 5 cartes ; verrouillage (cadenas), meilleur temps, total des stages terminés.
3. **Intro de monde** — carte de présentation (nom, ambiance, nouveau mécanisme), bouton Continuer.
4. **Stage (HUD)** — vies (3 cœurs), jauge de Flash, indicateur Furtif, compteur de cœurs `X / Y`, chrono, bouton Pause, détecteur de proximité (vignette + flèche).
5. **Pause** — Reprendre, Recommencer, Réglages, Retour au menu.
6. **Réglages** — langue FR/EN, volume musique, volume effets, plein écran, contrôles tactiles (auto/on/off), secousses d'écran.
7. **Stage réussi** — temps réalisé, record, vies restantes, boutons Suivant / Rejouer / Menu.
8. **Stage échoué** — « Éclipse totale », boutons Réessayer / Menu.
9. **Fin + crédits** — après le stage 3-5.

**Sauvegarde** `user://save.json` : `version`, `stages_termines`, `records` (meilleur temps par stage), `reglages` (langue, volumes, plein écran, tactile). Écriture atomique + relecture tolérante.

---

## 6. Architecture technique

```text
bobo/
├── project.godot · export_presets.cfg · README.md
├── assets/        sprites/ · audio/ · ui/
├── src/
│   ├── autoload/  Game.gd (état, progression) · Save.gd · Audio.gd · Loc.gd
│   ├── core/      Grid.gd · Pathfinder.gd (A*) · MazeGenerator.gd · GridMover.gd · Stage.gd
│   ├── actors/    Robot.gd · Sentinel.gd (Patrouilleur, Chasseur, Gardien)
│   │              Core.gd · ExitGate.gd · Spikes.gd · Laser.gd · MovingBlock.gd · Door.gd · Lever.gd
│   ├── ui/        Title · StageSelect · Hud · TouchControls · Pause · Settings
│   │              StageComplete · StageFailed · WorldIntro · Credits
│   └── fx/        Lighting.gd · Particles.gd · ScreenShake.gd
├── scenes/        Main.tscn · Title.tscn · StageSelect.tscn · Stage.tscn · UI/…
├── levels/        worlds.gd  (paramètres des 15 stages)
├── locales/       fr.csv · en.csv
├── tests/         run_tests.gd (tests automatiques headless)
├── tools/         art.py · gen_designs.py · gen_assets.py · gen_audio.py · gen_doc.py
├── docs/          BOBO_Cahier_de_Projet.pdf · designs/ · captures/
└── builds/        windows/BOBO.exe · android/BOBO.apk
```

### 6.1 Modules clés
- **MazeGenerator** : labyrinthe parfait (creusement) + quelques boucles dans les grands labyrinthes ; `RandomNumberGenerator` avec graine explicite.
- **Pathfinder** : A* sur la grille (déplacement au tap, Chasseurs) ; BFS pour distances/placement des cœurs et de la sortie.
- **Stage** : construit le labyrinthe selon les paramètres du stage, place cœurs et sortie, fait apparaître ennemis et obstacles.
- **Actors** : un script par entité (Bobo, sentinelles, cœurs, portail, pointes, lasers, blocs, portes, leviers).
- **Autoload** : `Game` (état, progression), `Save` (`user://save.json`), `Audio` (musique + SFX + mute), `Loc` (FR/EN).
- **UI responsive** : containers + ancres ; HUD en haut, joystick virtuel à gauche, boutons Flash/Furtif à droite ; grille recadrée selon le ratio.

### 6.2 Extensibilité (« possibilité d'améliorer plus tard »)
- Les **15 stages sont des données** (taille, cœurs, ennemis de départ, obstacles activés, coefficients) : ajouter un stage = ajouter une entrée dans `levels/worlds.gd`.
- Chaque entité (ennemi, obstacle, pouvoir) est un **script isolé** : ajouter = un script + une entrée dans le registre d'apparition.
- Générateurs `tools/` **reproductibles** : couleurs, tailles, sons modifiables en haut des scripts puis régénérés.
- `README.md` : « Comment ajouter un stage, un ennemi, un obstacle, une langue ».

---

## 7. Tests et critères d'acceptation

- **Générateur** : labyrinthe toujours connexe, tous les cœurs et la sortie accessibles, entités hors des murs — testé sur des centaines de labyrinthes par taille (graines variées).
- **A*** : chemins valides et optimaux sur grilles de test, jamais à travers un mur ou un bloc.
- **IA** : le Chasseur poursuit puis abandonne et retourne à sa ronde ; le mode furtif empêche la détection à distance ; le Flash étourdit et repousse.
- **Règles** : 3 vies, cœurs conservés après dégât, sortie verrouillée s'il reste un cœur, défaite à 0 vie, nouveau labyrinthe à chaque tentative.
- **Progression / sauvegarde** : stage réussi → suivant débloqué ; monde suivant à 3 stages / 5 ; sauvegarde relue au redémarrage.
- **Localisation** : aucune clé manquante FR/EN ; changement de langue immédiat.
- **Captures** : tous les écrans vérifiés en paysage et en portrait.
- **Builds** : `BOBO.exe` lancé sans erreur ; `BOBO.apk` validé (signature, manifeste) si compilé.
- **Performance** : 60 FPS sur PC, pas de fuite après 20 changements de stage.

---

## 8. Livrables

1. Dépôt public **`ahmed-yahiaoui2004/bobo`** : code Godot, générateurs, tests, README FR/EN, captures, ce cahier.
2. **`builds/windows/BOBO.exe`** (zip) — testé.
3. **`builds/android/BOBO.apk`** — best effort (templates + SDK Android nécessaires, autorisation utilisateur requise).
4. Invitation de **`ghanouyns`** comme collaborateur du dépôt `bobo`.

### Risques et replis

| Risque | Repli |
|---|---|
| Export APK impossible (SDK/templates/signature) | Livrer `.exe` + projet prêt à exporter + procédure Android |
| Téléchargements lourds (templates ~1 Go, SDK ~1-2 Go) non autorisés | Projet 100 % fonctionnel dans l'éditeur, export par l'utilisateur |
| Style généré par scripts plus géométrique qu'une illustration peinte | Parti pris assumé, validé design par design |
| Attentes « jeu professionnel » très larges | Cible : **vertical slice fini** (15 stages, menus, audio, sauvegarde, builds), pas un AAA |
| Un design ne plaît pas | Correction + nouvelle présentation avant intégration |
| Dérive du périmètre | Accord utilisateur + mise à jour de `PROJECT.md` et du PDF |

---

## 9. Documents liés

- `AGENTS.md` — règles de travail, interdits, sécurité, conventions.
- `PLAN.md` — étapes et sous-étapes, cases cochées, journal.
- `docs/BOBO_Cahier_de_Projet.pdf` — cahier de projet complet (généré par `tools/gen_doc.py`).
- `docs/designs/` — planches de design soumises à validation.
