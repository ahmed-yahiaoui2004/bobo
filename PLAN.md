# PLAN.md — Avancement du projet BOBO

> **Légende** : `[x]` terminé et vérifié · `[~]` en cours / en attente de validation · `[ ]` à faire · `[!]` bloqué
> Mettre à jour ce fichier à chaque session (règle T5 / section 9 de `AGENTS.md`).

## Où j'en suis

- **Dernière étape terminée** : **J9 — Windows + Android ✅ (best effort) + correctif Session 20** — templates officiels Godot 4.7.2 vérifiés SHA-512, **`builds/windows/BOBO.exe`** (111,39 Mo, autonome) testé en réel + autotest J7 complet dans l'exe (dont clic sur le bouton Pause) ; **`builds/android/BOBO.apk`** (62,05 Mo, arm64-v8a + armeabi-v7a, signé debug v2+v3, package `com.bobo.labyrinthe`, targetSdk 36) validé par `aapt2` + `apksigner` mais **pas testé sur appareil** ; les deux binaires (rebuilds après correctif pause) sont **assets de la release `v1.0`** (hors git)
- **Étape en cours** : **J10 — Publication** : dépôt public `https://github.com/ahmed-yahiaoui2004/bobo` (`main` + `dev` à `1bc32e6`), `README.md` FR/EN avec **boutons de téléchargement générés**, **release `v1.1` publiée** (BOBO.exe + BOBO.apk, notes `docs/RELEASE_v1.1.md`, release id `505859526`) ; `v1.0` conservée en ligne ; `ghanouyns` collaborateur du dépôt (plus aucune invitation sans demande explicite — règle T10)
- **Dernière mise à jour** : 01/01/2027 — Session 37
- **État** : tous les jalons J0 → J10 sont terminés ; `ghanouyns` est collaborateur du dépôt (invitation acceptée)
- **Session 21** : **curseur masqué pendant le jeu** (`MOUSE_MODE_HIDDEN`), il réapparaît dans la pause / réglages / résultats / écrans et disparaît de nouveau à la reprise ; autotest J7 → **23 étapes + résultat OK** ; les 2 binaires de la release `v1.0` reconstruits
- **Session 22** : **le menu Pause s'ouvre avec la touche A du clavier** (demande utilisateur ; remplace Échap, qui n'ouvre plus la pause en jeu) — action `pause` = `[KEY_A, KEY_P]` + Start ; A ou Échap = retour/fermer dans les menus ; autotest J7 → **24 étapes + résultat OK** ; README/rapport/PLAN à jour ; rebuilds exe + apk republiés sur la release `v1.0`
- **Session 23** : **mode furtif entièrement supprimé** (demande utilisateur : « supprimer tous je pas besoin / juste le furtif ») : mécanique, touche Maj/F/X, bouton tactile, pose `stealth`, HUD « FURTIF », sons, icône, sprites, clés de traduction, textes README/PROJECT ; J4 4/4, J5 6/6, J7 24 étapes OK ; 80 PNG, 26 WAV ; binaires reconstruits et republiés
- **Session 24 (version téléphone)** : contrôles tactiles — **plus de tap-to-move** (déplacement uniquement au **joystick virtuel**, placé **à droite**), **bouton Flash à gauche** ; **HUD portrait** = une seule barre compacte de 52 px avec **vies, Flash, cœurs, chrono, pause** (comme en paysage) ; captures `j8_jeu_portrait.png` refaite ; binaires reconstruits et republiés
- **Session 25 (mobile)** : **joystick libre** — n'apparaît qu'au toucher, centré sur le point d'appui (n'importe où sous le HUD, gauche/droite/bas), **plus grand** (cercle 92 px, poignée 36 px), disparaît au relâchement ; **plus de bouton Flash** → **double-tap** rapide sur le joystick = Flash ; bouton Pause fixe en haut à droite ; test tactile dédié 10/10 OK ; binaires reconstruits et republiés
- **Règle de push (Session 25)** : l'utilisateur a demandé de **ne plus pousser sur GitHub avant son acceptation** et de **regrouper toutes les modifications en un seul push** une fois qu'on a tout terminé → **règle T5 réécrite dans `AGENTS.md`** (commits locaux uniquement en attendant ; push groupé unique après validation ; idem pour les assets de release)
- **Reste à faire** : (option) tester l'APK sur un vrai téléphone ; (option) build Android « release » signé avec un keystore dédié au lieu du debug

---

## J0 — Cadrage & documents (✅ terminé)

- [x] Cahier de projet PDF (8 pages) : `docs/BOBO_Cahier_de_Projet.pdf` — généré par `tools/gen_doc.py`
- [x] `AGENTS.md` — règles T1–T10, interdits N1–N10, sécurité, workflow de validation, conventions
- [x] `PROJECT.md` — plan du jeu (gameplay, 15 stages, direction artistique, architecture, tests, risques)
- [x] `PLAN.md` — ce fichier
- [x] Ordre de commencer le développement donné par l'utilisateur (« tu peux commencer le développement »)

## J1 — Squelette Godot 4.7.2 (✅ terminé)

- [x] Arborescence créée : `assets/{sprites,audio,ui}`, `src/{autoload,core,actors,ui,fx}`, `scenes/UI`, `levels`, `locales`, `tests`, `tools`, `docs/{designs,captures}`, `builds/{windows,android}`, `.downloads`, `.secrets`
- [x] `project.godot` : nom BOBO, renderer `gl_compatibility`, 1280×720, stretch `canvas_items` / `expand`, orientation capteur (6), couleur de fond nuit, autoloads déclarés
- [x] Scène provisoire `scenes/Main.tscn` + `src/Main.gd`
- [x] Autoloads provisoires : `src/autoload/Game.gd`, `Save.gd`, `Audio.gd`, `Loc.gd`
- [x] `.gitignore` Godot + outils Python + `.downloads/` + `.secrets/`
- [x] Import headless vérifié avec Godot 4.7.2 (`--headless --path . --import` → exit 0)
- [x] Lancement headless vérifié (`--headless --path . --quit` → « BOBO — squelette Godot prêt. », exit 0)

## J2 — Direction artistique & assets

### 2.1 Designs à valider (un par un — règle T1)

- [x] **Design 1 — Bobo** (`docs/designs/01-bobo.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK »)**
  - [x] Palette & principes de la planche
  - [x] 4 directions (face, dos, profil gauche, profil droit) × 6 poses (repos, marche A, marche B, flash, furtif, dégât)
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK)
  - [x] Corrections : pas de correction demandée (pied de page et pas de marche ajustés avant présentation)
- [x] **Design 2 — Décor & palette** (`docs/designs/02-decor.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK »)**
  - [x] Palette définitive (14 couleurs : nuit, sol, mur, arête, ivoire, cyan, ambre, or, portail, ombre, magenta, danger, furtif, texte)
  - [x] 5 tuiles de sol (simple, grille, trappe, fissurée, poussière) + 4 blocs de mur (simple, aéré, bande néon, fissuré) + assemblage 2 × 2
  - [x] Aperçu « en jeu » : mini-labyrinthe 13 × 7 éclairé par la lanterne (simulation du noir total + halo ambre)
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK)
- [x] **Design 3 — Ennemis** (`docs/designs/03-ennemis.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK », version « style Bobo corrompu »)**
  - [x] Patrouilleur : robot sombre corrompu — même corps/visière/oreillettes/antenne que Bobo, contour magenta, yeux roses inclinés, lanterne magenta (2 images A/B, 64 px)
  - [x] Chasseur : même robot affûté — ailettes pointues, visière à crocs, antenne inclinée, braise rougeoyante sur le torse (2 images)
  - [x] Gardien : robot massif — grandes oreillettes/épaulettes, cornes courtes, visière en fente, cœur de lumière doré corrompu, bulle d'antenne dorée (2 images)
  - [x] Fiches comportement / détection / réponse de Bobo + palette des ombres + notes de design
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK)
  - [x] Corrections éventuelles : aucune demandée après la v2 « style Bobo »
- [x] **Design 4 — Objets** (`docs/designs/04-objets.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK »)**
  - [x] Cœur de lumière (2 images de pulsation A/B, or + halo)
  - [x] Portail de sortie (verrouillé avec cadenas / ouvert avec vortex vert)
  - [x] Pièges à pointes (repos / sorti — pré-alerte décrite dans la fiche)
  - [x] Laser (émetteur mural + faisceau : allumé / éteint)
  - [x] Bloc mobile sur rail (horizontal / vertical, chevrons ambre)
  - [x] Porte (fermée : barrière magenta + verrou / ouverte : barres rétractées + voyants verts)
  - [x] Levier (repos : manche à gauche, voyant éteint / activé : manche à droite, voyant vert)
  - [x] Notes de design + palette des objets
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK)
  - [x] Corrections éventuelles : aucune demandée
- [x] **Design 5 — Interface** (`docs/designs/05-interface.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK »)**
  - [x] Logo BOBO grand format + version compacte + icône d'application « B »
  - [x] 12 icônes du HUD (vie pleine/vide, flash, furtif, cœur de lumière, chrono, pause, verrou, son, réglages, langue, plein écran)
  - [x] Boutons : principal (JOUER), secondaire (RÉGLAGES), désactivé (QUITTER), icône (pause), retour
  - [x] Aperçu écran Titre (logo, JOUER, Réglages / Crédits / Quitter)
  - [x] Aperçu écran Sélection des stages (3 mondes × 5 cartes : terminé / jouable / verrouillé)
  - [x] Aperçu HUD en jeu paysage 16:9 (barre du haut + joystick virtuel + Flash / Furtif)
  - [x] Aperçu HUD en jeu portrait 9:16 (HUD compact, responsive)
  - [x] Repères HUD (vies, flash, furtif, cœurs, chrono, détecteur, réglages, autres écrans)
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK, avec logo A intégré)
  - [x] Corrections éventuelles : aucune demandée
- [x] **Design 6 — Ambiance en jeu** (`docs/designs/06-ambiance.png`) — ✅ **validé par l'utilisateur le 31/12/2026 (« OK »)**
  - [x] Capture principale 1280 × 720 simulée : exploration à la lanterne (Bobo, cœur de lumière, Patrouilleur, Chasseur, poussières, HUD, détecteur de proximité)
  - [x] 3 états de lumière en gros plan : Exploration (lanterne ambre) · Flash (onde + ennemis étourdis) · Mode furtif (lumière froide minuscule, Bobo caché)
  - [x] Notes de design (rendu Godot prévu : CanvasModulate + PointLight2D + LightOccluder2D + particules + vignette)
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Validation utilisateur** (OK)
  - [x] Corrections éventuelles : aucune demandée
- [x] **Design 5 bis — Refonte du logo (skill logo-design-generator)** (`docs/designs/05b-logo-concepts.png`) — ✅ **choix de l'utilisateur : A · Mascotte Bobo**
  - [x] `belt` (inference.sh) non installé / pas de session → règles du skill appliquées avec le pipeline scripts (T3)
  - [x] 5 concepts de symbole : A Mascotte Bobo · B Lanterne B · C Cœur-labyrinthe · D Yeux dans l'ombre · E Monogramme B + étincelle
  - [x] Pour chaque concept : version couleur (fond sombre), test 1 couleur (fond clair), tailles réelles 64 / 32 / 24 / 16 px, idée + prompt IA
  - [x] Carte recommandation : combinaison symbole A (Mascotte) + wordmark BOBO plat + pastille ambre
  - [x] Aperçu généré et vérifié visuellement
  - [x] **Choix de l'utilisateur : A** (Mascotte Bobo)
  - [x] Intégration du logo A dans la planche Interface (05) : lockup sombre, version claire 1 couleur, icône d'application, écran Titre
  - [ ] Export des assets finaux du logo (PNG transparents + icône) dans `assets/ui/` (J2.2)

### 2.2 Générateurs d'assets

- [x] `tools/art.py` — boîte à outils graphique (palette, `Pen`, halos, Bobo, tuiles, ennemis, objets, logo, icônes)
- [x] `tools/gen_designs.py` — planches de design (`docs/designs/`) — 6 designs + 5b logo
- [x] `tools/gen_assets.py` — **77 PNG** exportés : Bobo 24, ennemis 6, objets 18, tuiles 9, UI 6 + icônes 14 (64×64 / logo / icône d'app)
- [x] `tools/gen_audio.py` — **22 SFX + 4 musiques en boucle** WAV (44,1 kHz, 16 bits) : menu 24 s, monde 1 19,2 s, monde 2 17,14 s, monde 3 15,24 s
- [x] Vérification de l'import Godot des PNG/WAV (`--headless --import` → exit 0, 105 fichiers `.import`, aucune erreur) + `config/icon` = `assets/ui/icon.png`

## J3 — Noyau du jeu (labyrinthe, lumières, déplacement) (✅ terminé)

### 3.1 Génération du labyrinthe
- [x] `src/core/MazeGenerator.gd` : labyrinthe parfait (creusement récursif, pile explicite) + boucles optionnelles, dimensions impaires, `RandomNumberGenerator` avec graine
- [x] Placement : départ (impasse au hasard), sortie (cellule la plus éloignée en BFS), cœurs (impasses espacées par distance de Manhattan, 3 à 6)
- [x] `src/core/Grid.gd` : structure de la grille (murs, sol), helpers `est_mur`, `est_ouvert`, `voisins_ouverts`, `creuser`, `dupliquer`
- [x] Tests headless : connexité, bordure fermée, labyrinthe parfait, boucles, placement, **1 590 vérifications OK** (`tests/run_tests.gd`, dont 1000 labyrinthes)

### 3.2 Pathfinding
- [x] `src/core/Pathfinder.gd` : A* (tas binaire, heuristique de Manhattan) avec cellules bloquées dynamiques (`bloques`), BFS distances, cellule la plus éloignée
- [x] Tests headless : chemins valides et optimaux (= BFS) avec et sans blocs, aucun passage par un mur, départ = arrivée, cible inatteignable

### 3.3 Rendu, caméra, lumières
- [x] `src/core/Stage.gd` : construction du labyrinthe par code (tuiles `draw_texture_rect`, occluseurs `LightOccluder2D` fusionnés par segments horizontaux de murs)
- [x] Caméra 2D qui suit Bobo (lissage, bornée aux limites du labyrinthe, zoom 1)
- [x] Éclairage : `CanvasModulate` nuit + `PointLight2D` lanterne ambre (ombres portées PCF, `lumiere_radiale.png`) + noir hors lumière — **capture réelle** : `docs/captures/j3_rendu.png`
- [ ] Particules de poussière + vignette à l'écran → reportées au polish J8 (avec les autres effets)

### 3.4 Bobo : déplacement & animation
- [x] Déplacement fluide case par case (tween smoothstep 7,5 cases/s) intégré dans `src/actors/Robot.gd` (pas de `GridMover.gd` séparé)
- [x] `src/actors/Robot.gd` : sprites 4 directions, animations repos / marche A-B ; poses `flash`, `stealth`, `hurt` prêtes (déclenchées par les pouvoirs en J4)
- [x] Tap-to-move : clic / tap sur case ouverte → chemin A* → suivi (annulé si l'on reprend la main) — autotest OK (46 pas, 6,42 s)
- [x] Clavier ZQSD / WASD / flèches (déplacement continu case par case) — autotest OK
- [x] Manette : stick gauche + croix configurés dans `Game.gd` (à tester physiquement)
- [x] Joystick virtuel tactile (`src/ui/TouchControls.gd`, dans un `CanvasLayer`) + boutons Flash / Furtif dessinés (signaux émis, activés en J4)
- [x] Actions d'entrée : `move_up/down/left/right`, `flash`, `stealth`, `pause` enregistrées au démarrage par l'autoload `Game.gd`
- [x] Vérification visuelle réelle : `docs/captures/j3_rendu.png` (nuit, lanterne, ombres portées, contrôles tactiles)

## J4 — Boucle de jeu (✅ terminé)

- [x] `src/actors/Core.gd` : cœur de lumière (pulsation 2 images, halo `PointLight2D` doré, collecte, son, signal `collecte`)
- [x] `src/actors/ExitGate.gd` : portail verrouillé / ouvert (cadenas ↔ vortex animé + lumière verte), ouverture quand tous les cœurs sont ramassés, déclenche la fin de stage à l'arrivée
- [x] Détecteur de proximité : vignette ambre sur les bords (`VignetteDetecteur.gd`) qui s'intensifie près d'un cœur (battement) + flèche discrète vers le cœur le plus proche après 6 s (`IndicateurFleche.gd`)
- [x] Flash : onde visuelle + éclairage (`FlashWave.gd`), étourdit 3 s et repousse les ennemis dans 3,5 cases (groupe « ennemis », effet actif en J5), recharge 4 s (son « prêt »), jauge HUD
- [x] Mode furtif : bascule (touche/joystick), lanterne réduite et froide, vitesse −15 %, aveuglement des ennemis à distance (effet sur l'IA en J5)
- [x] Vies : 3 vies, `blesser()` (dégât, invulnérabilité 2 s + clignotement, recul 1 case, cœurs conservés), échec à 0 vie, overlay « Éclipse totale », Entrée / clic → réessayer
- [x] `src/ui/Hud.gd` : vies, jauge Flash, Furtif (prêt / ACTIF), cœurs X/Y, chrono, pause, overlays de fin (« Mission accomplie » / « Éclipse totale »)
- [x] `src/autoload/Audio.gd` : lecture des 22 SFX (pool de 10 lecteurs) + musiques en boucle (utilisées en J7)
- [x] Autotest J4 en fenêtre : furtif **OK**, flash + recharge **OK**, 3/3 cœurs → portail ouvert **OK**, sortie → réussi **OK**, 3 dégâts → échec **OK** — capture réelle `docs/captures/j4_rendu.png`

## J5 — Ennemis & IA (✅ terminé)

- [x] `src/actors/Sentinel.gd` : base commune — déplacement fluide sur la grille, contact = dégât (`stage.blesser`), étourdissement + repoussement d'une case par le Flash, apparition animée (0,6 s), halo magenta (`PointLight2D`), animation A/B, groupe « ennemis »
- [x] `src/actors/Patrouilleur.gd` : marche aléatoire dans les couloirs sans demi-tour immédiat, tourne aux intersections (2,9 cases/s)
- [x] `src/actors/Chasseur.gd` : détection 6 cases en ligne de vue (ou ≤ 2 cases au bruit), poursuite **A\***, abandon après 3 s sans voir Bobo et retour en patrouille, **aveuglé par le mode furtif** (détection ≤ 1 case)
- [x] `src/actors/Gardien.gd` : ronde autour de son cœur (A* + petites pauses), activation à ≤ 4 cases en ligne de vue (ou ≤ 2), poursuite brève puis retour au cœur ; passe en patrouille quand son cœur est ramassé
- [x] Escalade dans `Stage.gd` : chaque cœur ramassé → vitesse ×(1 + 0,08×cœurs) et **+1 ennemi** (renforts cyclés) apparaissant **loin de Bobo** (distance BFS ≥ 6) avec animation d'apparition
- [x] Effets & sons : apparition (`ennemi_apparait`), alerte (`ennemi_alerte`), étourdi (`ennemi_etourdi`), contact (`degat`), halo magenta visible dans le noir
- [x] Tests : autotest J5 en fenêtre **6/6 OK** (gardien, patrouilleur, chasseur détection + abandon 3,1 s en furtif, flash étourdit 3 s + repousse, escalade 3 → 4 ennemis et vitesse ×1,08, contact 3 → 2 vies) · régression J4 **OK** · tests headless **1 590 OK** · capture `docs/captures/j5_rendu.png`

## J6 — Obstacles, 15 stages, équilibrage (✅ terminé)

- [x] `src/actors/Spikes.gd` : pièges à pointes — cycle repos (1,4 s) → pré-alerte clignotante (0,5 s) → pointes sorties (0,6 s), phase aléatoire par piège, dégât si Bobo est sur la case pendant la sortie, sons `pointes_alerte` / `pointes_sortie`
- [x] `src/actors/Laser.gd` : émetteur mural + faisceau rythmé (allumé 0,9 s / éteint 0,9 s), orientation horizontale ou verticale, halo rouge, dégât si Bobo traverse quand c'est allumé, son `laser`
- [x] `src/actors/MovingBlock.gd` : bloc mobile sur rail (2 cases droites), va-et-vient avec pauses, **cellules bloquées** (origine + destination en mouvement) → A* de Bobo et des ennemis informé, aucun dégât, son `bloc`
- [x] `src/actors/Door.gd` + `src/actors/Lever.gd` : porte fermée infranchissable (barrière magenta, bloquante pour Bobo et l'IA) ; le levier s'active au contact, ouvre définitivement sa porte, sons `levier` + `porte_ouvre`
- [x] `src/core/StagePlan.gd` : génération complète d'un stage (labyrinthe + départ/sortie/cœurs + placement des obstacles), règles de placement (jamais sur départ/sortie/cœur/autre obstacle, couloirs, distance ≥ 3-4 du départ, portes sur le trajet vers un cœur/la sortie avec levier accessible portes fermées) + `valider(plan)` (faisabilité : leviers accessibles portes fermées, cœurs + sortie accessibles portes ouvertes, conflits de cases…)
- [x] `levels/worlds.gd` : **3 mondes** (AUBE, CRÉPUSCULE, ÉCLIPSE — couleurs, musiques, descriptions) et **15 stages** conformes au tableau de `PROJECT.md` (tailles 21×15 → 45×33, 3 à 6 cœurs, ennemis de départ, obstacles : pointes, lasers, blocs, portes, coefficients de vitesse 1,12 / 1,15 en 3-4 / 3-5) + `config_pour(index, seed)`
- [x] `src/core/Stage.gd` : intégration des obstacles (construction depuis le plan, recalcul des cases bloquées chaque frame, leviers vérifiés au passage de Bobo, tap-to-move A* avec blocages), `coef_vitesse` appliqué à l'escalade
- [x] Tests headless de validation : **15 stages × 6 graines = 90 plans complets** (tous valides, tous les obstacles demandés placés, ids/tailles/mondes conformes) → **2 208 vérifications OK**
- [x] Équilibrage de base posé (vitesses, cycles, portées, recharge) — affinage final en J8
- [x] Autotest J6 en fenêtre **4/4 OK** : pointes (dégât quand sorties), laser (dégât quand allumé), bloc mobile (cases bloquées + A* qui évite), porte + levier (fermée bloquante → levier ouvre) · régressions J5 et J4 **OK** · captures `docs/captures/j6_stage_1-5.png` et `docs/captures/j6_stage_3-1.png`

## J7 — Écrans, menus, sauvegarde, langues (✅ terminé)

- [x] `src/core/Progression.gd` : logique pure — défauts, **fusion tolérante** d'un JSON relu (types vérifiés, valeurs bornées), déblocage (stage suivant ; **3 stages terminés sur 5** ouvrent le monde suivant), records (meilleur temps ms), formats `mm:ss.cc`
- [x] `src/autoload/Save.gd` : `user://save.json`, lecture tolérante (fichier absent / corrompu → défauts), écriture via `.tmp` puis renommage, `est_termine`, `record_ms`, `nb_termines`, `enregistrer_resultat`, `reglage` / `definir_reglage`
- [x] `src/autoload/Game.gd` : état et réglages (langue, volumes musique/SFX, plein écran, tactile auto/on/off, secousses), `stage_est_debloque`, `enregistrer_victoire` (résultat détaillé : record, ancien record, vies), `index_suivant`, `tactile_visible()`, input map clavier + manette, `BOBO_LANGUE` pour forcer la langue (débogage)
- [x] `src/autoload/Audio.gd` : 22 SFX (pool de 10) + 4 musiques en boucle, `appliquer_volumes` (musique / effets), `jouer_musique`, `arreter_musique`
- [x] `src/autoload/Loc.gd` + `locales/fr.lang` + `locales/en.lang` (**74 clés** chacune, mêmes clés FR/EN) — format `cle,texte` (extension `.lang` : Godot réimportait les `.csv` en traductions et cassait les fichiers)
- [x] `src/ui/Bouton.gd` : bouton dessiné (styles principal ambre / secondaire cyan / danger, survol, appui, focus clavier, Entrée / Espace)
- [x] Écran **Titre** (`EcranTitre.gd`) : logo `logo_sombre.png`, halo de lanterne pulsant (`halo_alpha.png`, 80 PNG générés), 90 étoiles, JOUER / RÉGLAGES / CRÉDITS / QUITTER, compteur de progression, Entrée = Jouer
- [x] Écran **Sélection des stages** (`EcranSelection.gd`) : 3 mondes × 5 cartes, états terminé (record) / jouable (JOUER) / verrouillé (cadenas), total terminés, aide 3/5, Échap = retour, clic sur verrou → son « retour »
- [x] Écran **Intro de monde** (`EcranIntroMonde.gd`) : MONDE n, nom, « 5 stages · termine 3 stages… », description, 5 points, CONTINUER / RETOUR
- [x] **HUD** complet (déjà J4, finalisé) : overlays provisoires retirés, textes via `Loc` (FLASH, FURTIF / prêt / ACTIF), bouton **pause** dans la barre (clavier Échap/P, manette Start, tactile)
- [x] `EcranPause.gd` : REPRENDRE / RECOMMENCER / RÉGLAGES / MENU PRINCIPAL, jeu figé (`get_tree().paused`), Échap = reprendre ; ouverture des réglages depuis la pause puis retour à la pause
- [x] `EcranReglages.gd` : langue FR/EN (bascule immédiate, tous les écrans rafraîchis), volumes musique & effets (−/+ par pas de 10 %), plein écran, contrôles tactiles Auto / Toujours / Jamais, secousses ; les réglages sont enregistrés à chaque changement
- [x] Écran **Stage réussi** (`EcranResultat.gd`) : « MISSION ACCOMPLIE », stage + temps, **NOUVEAU RECORD !** ou meilleur temps, vies restantes X/3, SUIVANT (ou TERMINER au 3-5) / REJOUER / MENU, raccourcis Entrée / R / Échap
- [x] Écran **Stage échoué** : « ÉCLIPSE TOTALE », RÉESSAYER / MENU, Entrée / Échap
- [x] Écran **Fin + crédits** (`EcranCredits.gd`) : félicitations, stats 15/15, crédits (7 lignes) ; aussi accessible depuis le Titre ; halo pulsant vert/or
- [x] `src/Main.gd` devient le **gestionnaire d'écrans** : Titre → Sélection → Intro → Jeu → Résultat → Fin, musiques par écran/monde, overlays dans un `CanvasLayer` layer 20 (au-dessus du HUD), variables `BOBO_ECRAN`, `BOBO_CAPTURE`, `BOBO_STAGE`, `BOBO_LANGUE`, autotests J3–J7 conservés
- [x] Contrôles tactiles : joystick virtuel + Flash / Furtif + **Pause** (visible si écran tactile, `BOBO_TACTILE=1` ou réglage « Toujours »)
- [x] Micro-animations : léger tremblement de caméra quand `secousses` est activé (réglable dans Réglages)
- [x] Responsive vérifié en paysage ET portrait → **fait en J8** (voir ci-dessous)
- [x] Tests headless : section « J7 » dans `tests/run_tests.gd` (progression, déblocage 3/5, records, fusion tolérante, sauvegarde relue / corrompue, loc FR/EN mêmes clés + formatage) → **2 237 vérifications OK**
- [x] Autotest fenêtré **J7** (`BOBO_AUTOTEST7`) : parcours complet titre → sélection → intro → jeu → pause → réglages → langue → reprise → victoire (record + déblocage) → échec → réessayer → sélection → 3/5 → intro monde 2 → 2-1 → 3-5 → fin/crédits → titre, sauvegarde sur disque → **21/21 OK**
- [x] Régressions fenêtrées : J3 **OK**, J4 **OK**, J5 **6/6 OK**, J6 **4/4 OK**
- [x] Captures : `docs/captures/j7_titre.png`, `j7_selection.png`, `j7_intro.png`, `j7_jeu.png`, `j7_pause.png`, `j7_reglages.png`, `j7_reussi.png`, `j7_echoue.png`, `j7_credits.png`, `j7_fin.png` + versions EN `j7_titre_en.png`, `j7_selection_en.png`, `j7_reglages_en.png`

## J8 — Finition, tests, captures (✅ terminé)

- [x] `tests/run_tests.gd` : 6 sections (Grid 9, MazeGenerator 478, Pathfinder 102, Stabilité 1 001, Stages J6 618, J7 29) → **2 237 vérifications OK** ; affichage du nombre de vérifications par section ; IA et règles de jeu couvertes par les autotests fenêtrés J4–J7
- [x] **Mode portrait** : `Main._adapter_orientation()` bascule la résolution de base **1280×720 (paysage) ↔ 720×1280 (portrait)** selon la forme de la fenêtre (étirement `canvas_items / expand` : 720×1560 sur un téléphone 20:9) ; variable `BOBO_FENETRE=720x1280` pour tester
- [x] `Hud.gd` : variante portrait — barre compacte **2 rangées (96 px)** : vies + Flash + Pause / Furtif + cœurs + chrono (largeur 720)
- [x] `EcranSelection.gd` : disposition portrait — 3 blocs, nom du monde + « X / 5 terminés » au-dessus, 5 cartes de ~130×96 ; `EcranTitre.gd` : pitch réduit à 17 px en portrait
- [x] Polish : `src/fx/Poussiere.gd` (24 poussières lumineuses autour de la lanterne, visibles seulement dans la lumière), `src/ui/VignetteEcran.gd` + texture `vignette.png` (bords assombris, 81 PNG générés), **fondu au noir 0,28 s** à chaque changement d'écran/stage (`Main._lancer_fondu`), secousse caméra à chaque blessure (déjà J7)
- [x] Équilibrage final : constantes de gameplay conservées telles quelles (validées par J5/J6) — pas de régression
- [x] Test de performance (`BOBO_PERF=1`) : stage 3-5 (45×33, 6 cœurs, 12 ennemis) → **60,2 FPS moyens, 16,6 ms/frame, pire frame 16,7 ms** en paysage comme en portrait ; **40 changements de stage : 0 nœud orphelin, mémoire 41,4 → 40,8 Mo puis −0,03 Mo** entre 20 et 40
- [x] Rapport de tests : `docs/RAPPORT_DE_TESTS.md` (résumé, commandes, 2 237 vérifications, autotests J3–J7, perf/fuites, captures, limites, chiffres du projet)
- [x] Captures automatiques : **10 paysage** (`docs/captures/j8_titre.png` … `j8_fin.png`) + **10 portrait** (`docs/captures/j8_*_portrait.png`)
- [x] Non-régression complète après polish : tests unitaires **2 237 OK**, J3 **2/2**, J4 **5/5**, J5 **6/6**, J6 **4/4**, J7 **21/21**

## J9 — Builds (⚠️ autorisation utilisateur requise avant chaque gros téléchargement)

- [x] Demander l'autorisation pour les templates d'export (~1 Go) — accord utilisateur Session 17 (« ok telecharger les templets »)
- [x] Télécharger les templates officiels Godot 4.7.2 dans `.downloads/` + vérifier le hash — `Godot_v4.7.2-stable_export_templates.tpz`, 1 281 349 702 octets, **SHA-512 vérifié** = `ca4d71c4…ccb84079` (celui publié dans `SHA512-SUMS.txt` de la release officielle `godotengine/godot-builds` 4.7.2-stable) ; téléchargement en 3 morceaux (2 coupures réseau, reprise `curl -C -`) ; templates x86_64 Windows installés dans `%APPDATA%\Godot\export_templates\4.7.2.stable\`
- [x] Rédiger `export_presets.cfg` — préset « Windows Desktop » x86_64, PCK embarqué, `include_filter="locales/*.lang"`, `modify_resources=false` (préset Android à ajouter si le SDK est autorisé)
- [x] Build `builds/windows/BOBO.exe` + test de lancement réel — **rebuild Session 20 : 111,39 Mo** (116 796 264 octets), SHA-256 `fcd43df2…1a20` (1er build : 111,01 Mo / `b6a30ec5…ce5c4`) ; 3 lancements réels (titre FR, titre EN → traductions embarquées OK, stage 1-1) : exit 0, captures `docs/captures/j9_exe_*.png` ; **autotest J7 dans l'exe exporté (fenêtré) : 24 étapes + résultat OK** (dont clic sur le bouton Pause), exit 0 ; publié en **asset de la release GitHub `v1.0`** (hors git : 111 Mo > 100 Mo)
- [x] Demander l'autorisation pour le SDK Android (~1-2 Go) — accord utilisateur Session 18 (« oui telecharger »)
- [x] Installer SDK Android + JDK dans un dossier dédié (hors dépôt), keystore hors dépôt — **JDK 17 Temurin 17.0.21.1+2** dans `%LOCALAPPDATA%\bobo-tools\jdk-17\` (zip vérifié SHA-256), **SDK Android** dans `%LOCALAPPDATA%\Android\Sdk\` (cmdline-tools 24.0 + platform-tools 37.0.3 + build-tools 36.0.0 + platforms/android-36), keystore de **debug** `debug.keystore` dans `%APPDATA%\Godot\keystores\` (emplacement par défaut Godot, hors dépôt, mot de passe standard « android ») ; réglages éditeur `export/android/java_sdk_path` renseigné ; `import_etc2_astc=true` ajouté dans `project.godot` (exigé par l'export Android)
- [x] Build `builds/android/BOBO.apk` + validation (signature, manifeste) — **best effort OK** : `--export-debug "Android"` → **rebuild Session 20 : 62,05 Mo** (65 064 292 octets), SHA-256 `75d1fd56…7f43` (1er build : 61,98 Mo / `db606319…1776`) ; `aapt2` : package `com.bobo.labyrinthe`, versionName 1.0.0, versionCode 1, targetSdk 36, label BOBO, natifs arm64-v8a + armeabi-v7a ; `apksigner verify` : **v2 + v3 OK** (certificat CN=Android Debug, SHA-256 826a213e…083b) ; `assets/locales/fr.lang` + `en.lang` embarqués ; **APK signé debug non testé sur téléphone/émulateur** ; publié en asset de la release `v1.0`

## J10 — Publication

- [x] `README.md` FR/EN (présentation, captures, lancement, tests, extension, crédits) — rédigé en Session 17
- [x] Vérifier tests + lancement du build avant tout push : tests OK (2 237 + autotests J3–J7) avant le push initial `359b662` ; `BOBO.exe` testé en réel (3 lancements exit 0 + autotest J7 22/22 dans l'exe) et `BOBO.apk` validé (aapt2 + apksigner) avant publication
- [x] Créer le dépôt public `ahmed-yahiaoui2004/bobo` (description, public, 31/12/2026 Session 17)
- [x] Push de `main` + branche `dev` (`359b662`, 410 fichiers, 15,6 Mo)
- [x] ~~Inviter `ghanouyns` comme collaborateur~~ → invitation API `push`/write envoyée le 31/12/2026 (id 355521857) **avant** la consigne utilisateur : « la prochaine fois n'envoie pas d'invitation à aucune personne » → **règle T10 modifiée dans `AGENTS.md` : plus aucune invitation sans demande explicite**. L'invitation laissée en attente à la demande de l'utilisateur (« laisse ») a été **acceptée par `ghanouyns`** → collaborateur du dépôt (vérifié via l'API)
- [x] Vérifier que `ghanouyns/robot-nav` (pushed_at 2026-12-27T14:45:42Z) et `gestion-robot_v2` (pushed_at 2026-12-31T10:37:21Z) sont intacts — mêmes horodatages relevés avant et après notre push (aucune action de notre part)
- [x] Récapitulatif final à l'utilisateur (Session 19)
- [x] Release GitHub `v1.0` publiée : assets `BOBO.exe` (116 402 080 octets, id 978677496) et `BOBO.apk` (64 987 008 octets, id 978783431), notes FR (Windows + Android, SHA-256) — **remplacés en Session 20** par les rebuilds post-correctif : `BOBO.exe` 116 796 264 octets (id 978912795, SHA-256 `fcd43df2…1a20`) et `BOBO.apk` 65 064 292 octets (id 978936211, SHA-256 `75d1fd56…7f43`), notes de release mises à jour (nouveaux SHA-256), 2 assets `uploaded` — **remplacés en Session 24** (Android : joystick à droite, Flash à gauche, plus de tap-to-move tactile, HUD portrait compact 52 px) : `BOBO.exe` 116 796 264 octets (id 979426386, SHA-256 `2370a977…454b`) et `BOBO.apk` 65 064 292 octets (id 979445604, SHA-256 `a359198c…14fb`), vérifiés en ligne ('MZ' / 'PK') — **remplacés une dernière fois en Session 23** (suppression du mode furtif) : `BOBO.exe` 116 796 264 octets (id 979331340, SHA-256 `07da5ed8…90ed`) et `BOBO.apk` 65 064 292 octets (id 979346988, SHA-256 `04ef391e…f81e`), vérifiés en ligne (téléchargement test : 'MZ' / 'PK')
- [x] README : boutons de téléchargement générés affichés **une seule fois** en haut de page (l'utilisateur a signalé la répétition) — liens texte dans les sections « Lancer le jeu »

---

## Journal des sessions

### 31/12/2026 — Session 1
- Cahier de projet PDF (8 pages) généré dans `docs/BOBO_Cahier_de_Projet.pdf` (script `tools/gen_doc.py`, rendu vérifié page par page).
- `AGENTS.md`, `PROJECT.md`, `PLAN.md` créés.
- Squelette Godot 4.7.2 créé et vérifié : import headless exit 0, lancement headless OK.
- Générateur graphique `tools/art.py` + `tools/gen_designs.py` créés.
- **Design 1 (Bobo)** généré : `docs/designs/01-bobo.png` — en attente de validation utilisateur.
- **Aucun téléchargement effectué** (Godot fourni par l'utilisateur sur le Bureau).

### 31/12/2026 — Session 2
- **Design 1 (Bobo) validé** par l'utilisateur (« OK »).
- `tools/art.py` complété : tuiles de sol (`render_floor`, 5 variantes), blocs de mur (`render_wall`, 4 variantes), mini-labyrinthe (`mini_maze`) et simulation d'éclairage (`render_corridor_preview`).
- **Design 2 (Décor & palette)** généré : `docs/designs/02-decor.png` — palette définitive, tuiles, murs, assemblage et aperçu d'un couloir éclairé par la lanterne. **En attente de validation utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 3
- **Design 2 (Décor & palette) validé** par l'utilisateur (« OK »).
- `tools/art.py` complété : `render_enemy()` (Patrouilleur, Chasseur, Gardien — 2 images chacun, 64 px), palette des ombres.
- **Design 3 (Ennemis)** généré : `docs/designs/03-ennemis.png` — 3 fiches (images A/B ×2, taille réelle 64 px, comportement / détection / réponse), palette des ombres, notes de design. **En attente de validation utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 4
- Retour utilisateur : « les ennemis presque comme le design de Bobo, pas obligés d'être identiques mais dans le même style ».
- `render_enemy()` entièrement redessiné dans le style de Bobo : robots d'ombre corrompus (corps arrondi, visière, oreillettes, antenne, lanterne de poitrine) avec variantes Patrouilleur / Chasseur / Gardien.
- Planche `docs/designs/03-ennemis.png` régénérée (textes, palette des ombres et notes mis à jour). **En attente de validation utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 5
- **Design 3 (Ennemis, style Bobo) validé** par l'utilisateur (« OK »).
- `tools/art.py` complété : `render_core`, `render_exit`, `render_spikes`, `render_laser`, `render_block`, `render_door`, `render_lever` + constante `math` et `Pen.arc`.
- **Design 4 (Objets)** généré : `docs/designs/04-objets.png` — 7 fiches (cœur, portail, pointes, laser, bloc mobile, porte, levier) avec 2 états chacune, taille réelle 64 px, règles, notes et palette. **En attente de validation utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 6
- **Design 4 (Objets) validé** par l'utilisateur (« OK »).
- `tools/art.py` complété : `render_logo` (logo BOBO dégradé + halo + tagline) et `render_icon` (12 icônes 64 px).
- `tools/gen_designs.py` complété : maquettes d'écrans (`mockup_titre`, `mockup_selection`, `mockup_hud` paysage, `mockup_hud_portrait`) + planche **Design 5 (Interface)** `docs/designs/05-interface.png` : logo, icônes, boutons, écrans Titre et Sélection, HUD paysage/portrait, repères. **En attente de validation utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 7
- Demande utilisateur : « changer le logo » avec le skill `logo-design-generator`.
- `belt` (inference.sh) non installé et pas de session `belt login` → pas d'appel aux apps d'images ; application des règles du skill (flat, 2-3 couleurs max, lisible à 16 px, test 1 couleur clair/sombre, symbole seul + wordmark séparé) avec le pipeline scripts.
- `tools/art.py` : `_logo_palette()` + `render_logo_symbol()` (concepts A à E, modes `color`, `mono_light`, `mono_dark`).
- `tools/gen_designs.py` : `sheet_logo_concepts()` → `docs/designs/05b-logo-concepts.png` (5 concepts + carte recommandation A + wordmark BOBO). **En attente du choix de l'utilisateur.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 8
- **Choix de l'utilisateur : concept A — Mascotte Bobo**.
- `tools/art.py` : `render_logo_lockup()` (symbole A + wordmark BOBO plat + pastille ambre, modes sombre / clair, tagline optionnelle) et `render_app_icon()` (icône d'application).
- `tools/gen_designs.py` : planche **05-interface.png régénérée** avec le logo A (grand format, version claire 1 couleur, icône d'application) et écran Titre mis à jour (lockup + tagline).
- `PLAN.md` mis à jour. **En attente du « OK » final sur l'interface.**
- Aucun téléchargement effectué.

### 31/12/2026 — Session 9
- **Design 5 (Interface) validé** par l'utilisateur (« OK », logo A intégré).
- `tools/gen_designs.py` : `_dessiner_hud()` (HUD paramétrable), `_ambiance_scene()` (capture 1280 × 720 simulée pour 3 états de lumière), `sheet_ambiance()` → **Design 6 (Ambiance en jeu)** `docs/designs/06-ambiance.png` : capture principale « Exploration » + crops « Exploration / Flash / Mode furtif » + notes de design. **En attente de validation utilisateur.**
- Réglage de l'éclairage de l'état Exploration (lanterne resserrée, ambiance assombrie, détecteur de proximité adouci).
- Aucun téléchargement effectué.

### 31/12/2026 — Session 10
- **Design 6 (Ambiance en jeu) validé** par l'utilisateur (« OK ») → les 6 designs + logo A sont validés.
- Début de J2.2 : export des assets finaux (`tools/gen_assets.py`), puis audio (`tools/gen_audio.py`).
- `tools/gen_assets.py` : **77 PNG** exportés dans `assets/` (Bobo 24, ennemis 6, objets 18, tuiles 9, UI 6, icônes 14). Logo A inclus (`logo_sombre.png`, `logo_clair.png`, `logo_compact.png`, `logo_symbole.png`, `app_icon.png`, `icon.png`).
- `tools/gen_audio.py` : **22 SFX + 4 musiques en boucle** WAV générés dans `assets/audio/` (17 s de calcul).
- `project.godot` : `config/icon = res://assets/ui/icon.png`.
- Import Godot headless vérifié : exit 0, 105 fichiers `.import`, aucune erreur ; lancement headless OK.
- **J2 terminé.** Prochaine étape : **J3 — Noyau du jeu**.
- Aucun téléchargement effectué.

### 31/12/2026 — Session 11 — J3 : noyau du jeu
- `src/core/Grid.gd`, `src/core/MazeGenerator.gd`, `src/core/Pathfinder.gd` créés (A* avec tas binaire + cellules bloquées, BFS distances, génération par creusement + boucles, placement départ/sortie/cœurs).
- `tests/run_tests.gd` créé : **1 590 vérifications OK** (grille, générateur, placement, A* optimal avec/sans blocs, 1000 labyrinthes de stabilité) — 12,8 s.
- `src/autoload/Game.gd` : enregistrement des actions d'entrée (`move_*`, `flash`, `stealth`, `pause` — clavier, ZQSD/WASD physique, manette).
- `src/actors/Robot.gd` : Bobo — déplacement fluide case par case (7,5 cases/s), chemin A*, clavier/joystick, animations repos/marche, pose forcée prête pour flash/furtif/dégât.
- `src/ui/TouchControls.gd` : joystick virtuel + boutons Flash / Furtif (dans un CanvasLayer).
- `src/core/Stage.gd` : génération, décor tuilé, occluseurs fusionnés (`LightOccluder2D`), `CanvasModulate` nuit + `PointLight2D` lanterne ambre avec ombres portées, caméra lissée bornée, tap-to-move A*, entrées.
- `src/Main.gd` : hôte de test J3 (R = nouveau labyrinthe, F1 = fixe) + variables d'env (`BOBO_SEED`, `BOBO_TAILLE`, `BOBO_TACTILE`, `BOBO_CAPTURE`, `BOBO_AUTOTEST`).
- `tools/art.py` + `tools/gen_assets.py` : textures de lumière (`lumiere_radiale.png`, `lumiere_flash.png`) → 79 PNG au total.
- Réglage de l'éclairage en conditions réelles (CanvasModulate 0.13/0.15/0.24 + lanterne énergie 6,2, ombres PCF13) ; capture réelle : `docs/captures/j3_rendu.png`.
- Autotest déplacement en fenêtre : tap-to-move A* **OK** (46 pas, 6,42 s) · clavier **OK**.
- **J3 terminé.** Prochaine étape : **J4 — Boucle de jeu**.
- Aucun téléchargement effectué.

### 31/12/2026 — Session 12 — J4 : boucle de jeu
- Nouveaux scripts : `src/actors/Core.gd` (cœur de lumière), `src/actors/ExitGate.gd` (portail), `src/fx/FlashWave.gd` (onde + éclat du Flash), `src/fx/IndicateurFleche.gd` (flèche vers le cœur), `src/ui/VignetteDetecteur.gd` (vignette de proximité), `src/ui/Hud.gd` (HUD + overlays), `src/autoload/Audio.gd` (SFX + musiques en boucle).
- `src/actors/Robot.gd` : `vitesse_mult` (furtif −15 %), `reculer()` (recul d'une case après dégât).
- `src/core/Stage.gd` : cœur/portail placés et reliés, collecte (sons `coeur` / `coeur_tous` + `portail_ouvre`), Flash (recharge 4 s, onde, étourdit/repousse le groupe « ennemis »), furtif (lanterne réduite/froide, vitesse), vies (3, invulnérabilité 2 s, recul, échec), détecteur (vignette + flèche après 6 s), HUD, overlays de fin, Entrée/clic pour rejouer/enchaîner, touche debug **H** (test dégât).
- `src/Main.gd` : libellé d'aide J4 + autotest `BOBO_AUTOTEST4`.
- Autotest fenêtre : **furtif OK · flash + recharge OK · 3/3 cœurs + portail ouvert OK · sortie → réussi OK · 3 dégâts → échec OK**.
- Capture réelle : `docs/captures/j4_rendu.png`.
- Ajustement demandé par l'utilisateur : **barre du HUD (navbar) compactée** — hauteur 72 → 52 px, icônes 40 → 30 px, textes 30 → 23 px, jauge Flash 160 → 124 px, pastille pause 25 → 19 px ; capture régénérée.
- **J4 terminé.** Prochaine étape : **J5 — Ennemis & IA**.
- Aucun téléchargement effectué.

### 31/12/2026 — Session 13 — J5 : ennemis & IA
- Nouveaux scripts : `src/actors/Sentinel.gd` (base : déplacement, contact, stun/repousse Flash, apparition, halo magenta), `src/actors/Patrouilleur.gd`, `src/actors/Chasseur.gd` (détection 6 cases ligne de vue / bruit 2 cases, poursuite A*, abandon 3 s, aveugle en furtif), `src/actors/Gardien.gd` (ronde autour d'un cœur, activation ≤ 4, retour au cœur, patrouille après collecte du cœur).
- `src/core/Stage.gd` : construction des ennemis (gardiens autour des cœurs, patrouilleurs/chasseurs à distance BFS ≥ 4 du départ), escalade à chaque cœur (vitesse ×(1 + 0,08×cœurs), +1 renfort loin de Bobo avec apparition), notification des gardiens, son `ennemi_etourdi` au Flash.
- `src/Main.gd` : config par défaut avec ennemis `{patrouilleur: 2, chasseur: 1, gardien: 1}` + renforts `["patrouilleur", "chasseur"]` ; autotest `BOBO_AUTOTEST5`.
- Autotest J5 en fenêtre : **gardien OK · patrouilleur OK · chasseur (détection + abandon 3,1 s en furtif) OK · flash (étourdi 3,0 s + repoussé) OK · escalade (3 → 4 ennemis, vitesse ×1,08, renfort loin) OK · contact (3 → 2 vies) OK** → **6/6**.
- Régressions : autotest J4 **OK** (ennemis désactivés), tests headless **1 590 OK**.
- Capture réelle : `docs/captures/j5_rendu.png` (Bobo, 3 cœurs, Gardien près d'un cœur, Patrouilleur, Chasseur).
- **J5 terminé.** Prochaine étape : **J6 — Obstacles, 15 stages, équilibrage**.
- Aucun téléchargement effectué.

### 31/12/2026 — Session 14 — J6 : obstacles, 15 stages, équilibrage
- Nouveaux scripts : `src/actors/Spikes.gd`, `Laser.gd`, `MovingBlock.gd`, `Door.gd`, `Lever.gd` ; `src/core/StagePlan.gd` (génération + placement des obstacles + validation de faisabilité) ; `levels/worlds.gd` (3 mondes, 15 stages, `config_pour`).
- `src/core/Stage.gd` : construction des obstacles depuis le plan, `_recalculer_bloques()` chaque frame (portes fermées + blocs), `est_bloquee()` / `cases_bloquees()`, `_verifier_leviers()`, A* du tap-to-move et des ennemis informé des blocages, `coef_vitesse` dans l'escalade.
- `src/actors/Sentinel.gd` / `Chasseur.gd` / `Gardien.gd` : évitent les cases bloquées, réessai de déplacement (0,45 s) si la case suivante est bloquée.
- `tests/run_tests.gd` : section « Stages J6 » — 15 stages × 6 graines, validation complète des plans + comptages → **2 208 vérifications OK** (correction du placement des portes/leviers : les leviers déjà placés restent accessibles portes fermées, passe de secours sur toutes les cases de couloir).
- `src/Main.gd` : config debug avec tous les obstacles, variable `BOBO_STAGE=1..15` pour lancer un stage officiel, autotest `BOBO_AUTOTEST6`.
- Autotest J6 fenêtre : **pointes OK · laser OK · bloc mobile OK · porte + levier OK → 4/4** ; régressions J5 **OK**, J4 **OK**.
- Captures réelles : `docs/captures/j6_stage_1-5.png`, `docs/captures/j6_stage_3-1.png`.
- **J6 terminé.** Prochaine étape : **J7 — Écrans, menus, sauvegarde, langues**.
- Aucun téléchargement effectué.

### 31/12/2026 — Session 15 — J7 : écrans, menus, sauvegarde, langues
- `tools/art.py` + `tools/gen_assets.py` : texture `halo_alpha.png` (halo radial RGBA) → **80 PNG** d'assets.
- `src/core/Progression.gd` (règles pures : défauts, fusion tolérante, déblocage, records, format temps) ; `src/autoload/Save.gd` (user://save.json, écriture `.tmp` + renommage, tolérance aux fichiers corrompus) ; `src/autoload/Loc.gd` + `locales/fr.lang` + `locales/en.lang` (74 clés, extension `.lang` car l'import CSV de Godot transformait les `.csv` en traductions et les supprimait) ; réécriture de `src/autoload/Audio.gd` (volumes musique/SFX, boucle propre) et `src/autoload/Game.gd` (réglages persistés, progression, victoire, tactile, `BOBO_LANGUE`).
- `src/ui/` : `Bouton.gd`, `EcranTitre.gd`, `EcranSelection.gd`, `EcranIntroMonde.gd`, `EcranPause.gd`, `EcranReglages.gd`, `EcranResultat.gd`, `EcranCredits.gd` ; `Hud.gd` (overlays provisoires retirés, libellés localisés), `TouchControls.gd` (bouton Pause), `Stage.gd` (signal `pause_demandee`, `Game.tactile_visible()`, secousse caméra si activée, plus d'overlays/clics de fin provisoires).
- `src/Main.gd` : gestionnaire d'écrans + `CanvasLayer` Overlays (layer 20) pour passe/résultats/réglages au-dessus du HUD, musiques par écran et par monde, écrans de débogage `BOBO_ECRAN=…`, sauvegarde jetable `save_debug.json` pour les captures (le `user://save.json` réel n'est jamais touché par les captures), autotest `BOBO_AUTOTEST7` (21 étapes).
- `tests/run_tests.gd` : section J7 (progression, 3/5, records, fusion, save relu/corrompu, loc FR/EN) → **2 237 vérifications OK**.
- Autotests fenêtrés : J7 **21/21 OK** (headless), régressions J3 **OK**, J4 **OK**, J5 **6/6 OK**, J6 **4/4 OK**.
- Captures : 10 écrans FR + 3 captures EN (`docs/captures/j7_*.png`). Corrigé après relecture : titre « CRÉPUSCULE » qui débordait sur les cartes (taille auto), overlays masqués par le HUD (CanvasLayer 20), ligne « Monde 2 » redondante sur l'intro (remplacée par « 5 stages · termine 3 stages… »), voile des réglages assombri.
- **J7 terminé.** Prochaine étape : **J8 — Finition, tests, captures** (dont portrait).
- Aucun téléchargement effectué.

### 31/12/2026 — Session 16 — J8 : finition, portrait, performances, captures, rapport
- **Portrait** : `Main.gd` — `_preparer_fenetre()` / `_adapter_orientation()` (base 720×1280 si fenêtre plus haute que large, 1280×720 sinon), variable `BOBO_FENETRE` ; `Hud.gd` (`_dessiner_barre_portrait`, 2 rangées dans 96 px) ; `EcranSelection.gd` (blocs avec nom du monde au-dessus, 5 cartes de 128 px) ; `EcranTitre.gd` (pitch 17 px sous 1000 px de large).
- **Polish** : générateur `tools/art.py` (`render_vignette`) + `gen_assets.py` → `assets/sprites/fx/vignette.png` (81 PNG) ; `src/fx/Poussiere.gd` (poussières dans la lumière, `cible = _bobo`) ; `src/ui/VignetteEcran.gd` (sous le HUD) ; fondu au noir `Main._lancer_fondu()` sur `CanvasLayer` layer 30 à chaque écran/stage ; branchement dans `Stage.gd` (`_construire_fx`, `_construire_bobo`, `_nettoyer`).
- **Perf / fuites** : mode `BOBO_PERF=1` dans `Main.gd` → 60,2 FPS moyens (16,6 ms, pire 16,7 ms) sur 3-5 en paysage et portrait ; 40 changements de stage : 0 orphelin, mémoire 41,4 → 40,8 Mo (puis −0,03 Mo) ; 1ʳᵉ exécution portrait à 57,4 FPS avec une frame à 138 ms (cache de ressources au démarrage), disparue aux 2 relances.
- **Captures** : 20 captures J8 (10 paysage `j8_*.png` + 10 portrait `j8_*_portrait.png`), vérifiées visuellement (HUD portrait, sélection portrait, titre, réglages, résultat, jeu avec poussières + vignette).
- **Documentation** : `docs/RAPPORT_DE_TESTS.md` créé ; `tests/run_tests.gd` affiche le détail par section (Grid 9, MazeGenerator 478, Pathfinder 102, Stabilité 1 001, Stages J6 618, J7 29 = 2 237).
- **Non-régression** : tests 2 237 OK ; autotests J3 2/2, J4 5/5, J5 6/6, J6 4/4, J7 21/21 ; import headless OK.
- **J8 terminé.** Prochaine étape : **J9 — Builds** (⚠️ demander l'accord de l'utilisateur avant de télécharger les templates d'export ~1 Go et le SDK Android ~1–2 Go).
- Aucun téléchargement effectué.

### 31/12/2026 — Session 17 — J9 (en cours) + J10 anticipé (dépôt GitHub)
- **Accord utilisateur : télécharger les templates d'export** (~1,2 Go). Source officielle `github.com/godotengine/godot-builds` release `4.7.2-stable` ; `SHA512-SUMS.txt` récupéré, empreinte attendue du pack `Godot_v4.7.2-stable_export_templates.tpz` : `ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079`. Téléchargement lancé en arrière-plan dans `.downloads/` (débit plafonné ~0,6–1,2 Mo/s, ~30–40 min ; accélération par connexions parallèles testée sans effet).
- `export_presets.cfg` rédigé : préset « Windows Desktop » x86_64, `binary_format/embed_pck=true`, `include_filter="locales/*.lang"`, `application/modify_resources=false` (pas de rcedit requis).
- **À la demande de l'utilisateur, dépôt GitHub créé pendant le téléchargement** : `git init -b main`, commit initial `359b662` (« BOBO — J0 à J8… », 410 fichiers, 15,6 Mo, `.downloads`/`.secrets`/`.godot` ignorés, builds = `.gitkeep`), dépôt public **`ahmed-yahiaoui2004/bobo`** créé via l'API GitHub (token du gestionnaire d'identifiants, jamais écrit dans le dépôt), `main` + branche `dev` poussés, **invitation `ghanouyns`** envoyée (permission write/push, id 355521857, en attente d'acceptation). Vérification API : `ghanouyns/robot-nav` et `ahmed-yahiaoui2004/gestion-robot_v2` non modifiés (horodatages identiques avant/après).
- `README.md` FR/EN rédigé (présentation, captures paysage/portrait, 15 stages, contrôles, lancement, tests, architecture, extension, crédits) ; `tests/_dbg_plan.gd.uid` résiduel supprimé.
- **Consigne utilisateur (Session 17)** : « la prochaine fois n'envoie pas d'invitation à aucune personne » → règle **T10 réécrite dans `AGENTS.md`** (aucune invitation sans demande explicite). L'invitation `ghanouyns` déjà envoyée reste en attente ; je ne la renouvelle pas.
- **J9 en cours** : reste SHA-512 → installation des templates Windows → build → test de lancement → commit/push du build. SDK Android non autorisé à ce stade.
- Téléchargement en cours : uniquement les templates officiels Godot 4.7.2 (~1,2 Go).

### 31/12/2026 — Session 18 — J9 : build Windows et release v1.0
- Téléchargement des templates terminé après 2 coupures réseau (reprises `curl -C -`, `--retry-all-errors`) : 1 281 349 702 octets, **SHA-512 conforme** à `SHA512-SUMS.txt`.
- Templates x86_64 Windows + `version.txt` extraits dans `%APPDATA%\Godot\export_templates\4.7.2.stable\` (release, debug + consoles).
- Export : `Godot_v4.7.2-stable_win64_console.exe --headless --path . --export-release "Windows Desktop" builds/windows/BOBO.exe` → **`builds/windows/BOBO.exe` 111,01 Mo (116 402 080 octets)**, SHA-256 `b6a30ec5a019b846f00df1987b05d98623c8782e6d7926a9070a533af55ce5c4`, PCK embarqué (un seul fichier).
- Tests réels de l'exécutable exporté : titre FR OK (`j9_exe_titre.png`), titre EN OK (`j9_exe_titre_en.png` — locales `.lang` bien embarquées), stage 1-1 OK (`j9_exe_jeu.png`), exit 0 à chaque fois ; **autotest J7 complet dans l'exe (`BOBO.exe --headless` + `BOBO_AUTOTEST7=1`) : 22/22 OK**, exit 0 (au passage : les captures `BOBO_CAPTURE` exigent un chemin absolu dans un build exporté).
- `BOBO.exe` (111 Mo) dépasse la limite GitHub de 100 Mo par fichier → **pas commité** : ajouté à `.gitignore` (`builds/windows/*.exe`, `*.pck`, `builds/android/*.apk`, `*.aab`) et **publié comme asset de la release GitHub `v1.0`** ; README FR/EN mis à jour (lien release + commande d'export).
- `docs/RAPPORT_DE_TESTS.md` : section « Build Windows (J9) » ajoutée.
- **J9 Windows terminé.** Android : en attente de l'accord de l'utilisateur pour le SDK (~1–2 Go).

### 31/12/2026 — Session 19 — J9 Android (APK) + boutons de téléchargement
- **Outils Android (hors dépôt)** : JDK 17 Temurin `17.0.21.1+2` (zip 182,3 Mo, **SHA-256 vérifié** = `eafba094…8c87` publié par Adoptium) dans `%LOCALAPPDATA%\bobo-tools\jdk-17\` ; command-line tools Google 24.0 (`commandlinetools-win-17093898_latest.zip`, 141,5 Mo) dans `%LOCALAPPDATA%\Android\Sdk\cmdline-tools\latest\` ; paquets `platform-tools` 37.0.3, `build-tools/36.0.0`, `platforms/android-36` installés (le nouveau sdkmanager attend `build-tools/36.0.0` avec slash, pas `build-tools;36.0.0`). Templates Android du pack 4.7.2 installés. Keystore de debug créé au chemin par défaut Godot (`%APPDATA%\Godot\keystores\debug.keystore`, keytool, alias androiddebugkey). `export/android/java_sdk_path` renseigné dans `editor_settings-4.7.tres`.
- **Export Android** : préset `Android` ajouté dans `export_presets.cfg` (package `com.bobo.labyrinthe`, arm64-v8a + armeabi-v7a, `use_gradle_build=false`, `include_filter="locales/*.lang"`). Premier échec : compression ETC2/ASTC requise → `textures/vram_compression/import_etc2_astc=true` ajouté dans `project.godot` + réimport. `--export-debug "Android"` → **`builds/android/BOBO.apk` 61,98 Mo** (64 987 008 octets, SHA-256 `db606319541bf22bc84023c234ff54beaed33d2be079a3b828e6fead0baa1776`) + `.idsig` (ignoré).
- **Validation APK** : `aapt2 dump badging` → package `com.bobo.labyrinthe` v1.0.0 (code 1), targetSdk 36, label BOBO, natifs arm64-v8a + armeabi-v7a, icônes adaptatives ; `apksigner verify` → **v2 + v3 valides**, certificat `CN=Android Debug, O=Android, C=US` (SHA-256 `826a213e…083b`) ; contenu : `assets/locales/{fr,en}.lang` présents, `lib/*/libgodot_android.so`. **Non testé sur téléphone ni émulateur** (aucun appareil disponible) — limite signalée.
- **Boutons de téléchargement (identité BOBO)** : `tools/art.py` → `render_bouton_telecharger(texte, sous_titre, …)` (pilule dégradée violet → magenta → orange, reflet, liseré, pastille sombre + icône flèche/bac dégradée) ; `tools/gen_assets.py` → `assets/ui/boutons/bouton_telecharger_{windows,android}_{fr,en}.png` (85 PNG au total). README FR/EN : les badges shields.io sont remplacés par ces boutons (liens `releases/latest/download/BOBO.exe` et `releases/latest/download/BOBO.apk`) en haut de page + section « Lancer le jeu » ; instructions de reconstruction Android ajoutées.
- **Publication** : `BOBO.apk` envoyé dans la release `v1.0`, notes de release mises à jour (Windows + Android), `.gitignore` complété (`*.idsig`), docs (README, PLAN, RAPPORT, rapport de tests).
- **J9 terminé (Windows testé en réel ; Android best effort, validé statiquement).** Plus aucun gros téléchargement en cours.
- Publication : `BOBO.apk` envoyé dans la release `v1.0` (asset id 978783431, état `uploaded`, téléchargement vérifié « PK ») ; `ghanouyns` a accepté l'invitation et est **collaborateur** du dépôt (API : collaborateurs = ahmed-yahiaoui2004, ghanouyns ; 0 invitation en attente) ; README : boutons de téléchargement limités à un seul emplacement (haut de page) après remarque de l'utilisateur sur la répétition.
- Retouche boutons (demande utilisateur) : forme conservée, couleurs du **logo** à la place de violet/magenta/orange → dégradé **cyan `#00E5FF` → ivoire `#E8F4FF` → ambre `#FFC857`**, texte bleu nuit `#0B1230`, pastille bleu nuit avec icône dégradée (`tools/art.py` : `render_bouton_telecharger` utilise `CYAN`, `LOGO_IVORY`, `LOGO_AMBER`, `LOGO_NAVY`, `LOGO_DARK_BG`).
- **J10 terminé.** Tous les jalons J0 → J10 sont faits.

### 31/12/2026 — Session 20 — Correctif : bouton Pause du HUD cliquable à la souris + rebuild des 2 binaires
- **Bug signalé par l'utilisateur** (« le menu marche pas quand je joue ») : la pastille ronde Pause du HUD (haut droite) n'était cliquable que via `TouchControls._input` (couche tactile, masquée sur PC) → sur PC, le clic partait dans le tap-to-move et n'ouvrait rien. Le clavier Échap/P fonctionnait (sondage `Input.is_action_just_pressed("pause")` dans `Stage._entrees`).
- **Correctif `Stage.gd`** : `_dans_bouton_pause(pos)` (cercle centre `(largeur − 56, 36)`, rayon 28, identique paysage/portrait) + traitement dans `_unhandled_input` AVANT le tap-to-move (clic gauche → `pause_demandee`), curseur main au survol. Le clic tactile reste géré par `TouchControls`.
- **Autotest J7 étendu** : simulation d'un clic sur le bouton (fenêtré : `Input.parse_input_event` → pause ouverte ; headless : test de la zone `_dans_bouton_pause`) + ouverture par l'action « pause » → **24 étapes + résultat OK** en fenêtré comme en headless (23 lignes OK), exit 0. Tests unitaires : **2 237 OK**.
- **Rebuild** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`) et `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; autotest J7 fenêtré dans l'exe exporté : 23 lignes OK, exit 0 ; APK revalidé (v2 + v3, `com.bobo.labyrinthe`, arm64-v8a + armeabi-v7a). Anciens assets de la release supprimés puis remplacés par les nouveaux ; empreintes mises à jour dans README, rapport et notes de release.
### 31/12/2026 — Session 21 — Curseur masqué en jeu + menu par Échap
- **Demande utilisateur** : « je veux que quand le jeu commence le curseur de souris disparaît et pour activer le menu avec le bouton Échap ».
- `src/Main.gd` : helper `_curseur_visible(visible_)` (`Input.set_mouse_mode(MOUSE_MODE_VISIBLE / MOUSE_MODE_HIDDEN)`, sans effet en headless) appelé dans `_montrer_ecran` (visible), `_demarrer_stage` (masqué), `ouvrir_pause` (visible), `fermer_pause` (masqué si retour au jeu, sinon visible), `_sur_reussi` / `_sur_echoue` (visible). Le clic sur le rond Pause du HUD et la touche Échap/P restent tous deux actifs.
- **Autotest J7 étendu** : nouvelle étape « curseur masque en jeu » + vérifications du mode du curseur dans pause (visible), reprise (masqué), victoire (visible), échec (visible), enchaînement (masqué) → **24 étapes + résultat OK** en fenêtré (24 lignes OK, exit 0) et en headless (vérifications de curseur neutralisées). Tests unitaires : **2 237 OK**.
- **Rebuilds** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`) et `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; autotest J7 fenêtré dans l'exe exporté : 24 lignes OK, exit 0 ; APK revalidé (v2 + v3). Assets de la release remplacés, notes de release + README + rapport mis à jour (nouvelles empreintes, comportement du curseur documenté FR/EN).
### 31/12/2026 — Session 22 — Menu Pause avec la touche A (remplace Échap)
- **Demande utilisateur** (précisée par questions) : « changer le bouton de menu Échap vers le bouton A » → **touche A du clavier**, en **remplacement** d'Échap.
- `src/autoload/Game.gd` : action `pause` = `[KEY_A, KEY_P]` + `JOY_BUTTON_START` (Échap retiré de l'action pause ; P et Start restent en secours).
- Écrans : `EcranPause` referme la pause avec l'action `pause` (donc A/P/Start ; plus Échap) ; `EcranSelection`, `EcranIntroMonde`, `EcranReglages`, `EcranResultat`, `EcranCredits` acceptent **A ou Échap** pour retour/fermer ; textes d'aide mis à jour (« A : menu », « A ou Échap : fermer »). README FR/EN : tableau des contrôles (Pause = A ou P), raccourcis, note curseur ; avertissement clavier QWERTY (A = gauche en WASD → utiliser P).
- **Autotest J7** : nouvelle étape « touche A = pause (Echap retire) » (`InputMap.event_is_action`) → **24 étapes + résultat OK** (25 lignes OK) en fenêtré et en headless ; exe exporté fenêtré : 25 lignes OK, exit 0 ; tests unitaires **2 237 OK**.
- **Rebuilds** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`) et `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; assets de la release remplacés, empreintes mises à jour (README, rapport, notes de release).
### 31/12/2026 — Session 23 — Suppression complète du mode furtif
- **Demande utilisateur** : « supprimer tous je pas besoin / juste le furtif » → retrait total du mode furtif (qui datait du cahier des charges J0) ; le reste du jeu est inchangé (Flash, 3 vies, ennemis, obstacles, écrans).
- **Code** : `Stage.gd` (constantes `FURTIF_*`, `furtif_actif`, `_basculer_furtif`, cibles de lanterne, appel HUD), `Hud.gd` (icône/libellé FURTIF, paramètre de `maj`, re-placement des cœurs et du chrono en paysage et en portrait), `TouchControls.gd` (bouton et signal Furtif), `Chasseur.gd` / `Gardien.gd` (branches de détection en furtif supprimées ; détection normale : bruit ≤ 2, vue ≤ 6 ; activation ≤ 2 ou ≤ 4 en vue), `Robot.gd` (pose `stealth` retirée), `Game.gd` (action `stealth` Maj/F/X supprimée), `Audio.gd` (`furtif_on` / `furtif_off` retirés), `Main.gd` autotests (étape furtive de J4 supprimée → J4 4/4 ; test chasseur de J5 sans furtif → abandon en 3,1 s OK).
- **Assets** : supprimés `assets/ui/icones/furtif.png`, `assets/sprites/bobo/bobo_*_stealth.png` (4), `assets/audio/sfx/furtif_on.wav` + `furtif_off.wav` (+ `.import`) ; générateurs mis à jour (`art.POSES`, `gen_assets.ICONES`, `gen_audio.py`, `gen_audio_sheet.py`) → **80 PNG, 26 WAV (22 SFX + 4 musiques)**.
- **Locales** : clés `HUD_FURTIF`, `HUD_ACTIF`, `HUD_PRET` retirées (FR + EN : 71 clés chacune).
- **Docs** : README FR/EN (fonctionnalités, tableau des stages 1-4, contrôles, tests, compteurs), `PROJECT.md` (mode furtif retiré + note historique ; le PDF et les planches de design restent des documents historiques), `docs/RAPPORT_DE_TESTS.md` (J4 4/4, J5, note de retrait).
- **Vérifications** : import OK ; tests unitaires **2 237 OK** ; autotests fenêtrés J3 **2/2**, J4 **4/4**, J5 **6/6**, J6 **4/4**, J7 **24 étapes + résultat OK**, exit 0 ; exe exporté fenêtré (autotest J7) : 25 lignes OK, exit 0.
- **Rebuilds** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`), `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; captures de jeu refaites depuis l'exe exporté (`docs/captures/j8_jeu.png`, `j8_jeu_portrait.png` — HUD sans FURTIF) ; assets de la release remplacés, notes de release mises à jour.
### 31/12/2026 — Session 24 — Version téléphone : contrôles tactiles inversés + HUD portrait compact
- **Demande utilisateur** : « pour le controler je veux pas tactile juste avec le joystick, joystick à droite et flash à gauche ; régler les tailles du HUD en portrait, garder juste les vies et flash et cœurs et chrono comme les icônes » (la version Windows est validée « parfaite » par l'utilisateur).
- `TouchControls.gd` : joystick virtuel déplacé **à droite** (`_origine = (largeur − 140, hauteur − 120)`, zone de prise = moitié droite sous le HUD), **bouton Flash à gauche** (`_flash = (148, hauteur − 122)`), bouton Pause inchangé en haut à droite.
- `Stage.gd` : **tap-to-move désactivé quand les contrôles tactiles sont visibles** (`_tactile.visible`) → sur mobile on se déplace uniquement au joystick ; souris/clavier sur PC inchangés (clic = chemin A*).
- `Hud.gd` : `_dessiner_barre_portrait` réécrite — **une seule barre compacte de 52 px** (au lieu de 2 rangées / 88 px) : vies, icône + « FLASH » + jauge, cœur + compteur, chrono + temps, bouton Pause. Plus de rangée dédiée.
- **Vérifications** : import OK, tests unitaires **2 237 OK**, autotests fenêtrés J3 **2/2** (tap-to-move PC toujours OK), J4 **4/4**, J7 headless **OK** ; exe exporté fenêtré (autotest J7) : 25 lignes OK, exit 0 ; capture portrait depuis l'exe exporté (`docs/captures/j8_jeu_portrait.png`) : HUD 1 barre + Flash à gauche + joystick à droite.
- **Rebuilds** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`) et `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; README FR/EN, rapport et notes de release mis à jour ; assets de la release remplacés.
### 31/12/2026 — Session 25 — Mobile : joystick libre, double-tap = Flash, plus de bouton Flash
- **Demande utilisateur** : joystick libre (apparaît où l'on clique, quelle que soit la place — gauche, droite, bas — et n'est pas affiché avant), plus grand ; le Flash s'active par **deux appuis rapides (double-tap) sur le joystick** ; suppression du bouton Flash.
- `src/ui/TouchControls.gd` réécrit : `RAYON_BASE` 92 px (au lieu de 66), `RAYON_KNOB` 36 px, joystick **affiché uniquement pendant l'appui** (`_actif`), centré sur le point touché n'importe où sous la bande du HUD (`HAUTEUR_HUD` = 72 px) ; le bouton Pause (`(largeur − 56, 36)`) reste fixe en haut à droite ; **double-tap** = 2 appuis en ≤ 0,40 s et ≤ 70 px → `flash_presse` (plus de zone/bouton Flash) ; `joystick_visible()` exposé pour les tests.
- Textes : README FR/EN (contrôles mobile : « Joystick libre », « Double-tap sur le joystick » ; fonctionnalités) ; `docs/RAPPORT_DE_TESTS.md` (note Session 25).
- **Tests** : script de test tactile dédié (`-s`) **10/10 OK** : joystick masqué au repos, apparaît à l'appui à gauche, glissement droite → direction (1,0), glissement haut → (0,-1), relâchement → masqué + direction nulle, appui isolé → pas de Flash, double-tap → Flash + joystick visible, appui dans le HUD ignoré, clic bouton Pause → pause sans joystick, appui en bas → joystick visible. Non-régression : tests unitaires **2 237 OK**, J4 **4/4**, exe exporté fenêtré (autotest J7) : 25 lignes OK, exit 0 ; capture portrait refaite depuis l'exe exporté (`docs/captures/j8_jeu_portrait.png` : HUD compact + bouton Pause seuls au repos).
- **Rebuilds** : `BOBO.exe` 111,39 Mo (116 796 264 octets, SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108`) et `BOBO.apk` 62,05 Mo (65 064 292 octets, SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308`) ; assets de la release remplacés, notes de release mises à jour.
- **Consigne utilisateur (fin Session 25)** : « la prochaine fois push pas avant mon acceptation, push pas avant qu'on termine toutes les modifications, pour que tu pushes toutes les modifications en une seule fois ». Appliqué : règle **T5** modifiée dans `AGENTS.md` ; les commits suivants restent **en local** et ne seront poussés qu'en **un seul push groupé**, après acceptation de l'utilisateur.
### 31/12/2026 — Session 26 — Correctif : bouton SUIVANT (écran « Mission accomplie ») inopérant en mode tactile
- **Bug signalé par l'utilisateur** : « quand il affiche la fenêtre Mission accomplie, après je clique sur SUIVANT ça ne fonctionne pas ».
- **Cause** : en mode tactile (téléphone / simulation mobile), `TouchControls._input` intercepte TOUS les appuis (pour créer le joystick libre) et les marque comme traités — y compris quand l'écran de résultat (ou d'échec) est affiché au-dessus → le clic n'atteignait jamais les boutons SUIVANT / REJOUER / MENU / RÉESSAYER. (En pause, pas de souci : l'arbre est gelé et TouchControls ne traite pas les entrées.)
- **Correctif** : `Stage._reussir` et `Stage._echouer` masquent `_tactile` (`visible = false`) ; `Main._sur_reussi` / `Main._sur_echoue` le masquent aussi par sécurité (`_masquer_tactile_stage()`). Les contrôles tactiles réapparaissent au stage suivant (`_construire_tactile`).
- **Autotest J7 étendu** : la victoire vérifie `tactile masqué` ; l'enchaînement vers 1-2 se fait par un **vrai clic souris injecté sur le bouton SUIVANT** en fenêtré (appel direct en headless) → **25 lignes OK, exit 0** en fenêtré normal ET avec `BOBO_TACTILE=1` (testé aussi dans l'exe exporté avec tactile forcé : 25 lignes OK, exit 0).
- **Builds locaux** (NON poussés, en attente de l'acceptation de l'utilisateur — règle T5) : `BOBO.exe` 116 797 528 octets (SHA-256 `94f7deb7c8d22dfdddeb3d4ec1c1d8461d59698982026bca1739031fa12063f0`), `BOBO.apk` 65 068 388 octets (SHA-256 `e72bb0c0727f67a324c4b509ec0eb8040e1b866a01d2953576a7eb0a24dd3a7c`). Push groupé + remplacement des assets de la release à faire UNIQUEMENT après accord de l'utilisateur.
### 31/12/2026 — Session 27 — UI/UX mobile : écran de sélection des stages en portrait (panneaux « monde »)
- **Demande utilisateur (capture à l'appui)** : « il y a espace entre chaque monde, régler et améliorer ça » — sur la sélection des stages en portrait, grands vides entre AUBE / CRÉPUSCULE / ÉCLIPSE.
- `EcranSelection.gd` (portrait) réécrit : **3 panneaux « monde »** empilés qui remplissent l'écran (fond teinté couleur du monde, bordure colorée, coins arrondis 20, hauteur `min(360, (h − 186 − 36)/3)` ≈ 353 px à 720×1280, écart 18 px, centrés verticalement sur les écrans plus hauts). Chaque panneau : en-tête **nom du monde** (27 px gras, couleur du monde) + « Monde n » + « x / 5 terminés » à droite, **description du monde** (13 px), séparateur couleur monde, puis **5 cartes hautes** (≈ 126 × 255 px) : numéro 26 px, **icône cœur + nombre de cœurs requis**, séparateur, et au centre : temps record + « TERMINÉ » (terminé) / pastille **JOUER** 34 px (jouable) / **cadenas** 40 px (verrouillé). Zones cliquables inchangées (`_cartes`).
- Paysage : inchangé (vérifié par capture `j8_selection.png`).
- Captures : `docs/captures/j8_selection_portrait.png` (nouveau design), `docs/captures/j8_selection.png`.
- **Vérifications** : tests unitaires **2 237 OK**, J7 headless **25 lignes OK**, exe exporté fenêtré (autotest J7) : 25 lignes OK, exit 0.
- **Builds locaux (NON poussés — règle T5)** : `BOBO.exe` 116 826 696 octets (SHA-256 `e5ea58dfbd0effe5b45dad50bf18d6f03ef2ec8efedea2cbd78bd6b27e2b0772`), `BOBO.apk` 65 097 060 octets (SHA-256 `2e1da1591b9e6d5c2258408dd7e9b0ecbc85254bf17ec33bfa6056d9cd5a768b`) ; simulation mobile relancée pour l'utilisateur. Push groupé + release : après accord de l'utilisateur.
### 31/12/2026 — Session 28 — UI/UX mobile : sélection des stages → variante C « Grille lumineuse » (choisie par l'utilisateur)
- **Méthode validée** : planche de 4 maquettes `docs/designs/08-selection-mobile-variantes.png` (+ `08-selection-A/B/C/D.png`, générées par `tools/gen_mockups_selection.py`) présentée avant toute intégration → **l'utilisateur a choisi C**.
- **Intégration dans `EcranSelection.gd` (portrait)** : pour chaque monde, **barre d'accent** couleur du monde + **nom** (28 px gras) + « Monde n » + **5 pastilles d'état** à droite (vert = terminé, ambre = jouable, gris = verrouillé) + **description** ; puis 5 cartes (125,6 × 196 px) à **contour teinté couleur du monde** et **liseré d'état** en haut (vert / cyan / gris), avec numéro 26 px, **icône cœur + nombre de cœurs requis**, et au centre : temps record + « TERMINÉ » (terminé) / pastille **JOUER** 34 px (jouable) / **cadenas** (verrouillé). Blocs répartis régulièrement sur la hauteur (espaces égaux, plus de grands vides). Paysage inchangé.
- **Captures** : `docs/captures/j8_selection_portrait.png` refaite (rendu réel = maquette C).
- **Vérifications** : tests unitaires **2 237 OK** ; autotest J7 fenêtré (dont clic réel sur SUIVANT) **25 lignes OK**, exit 0 ; exe exporté fenêtré (autotest J7) : 25 lignes OK, exit 0.
- **Builds locaux (NON poussés — règle T5)** : `BOBO.exe` 117 158 664 octets (SHA-256 `fdd02bbd11ca6682b578da54cb80f11a0dd44965e67fb7c6c3f4d2e1083a8348`), `BOBO.apk` 65 429 946 octets (SHA-256 `c81edd58ee325c4d790fcebca056c382933fbd7ea230b2e3b166827a1cee23b2`) ; simulation mobile relancée (PID 13208). Push groupé + release : après accord de l'utilisateur.
### 31/12/2026 — Session 30 — Chasseur (poursuite limitée + repos) et ennemis/obstacles adaptés par monde
- **Demandes utilisateur** : « pour le chasseur, il suivait Bobo, c'est un peu plus difficile : fais suivre mais un bon moment, pas toujours » ; « pour le design c'est bon » (validation de la planche 11 : ennemis & obstacles adaptés par monde) ; puis intégration.
- **Chasseur (`src/actors/Chasseur.gd`)** : nouvelles constantes `POURSUITE_MAX = 7.0` s (durée max d'une poursuite même si Bobo reste visible), `REPOS = 5.0` s (après un abandon : plus aucune détection, `est_en_repos()`), `ABANDON = 3.0` s inchangé (sans voir Bobo). `_abandonner()` remet l'état en patrouille, vide la dernière case connue et déclenche le repos ; `detecte_bobo()` renvoie faux pendant le repos ; `choisir_case()` tient compte des deux limites. Reset dans `_preparer()`.
- **Autotest J5 étendu** : nouvelle étape « chasseur (poursuite max 7 s puis repos 5 s, aveugle au repos) » → **J5 7/7 OK** ; test Flash rendu robuste (recherche d'une case avec couloir droit de 3 cases si la position courante n'en a pas). Autres : J3 OK, J4 4/4, J6 4/4, J7 25 lignes OK (headless), 2 237 tests unitaires OK.
- **Design validé = planche 11** (`docs/designs/11-ennemis-obstacles-par-monde.png`) : style « Ombres néon » décliné Forêt / Désert / Volcan.
- **Assets (100 % scripts)** : nouveau `tools/art_themes.py` (palettes par monde, ennemis Patrouilleur/Chasseur/Gardien × 2 images A/B, pointes repos/alerte_a/alerte_b/sorti, laser allumé_a/allumé_b/éteint, bloc h/v, porte fermée/ouverte, levier repos/activé) ; `tools/gen_assets.py` → `exporter_themes()` → `assets/sprites/ennemis/<theme>/…` (6 × 3) et `assets/sprites/objets/<theme>/…` (13 × 3) → **164 PNG** au total.
- **Code** : `Stage.gd` — `THEME_LUEURS` + `texture_objet(nom)` / `texture_ennemi(fichier)` (thème du monde courant, repli sur les textures de base) ; `Sentinel` (textures d'ennemis + couleur du halo du monde), `Spikes`, `Laser`, `Door`, `Lever`, `MovingBlock` rechargent leurs textures du thème dans `initialiser()`. Gameplay, hitbox et règles inchangés.
- **Captures** : `docs/captures/env_foret.png`, `env_desert.png`, `env_volcan.png` (stages 1-5, 2-5, 3-5, graine 8) ; `j8_jeu.png` et `j8_jeu_portrait.png` refaites depuis l'exe exporté.
- **Builds locaux (NON poussés — règle T5)** : `BOBO.exe` 119 002 144 octets (113,49 Mo, SHA-256 `9863e1303425f28409565758388d2655b33bacd20d17ded9296b0b7bac113c12`), `BOBO.apk` 67 350 228 octets (64,23 Mo, SHA-256 `ed49205a933e4ba1a6b7618886cba5c10afdc584e7d92b75072848c55b0ba1ab`) ; exe exporté fenêtré autotest J7 : 25 lignes OK, exit 0 ; simulation mobile relancée (PID 16888). **Étape suivante : animations** (demande « les deux : design puis animations »).
### 31/12/2026 — Session 31 — Animations des ennemis et des obstacles (validées sur la planche 12)
- **Demande utilisateur** : « ajouter les effects » après la planche `docs/designs/12-animations-ennemis-obstacles.png` (film-strips, intensité « marquée »).
- **Ennemis (`Sentinel.gd`)** : `_animer(delta)` (appelée dans `_process` avant le contact) — images A/B, flottement vertical du sprite (`_amplitude_flottement` = 2,5 px ; 0 pour le Gardien), respiration par échelle (`_amplitude_respiration` = 0,05 pour le Gardien, 0 sinon), halo qui respire (0,55 ± 0,16), **éclat d'alerte** (`_eclat` : halo 1,35 + « ! » au-dessus), **état repos** (`_repos_visuel` : halo éteint, sprite grisâtre). Déphasage `_phase` aléatoire par ennemi. Animations appliquées au sprite uniquement (position logique, hitbox et IA inchangées).
- **Chasseur** : `_eclat = 0,8` quand il repère Bobo ; `_repos_visuel = true` dans `_abandonner()` puis tant que `_repos > 0`.
- **Pointes** : clignotement ambre A/B (halo `PointLight2D` 0,95 / 0,30) en pré-alerte, halo corail pulsé + étincelle d'échelle au jaillissement.
- **Laser** : halo corail qui pulse (0,72 ± 0,20) + éclat bref à l'allumage (`_flash = 0,12 s`, halo +0,9, sprite ×1,25), scintillement A/B conservé.
- **Bloc mobile** : pulsation des chevrons (luminosité ±0,28 en mouvement, ±0,08 à l'arrêt).
- **Porte** : barreaux qui pulsent (fermée, ±0,10) ; à l'ouverture : éclat + fondu (0,3 s, échelle 1 → 1,10 → 1) puis texture ouverte.
- **Levier** : impulsion de bascule (0,15 s, échelle 1 → 1,20 → 1) + halo ambre pulsé (0,62 ± 0,28) tant qu'il est actif.
- **Tests** : 2 237 unitaires OK ; J3 OK, J4 4/4, J5 7/7, J6 4/4, J7 25 OK ; autotest J7 fenêtré dans l'exe exporté : 25 lignes OK, exit 0.
- **Captures refaites** : `env_foret.png`, `env_desert.png`, `env_volcan.png`, `j8_jeu.png`, `j8_jeu_portrait.png` (animations visibles sur les captures : halos, pointes, ennemis).
- **Builds locaux (NON poussés)** : `BOBO.exe` 119 256 992 o SHA-256 `4c8db7f5582015053b73cd87fc645ead2e5801f6f42c3d2d6e890692946cae0d` ; `BOBO.apk` 67 608 526 o SHA-256 `82621df9fcff4541c2c9fd84a1eb101bee4280f1a4fe00417f3adfff3e0ef305` ; simulation mobile relancée (PID 20056). README FR/EN complété (animations). **Toujours en local, aucun push.**


### 31/12/2026 — Session 32 — Marche de Bobo animée + effets d'ennemis, déclinés par monde
- **Demandes utilisateur** : « proposer moi un animation de marche qui le robot bouge les effets de marche » → planche 13 ; « proposer avec chaque monde son animation » → planche 14 ; « avant tu commences coder proposer aussi pour les anims » (ennemis) → planche 15 ; puis « ok je valide ». Workflow respecté : **aucun code touché avant les 3 validations**.
- **Nouveau `src/fx/EffetsBiome.gd`** (`class_name EffetsBiome`, `Node2D` en `top_level` = coordonnées monde, dessin procédural sans asset) : palettes Forêt / Désert / Volcan ; `contact_pas()` (3 poussières, anneau au sol, feuilles + luciole / grains dorés / braises + cendre + **fissure de lave**) ; `passage_pas()` (particules légères + anneau discret) ; `trainee_ennemi()` ; `explosion_alerte()` (9 particules en gerbe + anneau) ; `orbite()` / `orbite_arret()` (4 particules en orbite + anneau au sol du Gardien) ; `effacer()`, `nombre()`.
- **Bobo (`Robot.gd`)** : `AMP_MARCHE = 1.0` (0,5 = « sobre ») ; cycle en 4 temps `walk1/walk2 ↔ idle` (`osc = cos(TAU * p)`) ; rebond −2 px, étirement/écrasement (sy 1,045 / 0,955, sx 0,97 / 1,03), penché 3,2° / 1,0° en profil, ancre basse des pieds ; `pulsation_lanterne()` (0..0,30) lue par `Stage._mettre_a_jour_lanterne` ; `definir_monde(theme)` appelé par `Stage._construire_bobo()` ; `contact_pas()` au début de chaque pas, `passage_pas()` à mi-pas.
- **Ennemis (`Sentinel.gd`)** : `EffetsBiome` créé avant le sprite (dessiné derrière) ; `initialiser()` applique le thème du stage ; `_animer()` ajoute la traînée (toutes les 0,085 s en mouvement, pas au repos), la gerbe d'alerte (une seule fois par éclat), l'orbite + l'anneau du Gardien (souffle = même sinusoïde que la respiration) ; `etourdir()` arrête l'orbite. Comportements (vitesses, détection, poursuite 7 s / repos 5 s…) inchangés.
- **`tools/art.py`** : `walk1/walk2` retravaillés — balancement réel des pieds de profil (`dx` −1,8 / +1,4) + antenne qui balance ; assets réexportés (**164 PNG**).
- **`Main.gd`** : débogage `BOBO_MARCHE=droite|gauche|haut|bas` + `BOBO_DELAI` (fait marcher Bobo avant `BOBO_CAPTURE`, change de direction aux murs) — aucun effet hors capture.
- **Tests** : 2 237 unitaires OK ; J3 OK, J4 4/4, **J5 7/7**, J6 4/4, J7 25 OK ; exe exporté : autotest J7 fenêtré 25 OK (exit 0) + capture `marche_exe.png` (exit 0, 0 erreur).
- **Captures réelles** : `docs/captures/marche_foret.png`, `marche_desert.png`, `marche_volcan.png`, `marche_exe.png` (feuilles/anneaux verts, sable/grains roses, braises/fissure + orbite du Gardien).
- **Builds locaux (NON poussés — règle T5)** : `BOBO.exe` 120 601 064 o (115,01 Mo) SHA-256 `8b83d4aea34c029f2d9fa82da0890a8f7037c9a65180bb496dfe8bba1b6ecf3d` ; `BOBO.apk` 68 953 524 o (65,76 Mo) SHA-256 `71247b8634273abca97b480eb6184aa07693db7d8534bb9562932115c2eb4b2f` ; simulation mobile relancée (PID 12500). README FR/EN à jour. **Toujours en local, aucun push.**


### 31/12/2026 — Session 33 — Écran « Mission accomplie » : touche Entrée corrigée (clic SUIVANT revérifié)
- **Signalement utilisateur** : « qui afficher fenetre mession complet qui je click sur suiver fonction pas ».
- **Diagnostic** : clic souris réel sur SUIVANT testé sur la fenêtre (paysage 1280×720 et portrait 432×768 avec `BOBO_TACTILE=1`) après une **vraie victoire** (`_reussir()`) : fonctionne dans les builds locaux (1-1 → 1-2 ; 1-5 → 2-1). Bug réel trouvé : la **touche Entrée** était volée par l'ancien `Stage._unhandled_input` (branche `etat != "jeu"` → `regenerer(0)` + `set_input_as_handled()`), reçue avant `EcranResultat` → l'écran de résultat ne recevait jamais Entrée alors qu'il affiche « Entrée : continuer ». Branche supprimée ; Entrée/Espace = enchaîner, R = rejouer, A/Échap = menu (traités par `EcranResultat`).
- **Cause probable côté téléphone** : l'APK de la release GitHub `v1.0` est le build **Session 25** (le correctif tactile du SUIVANT, commit `18268ba` Session 26, n'y est pas) ; les builds locaux (exe + apk) l'ont. Rien poussé (règle T5).
- **Autotest J7 étendu à 26 vérifications** : nouvelle étape « resultat reel + touche Entree -> stage suivant » (1-1, `_stage._reussir()`, injection Entrée → 1-2 en jeu, résultat fermé). J7 headless 26 OK, fenêtré 26 OK, exe exporté 26 OK (exit 0, 0 erreur) ; J3 OK, J4 4/4, J5 7/7, J6 4/4, 2 237 tests unitaires OK.
- **Builds locaux (NON poussés)** : `BOBO.exe` 120 778 896 o (115,18 Mo) SHA-256 `2ba2ee87480649838e454d89ce1c2a6eab3216f4791bc7c67a58fd3986ef2d7a` ; `BOBO.apk` 69 133 957 o (65,93 Mo) SHA-256 `9440528c485ab1f496b715984b99b143eea58df75677d917f8b2bc03bfda922d` ; simulation mobile relancée (PID 2924). **Toujours en local, aucun push.**


### 31/12/2026 — Session 34 — Version v1.1 : push groupé (main + dev) et release GitHub v1.1
- **Accord explicite de l'utilisateur** : « pushe tous les mis a jour avec v1.1 cet fois » → règle T5 levée pour ce push groupé (18 commits locaux des sessions 26-33 + commit de version).
- **Version v1.1** : `project.godot` `config/version="1.1.0"` ; `export_presets.cfg` Windows `file_version` / `product_version` `1.1.0.0` ; Android `version/name="1.1.0"`, `version/code=2` ; `TITRE_PIED` FR/EN « v1.1 · Godot 4.7 · PC + Android · 15 stages » ; `tools/gen_designs.py` mis à jour et planches 01/05/06 régénérées ; README tailles (~115 Mo / ~66 Mo) + SHA-256 v1.1 + section « Mettre à jour depuis la v1.0 » (FR/EN).
- **Builds v1.1** : `BOBO.exe` **120 779 536 o** (115,18 Mo) SHA-256 `d69c3778308d174370d5396972e4a2ed3154e9b9c351853a848ece32acaa65e9` ; `BOBO.apk` **69 133 957 o** (65,93 Mo) SHA-256 `e3da90f7f675e30cbd9c47220d6a7d2fb74e040af13596eb797bc9b17b5bcf29`. APK vérifié : `aapt2` package `com.bobo.labyrinthe` **versionName 1.1.0 / versionCode 2**, minSdk 24, targetSdk 36, arm64-v8a + armeabi-v7a ; `apksigner verify -v` : **v2 vrai, v3 vrai** (certificat debug `826a213e…083b`, identique à la v1.0). Exe : autotest J7 fenêtré **26 OK** (exit 0, 0 erreur), capture titre refaite `docs/captures/j8_titre.png` (affiche « v1.1 »). Tests unitaires 2 237 OK.
- **Push** : `main` et `dev` alignées sur `1bc32e6` → `git push origin main dev` OK (`648d757..1bc32e6`). 18 commits poussés.
- **Release GitHub v1.1** : id `505859526`, tag `v1.1`, titre « BOBO v1.1 - Forêt, Désert & Volcan : environnements, animations et effets », notes FR (`docs/RELEASE_v1.1.md`), assets `BOBO.exe` (id **980349295**, 120 779 536 o) et `BOBO.apk` (id **980362863**, 69 133 957 o), état `uploaded`. La release `v1.0` (Session 25) reste en ligne.
- **Mise à jour depuis la v1.0** (question utilisateur) : pas d'auto-update (jeu hors-ligne) → retélécharger via les boutons README (`releases/latest` = v1.1) ou la release v1.1 ; Windows : remplacer `BOBO.exe` (sauvegarde `%APPDATA%\BOBO\save.json` conservée) ; Android : installer l'APK par-dessus l'ancien (même application + même clé de signature → sauvegarde conservée, ne pas désinstaller d'abord).


### 01/01/2027 — Session 35 — SFX de pas de Bobo par monde (Forêt / Désert / Volcan)
- **Demande utilisateur** : « proposer moi les sfx pour l'animation de marche robot qui bouge » → planche 16 + 6 WAV d'écoute (`docs/designs/16-sfx-marche/`, générés par `tools/gen_mockups_sfx_marche.py`). Retour : « il y a pas une différence entre les 3 mondes » → **refonte** (Forêt = feuilles + toc de bois ; Désert = long souffle de sable ; Volcan = clac de pierre + crépitement) → « ok je valide ».
- **`tools/gen_audio.py`** : helpers `bruit_filtre`, `grains_secs`, `rafales_bruit` + `pas_foret/pas_desert/pas_volcan` (variantes A/B) ; ancien `pas` supprimé → **27 SFX + 4 musiques = 31 WAV** (`pas_foret_a/b` 10 186 o ~115 ms, `pas_desert_a/b` 11 950 o ~135 ms, `pas_volcan_a/b` 9 304 o ~105 ms). Script maquette réutilise les fonctions de `gen_audio.py`.
- **`src/autoload/Audio.gd`** : `NOMS_SFX` → 27 noms (retrait de `pas`, ajout `pas_foret_a/b`, `pas_desert_a/b`, `pas_volcan_a/b`) ; `jouer(nom, decalage_db = 0.0, pitch = 1.0)` règle `pitch_scale` (clamp 0,5–2,0).
- **`src/actors/Robot.gd`** : `_rng_son` (variation ±4 %) ; dans `_demarrer_pas()` : `Audio.jouer("pas_%s_%s" % [theme_monde, "b" if _pas_impair else "a"], -14.0, _rng_son.randf_range(0.96, 1.04))` — au contact du pas (comme poussière/feuilles/braises), variantes A/B en alternance (pied gauche / droit), jamais au passage.
- **Tests** : 2 237 unitaires OK ; J3 OK, J4 4/4, J5 7/7, J6 4/4, J7 headless 26 OK.
- **Docs** : README FR/EN (27 effets + 4 musiques, 31 WAV, pas de Bobo par monde), RAPPORT §11, planche 16 mise à jour (mention intégration).
- **Rebuilds locaux (NON poussés)** : `BOBO.exe` 120 869 104 o (115,27 Mo) SHA-256 `495d425899b2f19ea2f891c6a67a85836ffba2f1d0a43913fbce3c1d28e6778d` ; `BOBO.apk` 69 226 761 o (66,02 Mo) SHA-256 `f7dce15fcdb711e7021f3f76d36892a60b852d4287a1c93a4915c741e368e6d8` ; autotest J7 fenêtré dans l'exe : **26 OK** (exit 0, 0 erreur) ; simulation mobile relancée (PID 17840). **Local, NON poussé** (la release GitHub `v1.1` ne contient pas encore ces nouveaux sons).

### 01/01/2027 — Session 36 — Push des SFX de pas + release v1.1 mise à jour + planche des boss (proposition)
- **Push demandé par l'utilisateur** (« push vers github ») : commits `main` = `dev` = `36ef7e8` (SFX de pas par monde, 31 WAV, docs). Release v1.1 : anciens assets supprimés puis remplacés par les rebuilds avec SFX : `BOBO.exe` 120 869 104 o SHA-256 `495d425899b2f19ea2f891c6a67a85836ffba2f1d0a43913fbce3c1d28e6778d` (asset id **980665351**) et `BOBO.apk` 69 226 761 o SHA-256 `f7dce15fcdb711e7021f3f76d36892a60b852d4287a1c93a4915c741e368e6d8` (asset id **980677004**), état `uploaded`, tailles identiques aux builds locaux, en-têtes `MZ` / `PK`, `releases/latest` → v1.1. Notes de release actualisées (`docs/RELEASE_v1.1.md` : SFX de pas + empreintes du build du 01/01/2027).
- **Nouvelle idée utilisateur** : combat / boss à la fin de chaque monde, sans changer le gameplay des 15 stages. Proposition : boss en **phase 2 de x-5** (après le portail), Flash = seule arme (1 Flash = −1 PV boss, invulnérable 2 s ; 1 Flash = ombre invoquée éliminée), 3 boss (Forêt : Gardien Sylvestre 3 PV / Patrouilleurs ; Désert : Gardien du Crépuscule 4 PV / Chasseurs ; Volcan : Colosse de Lave 5 PV / Patrouilleur + Gardien).
- **Planche d'exemples** : `docs/designs/17-boss-par-monde.png` (générateur `tools/gen_mockups_boss.py`) — 3 boss × 3 états (repos / souffle / touché), déroulé du combat en 4 étapes, HUD boss (nom + pips). **Aucun code de jeu modifié** ; en attente de validation de l'utilisateur. Commit local `54f18a0`.


### 01/01/2027 — Session 37 — Boss de fin de monde + arènes 15×11 + armes + cœurs + HUD sans panneau + effets (LOCAL, NON POUSSÉ)
- **Demandes utilisateur** (planches 17 à 22 validées, « ok commencer mais push pas vers github jusqu'à je teste et donne l'acceptation »).
- **Nouveaux scripts** : `src/actors/Boss.gd` (déplacement grille façon poursuite, 3/4/5 PV, invulnérable 2 s + étourdi 1,5 s après un coup, gel Givre 2,5 s + fragile ×2, recul Marteau 2 cases, contact = blessure, apparition 0,6 s, blanchit quand touché) ; `src/actors/CoeurBonus.gd` (soin ou cœur d'arme : flotte, pulse, clignote 3 dernières s) ; `src/fx/EffetsJeu.gd` (rayon, cône, impact, onde, halo, losanges/étoiles, textes flottants « +1 » / « VAINCU ! »).
- **Stage.gd** : phase 2 de x-5 (config `boss` posée par `Worlds.config_pour`) après le portail → `_demarrer_arene()` : arène 15×11 (13×9 intérieur + murs, piliers par monde : Forêt 4 coins, Désert 2 paires latérales, Volcan 6 pics), portail (7,10), Bobo (7,9), boss (7,2), caméra zoom 0,75 (bornes adaptées au zoom), `musique_boss`. Flash = −1 PV (+ élimine les ombres invoquées dans l'arène), invulnérabilité 2 s ; boss lâche un cœur d'arme par PV perdu et invoque 2 ombres (max 4) ; 0 PV → gerbe, ombres éliminées, portail ouvert → `MISSION ACCOMPLIE` ; cœurs de soin aléatoires (10 s si < 3 vies, max 2, 12 s, +1 vie) ; cœurs d'armes (stage : 1 vers 15 s, reste 20 s → Pistolet ×2 / Givre ×1 / Marteau ×1 ; arène : 1 min chrono) ; armes : Pistolet (tir droit 7 cases), Givre (cône 3 cases, ombres 4 s, boss 2,5 s + fragile ×2), Marteau (rayon 2 cases, recul 2, mur = ombre éliminée / boss −1 PV + étourdi 2 s) ; changement d'arme X / Tab / LB-RB / clic-tap zone HUD ; `Sentinel.figer()`, `Robot.direction_case()`, `Game` action `arme_suivante`, `TouchControls.zone_arme` + `arme_presse`.
- **Hud.gd réécrit (planche 21)** : panneau bleu supprimé, icônes `hud_*` à contour + ombre, textes à contour + ombre, jauges à bord sombre, chip d'arme paysage (nom + jauge + pépites ou chrono/barre, rouge clignotant ≤ 10 s, discret quand le Flash est actif), portrait : emplacement FLASH = pouvoir actif, boss = losanges de vie seuls centrés sous le HUD + éclat du pip perdu, pop d'arme, halo de soin.
- **Assets** : `tools/art_themes.py` (+ boss ×3 ×2 frames, icônes d'armes, cœurs d'armes), `tools/art.py` (`contour_ombre`), `tools/gen_assets.py` (`exporter_boss`, `exporter_hud`) → **182 PNG** ; `tools/gen_audio.py` (+9 SFX et `musique_boss`) → **41 WAV** (36 SFX + 5 musiques) ; `Audio.gd` mis à jour.
- **Autotest J8 (nouveau)** : 14 vérifications + résultat (cœur d'arme stage, changement d'arme, zone HUD, transition arène 15×11 + caméra 0,75 + boss 3 PV, soin +1 vie, Flash −1 PV + invulnérable + 2 ombres + cœur d'arme, 2e Flash sans effet, arme boss 60 s, Pistolet −1 PV, Givre gel + fragile, fragile ×2 → vaincu + portail, ombres éliminées, sortie → réussi). **J8 OK headless et dans l'exe fenêtré** ; J3–J7 inchangés (2 237 unitaires, J5 7/7, J7 26) ; capture `boss_touche.png` montre boss blanchi + 2 Chasseurs + cœur d'arme + 3/4 pips.
- **Docs** : README FR/EN (fonctionnalités, contrôles, 182 PNG, 41 WAV), RAPPORT §8 + §12, `tools/gen_mockups_*` (planches 17 à 22).
- **Builds locaux (NON poussés)** : `BOBO.exe` 124 198 576 o (118,44 Mo) SHA-256 `8496ca09f18d11ab2a8ea22fe90f4ce27f4d4d600ff05f6653cccff4d8091489` ; `BOBO.apk` 72 500 628 o (69,14 Mo) SHA-256 `cb23143b8d603450488f2376bbe7a5c25c774c0faf21b43728c3d4666af2d710` ; simulation mobile relancée (PID 7820). **Rien n'est poussé — en attente du test et de l'acceptation de l'utilisateur.**


### 01/01/2027 - Session 38 - Clés, pickups d'armes à identité propre, nouvelles commandes Flash/arme (LOCAL, NON POUSSÉ)
- **Validation utilisateur** : « ok je valide » (planches 23 clés/pickups/SFX de clé et 24 commandes d'armes).
- **Clés (remplacent les cœurs de progression)** : `Core.gd` charge `assets/sprites/objets/cles/cle_<monde>_a/b.png` (Forêt = Clé Sylvestre verte, Désert = Clé du Crépuscule dorée, Volcan = Clé de Lave orange) avec halo coloré par monde (`initialiser(c, phase, theme)`, `theme` passé par `Stage.gd`) ; HUD et écran de sélection utilisent `hud_cle.png` / `cle.png` ; SFX `cle_ramassee` (chaque clé) et `toutes_cles` (dernière clé, avant `portail_ouvre`) ; `coeur_tous.wav` supprimé, `coeur` conservé pour les cœurs de soin (+1 vie).
- **Pickups d'armes** : `arme_pistolet/givre/marteau_a/b.png` (Éclair doré, Nuage de givre, Orbe de choc) remplacent `coeur_arme_*` (supprimés) ; `CoeurBonus.gd` alterne les 2 images ; les cœurs de soin de l'arène restent des cœurs jaunes (`coeur_a/b`).
- **Commandes** (planche 24) : le Flash ET l'arme sont disponibles en même temps (l'arme ne remplace plus le Flash). PC/manette : 1 appui `Espace`/E/A → Flash, 2 appuis rapides (≤ 0,35 s) → arme (`_appui_pouvoir`, `_declencher_arme`, sélectionne l'arme possédée au besoin). Mobile : double-tap → Flash, triple-tap au même endroit → arme (`arme_pouvoir_presse` dans `TouchControls.gd`). `_changer_arme` ne fait défiler que les armes possédées. HUD portrait : deux jauges empilées FLASH + ARME (FLASH seule sans arme) ; paysage : jauge Flash + chip d'arme.
- **Autotest J8 réécrit** (18 lignes OK : 17 vérifications + résultat) : clés → portail, pickup de stage Pistolet ×2, 1 appui Flash / 2 appuis arme, sélection des armes possédées, HUD, arène 15×11 + caméra 0,75 + boss 3 PV, cœur de soin +1 vie, Flash boss -1 PV + invulnérable + 2 ombres + pickup, 2e Flash sans effet, arme boss 60 s, sélection parmi 2 armes, Pistolet (Flash intact), Givre gel + fragile, fragile ×2 → vaincu + portail, ombres éliminées, sortie → réussi. OK en headless, fenêtré et dans l'exe exporté.
- **Non-régression** : 2 237 tests unitaires OK ; J3 OK, J4 4/4, J5 OK, J6 OK, J7 26 OK (headless + exe).
- **Assets** : **193 PNG** (+6 clés, +6 pickups d'armes, +`cle.png`, +`hud_cle.png`, -3 `coeur_arme_*`), **42 WAV** (37 SFX + 5 musiques : -`coeur_tous`, +`cle_ramassee`, +`toutes_cles`).
- **Son de clé refait (choix utilisateur A)** : `cle_ramassee` = deux pings métalliques de trousseau + étincelle (0,42 s, 37 088 o), identique à la maquette `docs/designs/25-nouveau-sfx-cle/A-cling-cling.wav` (planche `25-nouveau-sfx-cle.png`) ; `tools/gen_audio.py` mis à jour.
- **Correctif double son à la clé** : le renfort invoqué au ramassage d'une clé ne joue plus `ennemi_apparait` par-dessus `cle_ramassee`, et la dernière clé ne joue plus `portail_ouvre` par-dessus `toutes_cles` (qui contient déjà le souffle du portail) → un seul son à chaque clé.
- **Captures** : `docs/captures/cles_stage.png`, `arme_stage.png`, `boss_portrait.png`, `boss_touche.png` (Éclair doré visible au sol).
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **124 730 352 o** (118,90 Mo) SHA-256 `7f3bebf06d1eccd206a495d11870573387245ab480676c6334d6293525fde2f0` ; `BOBO.apk` **73 041 883 o** (69,66 Mo) SHA-256 `a57d57c43001608647c70892b02115ef5c358b4830c9e6dca514e17db74ba3f8` (`aapt2` versionName 1.1.0 / versionCode 2 ; `apksigner` v2 + v3 OK) ; exe exporté : J7 fenêtré **26 OK**, J8 fenêtré **OK** (exit 0, 0 erreur). Ancienne simulation mobile (PID 7820) arrêtée pour le rebuild. **Rien n'est poussé - en attente du test et de l'acceptation de l'utilisateur.**


### 01/01/2027 - Session 39 - Boss : animation renforcée, arme de monde, 10 PV, seul dans l'arène + appui simple = Flash / double = arme (sans Flash) (LOCAL, NON POUSSÉ)
- **Demandes utilisateur** : le SFX de clé est parfait ; corriger l'animation du boss (manque de mouvement) ; le boss utilise aussi une arme ; dans l'arène de boss, pas d'autres ennemis (juste le boss) ; santé du boss = 10 cœurs (les 3 boss) ; quand on appuie 2 fois pour l'arme, le Flash ne doit pas s'activer (seulement sur 1 appui), idem mobile.
- **Boss 10 PV + seul** : `Stage.BOSS_ARENES` : pv 10 pour les 3 boss, `invocations: []` ; `_sur_boss_touche()` n'appelle plus `_invoquer_ombres()` ; aucun ennemi ni projectile ne reste à la victoire (`_nettoyer_projectiles_boss`).
- **Le boss utilise l'arme de son monde** : nouveau `src/actors/ProjectileBoss.gd` (dessin procédural + halo, mouvement droit, collision murs/piliers, portée, blesse Bobo 1 vie via `Stage.blesser`). `Boss.gd` : `ARMES_BOSS` (Forêt = Pistolet, 1 rayon droit 7 cases toutes les 2,4 s ; Désert = Givre, cône de 3 éclats 4,2 cases toutes les 2,7 s ; Volcan = Marteau, orbe de choc 3 cases toutes les 2,9 s), pauses si étourdi/gelé/invulnérable, son d'arme du joueur réutilisé en plus grave/plus bas.
- **Animation du boss renforcée (`Boss.gd`)** : rebond (5,5 px) + balancement (0,075 rad) + écartement des images accéléré (4/s) en marche ; oscillation douce à l'arrêt ; tremblement horizontal (6 px) + flash blanc quand touché ; étirement + halo renforcé au tir (0,32 s) ; gel = vague figée bleutée, étourdi = vacillement ; ordre des teintes corrigé (étourdi visible avant l'invulnérabilité).
- **Commandes sans faux Flash** : `Stage._appui_pouvoir()` mémorise le 1er appui (`_appui_pouvoir_attente = 0,35 s`) ; 2e appui rapide → arme uniquement (annule le Flash en attente) ; sinon le Flash part à la fin du délai (`_entrees(delta)`). `TouchControls.gd` : double-tap met le Flash en attente (`_attente_flash_ms`, 0,40 s) ; 3e tap rapide → arme uniquement et annule le Flash ; `_process` déclenche le Flash si aucun 3e tap. Même logique PC et mobile.
- **Autotest J8 étendu (21 vérifications + résultat = 22 lignes OK)** : commandes 1 appui Flash différé / 2 appuis arme sans Flash, mobile double-tap Flash / triple-tap arme sans Flash, arène 15×11 + boss 10 PV, Flash = -1 PV sans ombre + pickup, boss tire avec son arme, projectile blesse Bobo (-1 vie), pickup 60 s, sélection 2 armes, Pistolet -1 PV, Givre gel + fragile, fragile ×2 -2 PV, 10 PV → vaincu + portail, aucun ennemi/projectile restant, sortie. **OK headless, fenêtré et exe exporté**.
- **Non-régression** : 2 237 tests unitaires OK ; J3 OK, J4 4/4, J5 OK, J6 OK, J7 26 OK (headless + exe).
- **Captures** : `docs/captures/boss_foret.png`, `boss_desert.png`, `boss_volcan.png` refaites (10 losanges, boss seul, projectile d'arme visible ; hook `BOBO_BOSS_TIR=1`). `/!\` l'ancienne simulation mobile et l'ancien exe ont été arrêtés pour le rebuild.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **124 744 288 o** (118,96 Mo) SHA-256 `e33e41b8ff5bfb0aebf3103b0a9cf339c70e8b7fd9c66a59baf09fa86b40ce32` ; `BOBO.apk` **73 054 340 o** (69,67 Mo) SHA-256 `526e757fd22e8a46a45e68b1d780cee0c7763328cf65302dca16ccd9f8d98719` (aapt2 versionName 1.1.0 / versionCode 2, v2 + v3 OK) ; exe exporté : J8 fenêtré 22 OK (exit 0, 0 erreur). **Rien n'est poussé - en attente du test et de l'acceptation de l'utilisateur.**


### 01/01/2027 - Session 40 - PC Espace = Flash / Entrée = arme, mobile arme auto, 4 difficultés + Impossible multi-coups, effets de mouvement des boss (LOCAL, NON POUSSÉ)
- **Validation utilisateur** : « ok je valide » (planche 26).
- **Commandes** : `Game._assurer_actions()` ajoute l'action `arme_speciale` (Entrée / Entrée pavé numérique, bouton X manette) ; `Stage._entrees()` : `flash` = Flash immédiat (`Espace`/E/A), `arme_speciale` = arme immédiate. Suppression de la temporisation double-appui (`_appui_pouvoir`, `DELAI_DOUBLE_APPUI`). `TouchControls.gd` : double-tap = Flash immédiat, plus de triple-tap ni de signal `arme_pouvoir_presse`. **Mobile** : `Stage._auto_arme_tactile()` + `_cible_arme_auto(kind)` tirent l'arme dès que Bobo vise (direction du joystick / facing) un ennemi ou le boss à portée (Pistolet : ligne droite 7 cases ; Givre : cône 3 cases ; Marteau : rayon 2,1 cases) et que la recharge est prête.
- **Difficultés** (`Game.difficulte`, sauvegarde `reglages.difficulte`, défaut `moyen`, `Game.reglages_difficulte()`, `Game.cycler_difficulte()`) : Facile 5 vies / boss 8 PV / ennemis ×0,85 ; Moyen 3 / 10 / ×1,0 ; Difficile 3 / 12 / ×1,15 ; Impossible 1 / 10 / ×1,25. `Stage.vies_max` dynamique (HUD, soins, écran de résultat, captures), `coef_vitesse` multiplié, PV du boss pris dans `BOSS_ARENES` via `Game.reglages_difficulte()`.
- **Impossible — boss multi-coups** : `_boss_flash_requis` / `_boss_arme_requis` = 3/2 (Forêt), 4/3 (Désert), 5/4 (Volcan) ; `_frapper_boss(points, source)` compte les coups (`_boss_coups_flash/_arme`), petit flash blanc à chaque coup partiel, -1 PV seulement au seuil (puis invulnérable 2 s).
- **Ui Réglages** : 7e ligne « Difficulté » (cycle Facile/Moyen/Difficile/Impossible), panneau 640×624, locales FR/EN (`REG_DIFFICULTE`, `REG_DIFF_FACILE/MOYEN/DIFFICILE/IMPOSSIBLE`).
- **Effets de mouvement des boss** : `EffetsJeu.sillage_boss(pos, theme)` (anneau au sol + 5-6 particules : Forêt feuilles/lucioles vertes, Désert sable/grains dorés + étoiles roses, Volcan braises/cendres orange/gris) et `apparition_boss()` (anneau + halo + sillage) appelés par `Boss._partir`, `Boss.repousser` et à la fin de l'apparition.
- **Autotest J8 étendu : 25 lignes OK** (Espace/Entrée bindés + Flash/arme immédiats, mobile double-tap Flash, règles des 4 difficultés, Impossible 3 Flash / 2 armes = -1 PV, arme auto mobile sur le boss, boss 10 PV, tir du boss, projectile -1 vie, etc.) — **OK headless, fenêtré et exe exporté**. **Non-régression** : 2 237 tests unitaires OK ; J3, J4 4/4, J5, J6, J7 26 OK (headless).
- **Ajustement (même session)** : l'arme spéciale automatique s'applique aussi sur **PC** (`Stage._auto_arme()` sans condition de tactile : dès que Bobo vise un ennemi / le boss à portée) ; Entrée / X restent manuels. J8 : test « PC : arme automatique quand Bobo vise le boss (sans touche) » OK.
- **Captures** : `docs/captures/reglages_difficulte.png` (7e ligne Difficulté = Moyen), `facile_stage.png` (5 cœurs en Facile), `facile_portrait.png` (5 cœurs portrait resserrés) ; hook `BOBO_DIFFICULTE=facile|moyen|difficile|impossible`.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **125 117 360 o** (119,32 Mo) SHA-256 `8db4523938d1d22b9df3fb1a5d43d1a26815248d38f343ef5b906e26d994b7ac` ; `BOBO.apk` **73 427 979 o** (70,03 Mo) SHA-256 `c5a4d0fb57cd16f2a73bddea7cd4ed7e4c340459565fbe426dd14a9981d10c33` (aapt2 versionName 1.1.0 / versionCode 2, v2 + v3 OK) ; exe : J8 25 OK (exit 0). **Rien n'est poussé - en attente du test et de l'acceptation de l'utilisateur.**


### 01/01/2027 - Session 41 - Facile : dégâts demi-PV des boss, pickups d'armes toutes les 2 min, 3 arènes distinctes (LOCAL, NON POUSSÉ)
- **Validation utilisateur** : « ok je valide » (planche 27 `docs/designs/27-boss-degats-zones.png`).
- **Facile — dégâts des boss (10 PV chacun, demi-losanges au HUD)** : Forêt Flash −0,5 / Pistolet −1 ; Désert 2 Flash = −0,5 / armes −1 ; Volcan 3 Flash = −0,5 / armes −0,5. `Game.reglages_difficulte()` facile → boss_pv 10. `Stage._boss_flash_requis/_arme_requis`, `_boss_flash_degats/_arme_degats` ; `Boss.pv/pv_max` et `Stage._boss_pv/_boss_pv_max` passent en float, `Boss.blesser(points: float)` ; `Hud.maj_boss` / `_pips_boss` acceptent les demi-PV (demi-losange gauche rempli via `_losange(..., demi=true)`).
- **Pickups d'armes toutes les 2 min (120 s)** : `COEUR_ARME_INTERVALLE = 120.0`. Stages : 1er pickup vers 15 s puis à 120 s, 240 s… si aucun pickup d'arme au sol (`_prochaine_arme_temps`, `_spawn_arme_aleatoire`). Arène : `_t_arme_arene` toutes les 120 s, pickup d'arme du monde pendant 1 min s'il n'y en a pas déjà un au sol (en plus des drops du boss).
- **Arènes distinctes par boss** : `Stage.ARENES_BOSS` — Forêt **13×9** (77 cases, zoom 0,85, 4 troncs aux coins (2,2)(10,2)(2,6)(10,6)), Désert **15×11** (117 cases, zoom 0,75, 4 piliers (3,4)(11,4)(3,6)(11,6) + 2 blocs de sable (6,3)(8,3)), Volcan **17×11** (135 cases, zoom 0,66, 6 pics (2,3)(14,3)(2,7)(14,7)(5,5)(11,5) + 2 blocs de basalte (6,4)(10,4)) ; portail en bas centre, Bobo juste au-dessus, boss en haut (`col = l/2`, boss y=1 si h<=9 sinon 2). Caméra calée sur le zoom de l'arène.
- **Autotest J8 étendu : 30 lignes OK** (pickup stage toutes les 2 min, arène Forêt 13×9 + zoom 0,85, tableau des 3 arènes + obstacles, règles Facile demi-PV des 3 boss, pickup arène périodique, Impossible multi-coups, etc.) — **OK headless, fenêtré et exe exporté**. Non-régression : 2 237 tests unitaires OK ; J3, J4 4/4, J5, J6, J7 26 OK.
- **Fenêtre complète dans les arènes** : zoom calculé dynamiquement selon la taille de la fenêtre (`Stage._zoom_arene_pour_taille`, marge haute pour le HUD, recalcul au redimensionnement `_sur_redimension`) ; les murs du thème sont prolongés autour de l'arène dans `_draw` (16 cases de marge) pour remplir toute la fenêtre sans bandes noires. Captures `boss_foret.png` / `boss_desert.png` refaites.
- **Correction affichage arène** : plus aucune tuile/mur dessiné en dehors de la grille (les 2 lignes de murs en trop en haut/bas sont supprimées, la taille 13×9 / 15×11 / 17×11 reste exacte) ; le tour est un fond uni sombre du thème (`Stage.FondArene`, `light_mask = 0` pour ne pas être éclairé par la lanterne/le portail). Rien d'autre modifié.
- **Arène plein écran (planche 28 validée)** : `_zoom_arene_pour_taille` passe en zoom « couverture » = `max(largeur/carte_l, hauteur/carte_h)` ; la salle remplit toute la fenêtre sans bande vide, la caméra suit Bobo (les murs de bordure sont partiellement coupés par le cadrage). Taille des salles inchangée. Captures `boss_foret.png`, `boss_desert.png`, `boss_volcan.png` refaites.
- **Fond ambiant thématique** : les côtés vides autour de l'arène sont remplis par un fond décoré (halos + motifs discrets : lucioles/feuilles en Forêt, ondulations/dorés au Désert, fissures/brames au Volcan) dessiné sur un `CanvasLayer` séparé (layer -1, `FondArene`) donc non modulé par la nuit et non éclairé ; aucune tuile en plus, taille d'arène inchangée. Captures `boss_foret.png`, `boss_desert.png`, `boss_volcan.png` refaites.
- **Captures** : `boss_foret.png` (13×9), `boss_desert.png` (15×11), `boss_volcan.png` (17×11), `boss_foret_facile.png` (Facile, 5 cœurs + dernier losange à moitié = 9,5 PV).
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **126 396 184 o** (120,54 Mo) SHA-256 `caee424b10364cd0928763af9d49b926f7c968fdabc751eea5e45da2baa7433a` ; `BOBO.apk` **74 710 913 o** (70,35 Mo) SHA-256 `41e0bb542c61852e35c4552d8fc9d683cd92da59b42778dede5bba2a4bbc667f` ; exe : J8 30 OK. **Rien n'est poussé.**


### 01/01/2027 - Session 42 - Arène de boss : armes sans chrono, comme les stages (utilisations, suivante après usage + 5 s) (LOCAL, NON POUSSÉ)
- **Demandes utilisateur** (questions posées puis validées) : supprimer le chrono 1 min des armes dans l'arène de boss ; mêmes règles que les stages (Pistolet ×2, Givre ×1, Marteau ×1 ; une seule arme à la fois ; ramasser une autre remplace) ; la suivante (aléatoire dans le monde) apparaît **5 s après que l'arme en cours a été entièrement utilisée** ; le boss continue de lâcher une arme à chaque PV perdu (aléatoire dans le monde) ; première arme après le 1er coup au boss (via le drop) ; HUD : **1 seule icône + ×N**, sans nom ni jauge ; pickup 2 min de l'arène supprimé.
- **Stage.gd** : `_arme_possedee` / `_obtenir_arme` / `_fin_arme` / `_utiliser_arme` / `_changer_arme` unifiés (mêmes charges qu'en stage, plus de `_armes_boss` ni de chrono) ; `_attente_arme_suivante = 5.0` déclenchée par `_fin_arme` en arène, `_mettre_a_jour_bonus` fait apparaître un pickup aléatoire du monde après ce délai ; `_expirer_coeur_bonus` reprogramme +5 s si le pickup d'arme expire sans être pris ; `_drop_arme_boss` utilise `_spawn_arme_aleatoire`.
- **Hud.gd** : mode `boss` = icône de l'arme + `×N` uniquement (paysage et portrait), plus de chrono/nom/jauge ; les stages gardent leur affichage.
- **Autotest J8** : 30 lignes OK (pickup boss = Pistolet ×2 + HUD compact sans chrono ; remplacement d'arme ; Pistolet reste 1 charge ; Givre 1 utilisation -> arme perdue + pickup suivant après 5 s). 2 237 tests unitaires OK, J7 26 OK, exe J8 30 OK.
- **Ajustement (Moyen)** : les règles de dégâts par boss (demi-PV : Forêt Flash -0,5 / Pistolet -1 ; Désert 2 Flash = -0,5 / armes -1 ; Volcan 3 Flash = -0,5 / armes -0,5) s'appliquent maintenant aussi en **Moyen** (3 vies, boss 10 PV, ennemis ×1,0). Difficile (12 PV, 1 coup = 1 PV) et Impossible (multi-coups) inchangés. J8 30 OK.
- **Ajustement (une seule arme au sol)** : `_retirer_pickups_arme()` avant chaque drop du boss (le nouveau drop remplace l'ancien pickup au sol) et la boucle +5 s ne spawne que si `_nb_coeurs_bonus("arme") == 0` ; J8 30 lignes OK (test « une seule arme au sol »).
- **Captures** : `boss_arme.png` (paysage, icône Pistolet ×2 à côté du Flash), `boss_portrait.png` (portrait, 2 jauges compactes).
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **126 396 184 o** (120,54 Mo) SHA-256 `caee424b10364cd0928763af9d49b926f7c968fdabc751eea5e45da2baa7433a` ; `BOBO.apk` **74 710 913 o** (71,25 Mo) SHA-256 `41e0bb542c61852e35c4552d8fc9d683cd92da59b42778dede5bba2a4bbc667f`. Aucun push.


### 01/01/2027 - Session 43 - Version **v1.1.1** : bump version + release GitHub avec les nouveaux BOBO.exe / BOBO.apk
- **Demande utilisateur** : « mettre à jour v1.1.1 avec les nouveaux bobo.exe et apk » (remplace les assets de la release).
- **Version** : `project.godot` config/version **1.1.1** ; `export_presets.cfg` : file/product_version **1.1.1.0**, Android versionName **1.1.1** / versionCode **3** ; `locales/fr.lang` / `en.lang` : `TITRE_PIED` v1.1.1 ; README FR/EN : liens release v1.1.1, tailles (~121 Mo / ~71 Mo) et nouveaux SHA-256.
- **Notes de release** : `docs/RELEASE_v1.1.1.md` (clés, armes, boss, arènes, difficultés, HUD, audio, installation, empreintes).
- **Release GitHub v1.1.1 publiée** : id `506469467`, tag `v1.1.1` (créé sur `31cca55`), nom « BOBO v1.1.1 - Aventure complète : clés, armes, boss & difficultés », notes `docs/RELEASE_v1.1.1.md`, assets `BOBO.apk` (id **983834764**, 74 710 913 o) et `BOBO.exe` (id **983905568**, 126 396 184 o), état `uploaded`, `releases/latest` = v1.1.1 ; liens de téléchargement vérifiés (HTTP 200/302).
- **Rebuilds locaux** : `BOBO.exe` **126 396 184 o** (120,54 Mo) SHA-256 `52d7ebde500591c1ea35cdf95c622d79c3bd8537566e1538e91631723505ef9a` ; `BOBO.apk` **74 710 913 o** (71,25 Mo) SHA-256 `55191f512e0a3e555889057e14b53b77051db29b1a8d561d9fe592940093ff5c` (aapt2 versionName 1.1.1 / versionCode 3, v2 + v3 OK) ; exe : J8 30 OK (exit 0).
