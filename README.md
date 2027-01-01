<p align="center">
  <img src="assets/ui/logo_sombre.png" alt="BOBO — Labyrinthe lumière & ombres" width="520">
</p>

<h1 align="center">BOBO — Labyrinthe lumière &amp; ombres</h1>

<p align="center">
  <b>FR</b> · Jeu vidéo 2D vue de dessus · Godot 4.7.2 · PC Windows + Android · Français / English<br>
  15 labyrinthes générés aléatoirement · 3 mondes · 3 vies · Flash
</p>

<p align="center">
  <a href="https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.exe">
    <img src="assets/ui/boutons/bouton_telecharger_windows_fr.png" width="320" alt="Télécharger BOBO.exe pour Windows (121 Mo)">
  </a>
  &nbsp;&nbsp;
  <a href="https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.apk">
    <img src="assets/ui/boutons/bouton_telecharger_android_fr.png" width="320" alt="Télécharger BOBO.apk pour Android">
  </a>
</p>
<p align="center">
  <sub>Boutons générés par <code>tools/gen_assets.py</code> · Windows : exécutable autonome 64 bits (~121 Mo) · Android : APK (~71 Mo, signé avec la clé de debug)</sub>
</p>

> 🇫🇷 **Français** ci-dessous · 🇬🇧 [English version](#-english) below.

---

## 🇫🇷 Présentation

**BOBO** est un jeu d'action-puzzle 2D dans le noir. Tu incarnes **Bobo**, un petit robot-lanterne perdu dans des labyrinthes plongés dans l'ombre. Seule sa lanterne révèle les murs et le sol autour de lui ; hors de sa lumière, **noir total**.

À chaque partie, le labyrinthe et les **clés de lumière** sont regénérés. Ramasse toutes les clés pour ouvrir le portail de sortie… mais chaque clé ramassée rend les ombres plus dangereuses : elles accélèrent et de nouveaux ennemis apparaissent. **3 vies** et un **Flash** qui étourdit et repousse les ennemis.

| Titre | ![Titre](docs/captures/j8_titre.png) |
|---|---|
| **En jeu** | ![Jeu](docs/captures/j8_jeu.png) |

| Sélection des stages | En jeu (portrait) | Réglages |
|---|---|---|
| ![Sélection](docs/captures/j8_selection.png) | <img src="docs/captures/j8_jeu_portrait.png" width="230"> | <img src="docs/captures/j8_reglages_portrait.png" width="230"> |

### Fonctionnalités

- **15 stages** répartis en **3 mondes** (AUBE, CRÉPUSCULE, ÉCLIPSE), du labyrinthe 21×15 sans ennemi au 45×33 final.
- **Labyrinthe aléatoire** à chaque tentative (labyrinthe parfait + quelques boucles dans les grands), clés placées au hasard dans les recoins éloignés (Forêt : Clé Sylvestre, Désert : Clé du Crépuscule, Volcan : Clé de Lave).
- **3 ennemis** aux IA distinctes : **Patrouilleur** (couloirs), **Chasseur** (poursuite A\*, détection 6 cases ; il suit un bon moment — 7 s max — puis lâche prise et récupère 5 s sans détecter ; abandonne aussi après 3 s sans voir Bobo), **Gardien** (ronde autour d'une clé).
- **Escalade** : chaque clé ramassée → vitesse ×(1 + 0,08 × clés) et +1 ennemi qui apparaît loin de Bobo.
- **4 obstacles** : pièges à pointes, faisceaux laser, blocs mobiles (A\* en tient compte), portes + leviers.
- **1 pouvoir** : **Flash** (étourdit 3 s, repousse d'une case, recharge 4 s).
- **3 environnements** (habillage visuel uniquement — mêmes labyrinthes, mêmes obstacles, mêmes règles) : **Forêt** (Monde 1 : vert mousse, touffes, lucioles), **Désert** (Monde 2 : sable rose, ondulations), **Volcan** (Monde 3 : braises, fissures de lave) — tuiles de sol/murs et teinte de nuit par monde, générées par scripts.
- **Ennemis & obstacles adaptés à chaque monde** (mêmes comportements, mêmes hitbox) : ombres sylvestres vertes (feuilles), ombres du désert prune/or (croissants, anneaux), ombres de lave orange (fissures, braises) ; pointes, laser, bloc mobile, porte et levier suivent le biome (les couleurs « danger » corail restent identiques pour la lisibilité).
- **Animations** (purement visuelles, aucun changement de gameplay) : ennemis qui flottent (Patrouilleur, Chasseur) ou respirent (Gardien) avec halo qui pulse ; éclat « ! » quand le Chasseur repère Bobo et état grisé pendant son repos ; pointes qui clignotent en pré-alerte puis étincellent ; laser qui scintille et éclate à l'allumage ; chevrons du bloc mobile qui pulsent en mouvement ; porte qui pulse puis s'ouvre en fondu (0,3 s) ; levier qui bascule avec halo ambre.
- **Marche de Bobo animée** : cycle en 4 temps (contact / passage), rebond, étirement-écrasement, léger penché vers l'avant en profil, lanterne qui pulse à chaque pas. Les effets de pas suivent le monde : **Forêt** feuilles vertes + lucioles + anneau vert mousse, **Désert** sable rose + grains dorés + anneau rose, **Volcan** braises + cendres + fissure de lave + anneau orange.
- **Effets d'ennemis par monde** : en déplacement, Patrouilleur et Chasseur traînent les particules de leur biome (feuilles/lucioles, sable/grains dorés, braises/cendres) ; l'alerte du Chasseur fait gicler ces particules autour de lui ; le Gardien les fait tourner en orbite autour de lui, avec un anneau au sol assorti.
- **Boss de fin de monde** (phase 2 du stage x-5, après le portail) : arènes **différentes par boss** — **Forêt 13×9** (77 cases, zoom 0,85, 4 troncs aux coins), **Désert 15×11** (117 cases, zoom 0,75, 4 piliers + 2 blocs de sable), **Volcan 17×11** (135 cases, zoom 0,66, 6 pics de lave + 2 blocs de basalte) — et 3 boss — **Gardien Sylvestre** (Forêt), **Gardien du Crépuscule** (Désert), **Colosse de Lave** (Volcan) — tous à **10 PV** (10 losanges au HUD) et **seuls dans l'arène** (aucune ombre invoquée). Chaque boss **utilise l'arme de son monde** : **Pistolet** (Forêt : rayon droit), **Givre** (Désert : cône de 3 éclats de glace), **Marteau** (Volcan : orbe de choc) ; ses projectiles blessent 1 vie et s'arrêtent aux murs/piliers. Le Flash reste l'arme de base : −1 PV, le boss devient invulnérable 2 s. **Animation renforcée** : rebond et balancement en marche, tremblement quand touché, étirement au tir, états gelé / étourdi visibles. Rien ne change dans les 15 stages avant le portail.
- **Armes** (débloquées par monde, en plus du Flash toujours disponible — **le Flash et l'arme sont utilisables en même temps**, l'arme ne remplace plus le Flash) : **Pistolet de lumière** (Monde 1, tir droit 7 cases : −1 PV au boss / élimine l'ombre), **Souffle de givre** (Monde 2, cône 3 cases : gèle les ombres 4 s, le boss 2,5 s et le rend fragile ×2), **Marteau** (Monde 3, onde 2 cases : repousse de 2 cases ; mur/pilier = ombre éliminée, boss −1 PV + étourdi 2 s). **Activation** : **Espace** → Flash (PC) / **double-tap** (mobile) ; l'**arme spéciale s'active automatiquement** (PC et mobile) quand Bobo vise un ennemi / le boss à portée de l'arme et que la recharge est prête (Entrée ou bouton X manette reste un déclenchement manuel). Pickups d'armes à identité propre : **Éclair doré** (Pistolet), **Nuage de givre** (Givre), **Orbe de choc** (Marteau). En **stage normal** : 1er pickup d'arme aléatoire vers 15 s (reste 20 s) puis un **nouveau toutes les 2 min** (120 s) → **Pistolet ×2, Givre ×1 ou Marteau ×1** utilisations. Dans l'**arène de boss** : mêmes règles qu'en stage — **Pistolet ×2, Givre ×1, Marteau ×1 utilisations**, une seule arme à la fois, **pas de chrono** (HUD : icône + ×N). Le boss lâche une arme au hasard parmi celles de son monde à chaque PV perdu ; une fois l'arme **entièrement utilisée**, la suivante (aléatoire dans le monde) apparaît au sol **5 s après**. Ramasser une autre arme remplace celle en cours.
- **Cœurs de soin** (arène de boss ; les cœurs jaunes ne servent plus qu'à soigner, les clés ouvrent le portail) : apparaissent à une case libre aléatoire toutes les 10 s si Bobo a moins de 3 vies (max 2 au sol, 12 s avant de s'éteindre) → +1 vie (plafond 3).
- **HUD « sans panneau »** : plus de grand fond bleu ; icônes et textes à contour sombre + ombre (lisibles sur tous les fonds) ; le chip d'arme (nom + jauge : utilisations ou chrono) s'affiche entre les clés et le chrono en paysage ; en portrait, l'emplacement empile **deux jauges** (FLASH + ARME sélectionnée, ou FLASH seule sans arme) ; compteur de clés à la place des cœurs ; le boss n'affiche que ses icônes de vie (pleines / vides) centrées sous le HUD.
- **Effets** : arme obtenue (anneau + éclats colorés), arme perdue ou changée, cœur de soin ramassé (anneau vert + « +1 »), apparition / clignotement / expiration des pickups, clé ramassée, ombre éliminée, boss touché (blanchit + icône de vie qui éclate) et vaincu (gerbe + « VAINCU ! »).
- **4 modes de difficulté** (Réglages > Difficulté, sauvegardé, appliqué au stage suivant) : **Facile** (5 vies, boss 10 PV, ennemis ×0,85 ; demi-PV : Forêt Flash −0,5 / Pistolet −1 ; Désert 2 Flash = −0,5 / armes −1 ; Volcan 3 Flash = −0,5 / armes −0,5, demi-losanges au HUD), **Moyen** (3 vies, boss 10 PV, ×1,0 - par défaut ; **mêmes règles de dégâts demi-PV qu'en Facile** : Forêt Flash −0,5 / Pistolet −1 ; Désert 2 Flash = −0,5 / armes −1 ; Volcan 3 Flash = −0,5 / armes −0,5), **Difficile** (3 vies, boss 12 PV, ennemis ×1,15), **Impossible** (1 vie, boss 10 PV, ennemis ×1,25 ; boss : Forêt 3 Flash ou 2 armes par PV, Désert 4/3, Volcan 5/4).
- **Effets de mouvement des boss** : traînée et anneau au sol à chaque pas selon le monde (Forêt : feuilles + lucioles ; Désert : sable + grains dorés ; Volcan : braises + cendres), gerbe d'apparition.
- **Éclairage réel Godot 2D** : `CanvasModulate` pour la nuit, `PointLight2D` pour la lanterne, le flash, les lasers, le portail et les ombres, `LightOccluder2D` sur les murs pour les ombres portées.
- **Interface complète** : titre, sélection des stages (records, cadenas, total), intro de monde, HUD compact, pause, réglages, stage réussi / échoué, fin + crédits.
- **FR / EN** (détection automatique de la langue de l'OS + sélecteur), **paysage et portrait**, **souris + clavier + manette + tactile** (joystick libre qui n'apparaît qu'au toucher, n'importe où sous le HUD, et disparaît au relâchement ; **double-tap = Flash**, **arme automatique quand on vise un ennemi** ; pas de bouton Flash ; bouton Pause en haut à droite ; HUD portrait sur une barre compacte de 52 px : vies, Flash + arme, clés, chrono, pause).
- **Sauvegarde locale** `user://save.json` : stages terminés, records, réglages. Déblocage souple : un stage réussi ouvre le suivant, **3 stages terminés sur 5** ouvrent le monde suivant.
- **Sons et musiques 100 % générés par scripts** : 37 effets + 5 musiques en boucle (menu, 3 mondes, boss) — dont les **sons de clés** (clé ramassée, toutes les clés), les armes (tir, givre, marteau, obtenue, fin), le boss (apparition, touché, invocation, vaincu) et les cœurs de soin/armes. **Pas de Bobo par monde** : Forêt = froissement de feuilles + toc de bois doux, Désert = long souffle de sable, Volcan = clac de pierre sec + crépitement de braise (2 variantes A/B en alternance, hauteur ±4 %, volume discret, joués au contact du pas).
- **Hors-ligne**, aucun compte, aucun serveur, aucun asset externe.

### Les 15 stages

| Monde | Stage | Taille | Clés | Ennemis de départ | Nouveauté |
|---|---|---|---|---|---|
| AUBE | 1-1 | 21×15 | 3 | — | Premiers pas dans le noir |
| AUBE | 1-2 | 23×15 | 3 | 1 P | Premiers Patrouilleurs |
| AUBE | 1-3 | 25×17 | 3 | 1 P + 1 C | Premier Chasseur (poursuite A\*) |
| AUBE | 1-4 | 25×17 | 4 | 2 P + 1 C | Premier stage à 4 clés |
| AUBE | 1-5 | 27×19 | 4 | 2 P + 1 C | Pièges à pointes |
| CRÉPUSCULE | 2-1 | 29×21 | 4 | 2 P + 1 C + 1 G | Gardien autour d'une clé |
| CRÉPUSCULE | 2-2 | 31×21 | 4 | 2 P + 1 C + 1 G | Blocs mobiles |
| CRÉPUSCULE | 2-3 | 33×23 | 5 | 2 P + 2 C + 1 G | Pointes + chasseurs |
| CRÉPUSCULE | 2-4 | 35×25 | 5 | 3 P + 2 C + 1 G | Portes + leviers |
| CRÉPUSCULE | 2-5 | 37×25 | 5 | 3 P + 2 C + 2 G | Pointes, blocs et portes combinés |
| ÉCLIPSE | 3-1 | 39×27 | 5 | 3 P + 2 C + 2 G | Faisceaux laser |
| ÉCLIPSE | 3-2 | 41×27 | 5 | 3 P + 3 C + 2 G | Lasers + blocs mobiles |
| ÉCLIPSE | 3-3 | 41×29 | 5 | 4 P + 3 C + 2 G | Pointes + lasers + leviers |
| ÉCLIPSE | 3-4 | 43×31 | 6 | 4 P + 4 C + 2 G | Tous les dangers, rythme accru |
| ÉCLIPSE | 3-5 | 45×33 | 6 | 5 P + 4 C + 3 G | Le Réveil de l'Ombre (final) |

P = Patrouilleur · C = Chasseur · G = Gardien — paramètres dans `levels/worlds.gd`.

### Contrôles

| Action | PC | Mobile (tactile) | Manette |
|---|---|---|---|
| Se déplacer | Clic sur une case (chemin A\*) · ZQSD / WASD / flèches | **Joystick libre** : apparaît là où tu touches (n'importe où sous le HUD), glisse pour se déplacer — pas de tap-to-move | Stick ou croix |
| Flash | **Espace** ou E (1 appui, immédiat) | **Double-tap** rapide sur le joystick (2 appuis au même endroit, immédiat) | A |
| Arme spéciale | **Automatique** quand Bobo vise un ennemi / le boss à portée (ou **Entrée** en manuel) | **Automatique** quand Bobo vise un ennemi / le boss à portée | X (manuel) |
| Changer d'arme (armes possédées) | **X** ou **Tab** (ou clic sur l'icône d'arme du HUD) | Tap sur l'icône d'arme du HUD | LB / RB |
| Pause (menu) | **A** (ou P) | Bouton Pause (en haut à droite) | Start |

Raccourcis des écrans : **Entrée** valider / continuer, **A** (ou Échap) retour / fermer dans les menus (sélection, intro, réglages, résultat, crédits), **R** rejouer (écran de résultat). En jeu, **Échap n'ouvre plus le menu** : c'est la touche **A** qui ouvre et referme la pause.

**Pendant un stage, le curseur de la souris est masqué** : appuie sur **A** (ou P) pour ouvrir le menu Pause — le curseur réapparaît dans le menu pour cliquer (REPRENDRE, RECOMMENCER, RÉGLAGES, MENU PRINCIPAL) — puis il disparaît de nouveau quand tu reprends le jeu. Le rond ⏸ en haut à droite reste cliquable (tactile / souris). *Clavier QWERTY : la touche A sert aussi à aller à gauche (WASD) — utilise P dans ce cas.*

### Lancer le jeu

**Avec l'exécutable (aucune installation)** — boutons de téléchargement en haut de cette page.
- **Windows 10/11 64 bits** : [**BOBO.exe**](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.exe) (~121 Mo, données du jeu embarquées dans l'exécutable) — double-clic, aucune installation. Le binaire est joint à la [release GitHub](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest) car il dépasse la limite de 100 Mo par fichier de git ; en local il est généré dans `builds/windows/BOBO.exe` (ignoré par git). SHA-256 : `52d7ebde500591c1ea35cdf95c622d79c3bd8537566e1538e91631723505ef9a`.
- **Android** : [**BOBO.apk**](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.apk) (~71 Mo, architectures arm64-v8a + armeabi-v7a, Android 7+). APK **signé avec la clé de debug** (v2 + v3) : pour l'installer sur un téléphone, autoriser « installer des applications inconnues » pour le gestionnaire de fichiers / navigateur. SHA-256 : `55191f512e0a3e555889057e14b53b77051db29b1a8d561d9fe592940093ff5c`.
- En local, les binaires sont générés dans `builds/windows/BOBO.exe` et `builds/android/BOBO.apk` (ignorés par git).

**Mettre à jour depuis la v1.0 ou la v1.1** — le jeu est hors-ligne, il n'y a pas de mise à jour automatique : il suffit de retélécharger le fichier depuis les boutons ci-dessus ou la [release v1.1.1](https://github.com/ahmed-yahiaoui2004/bobo/releases/tag/v1.1.1).
- **Windows** : ferme l'ancien BOBO, remplace `BOBO.exe` par le nouveau (même nom, où tu veux) et relance-le. La sauvegarde (`%APPDATA%\BOBO\save.json` : stages terminés, records, réglages) est conservée.
- **Android** : installe le nouvel APK **par-dessus l'ancien** (même application `com.bobo.labyrinthe`, même clé de signature) — tes progrès et réglages sont conservés. Ne désinstalle pas l'ancienne version d'abord (cela effacerait la sauvegarde locale).

**Reconstruire le build Android** (templates Android 4.7.2 + SDK Android + JDK 17 installés, chemins renseignés dans les réglages de l'éditeur Godot, keystore de debug généré) :

```powershell
& $gc --headless --path . --export-debug "Android" builds/android/BOBO.apk
```

**Depuis les sources** (Godot **4.7.2** standard, sans C#) :

```powershell
# Ouvrir l'éditeur et appuyer sur F5, ou en ligne de commande :
& "C:\chemin\vers\Godot_v4.7.2-stable_win64.exe" --path .
```

**Reconstruire le build Windows** (templates d'export officiels Godot 4.7.2 installés dans `%APPDATA%\Godot\export_templates\4.7.2.stable\`) :

```powershell
$gc = "C:\chemin\vers\Godot_v4.7.2-stable_win64_console.exe"
& $gc --headless --path . --export-release "Windows Desktop" builds/windows/BOBO.exe
```

Tester le portrait : `BOBO_FENETRE=720x1280` · boutons tactiles : `BOBO_TACTILE=1` · langue : `BOBO_LANGUE=en`.

### Tests

```powershell
$gc = "C:\chemin\vers\Godot_v4.7.2-stable_win64_console.exe"
& $gc --headless --path . --import            # (re)importe classes et ressources
& $gc --headless --path . -s res://tests/run_tests.gd
```

- **2 237 vérifications headless OK** (grille, générateur de labyrinthe, pathfinding A\*, stabilité sur 1 000 labyrinthes, 15 stages × 6 graines, progression / sauvegarde / localisation FR-EN).
- **Autotests fenêtrés** : J3 (déplacement), J4 (clés, portail, vies, flash), J5 (IA, escalade, contact), J6 (obstacles), J7 (parcours complet des écrans), J8 (clés, arène de boss, armes, cœurs de soin, commandes Flash/arme, HUD) — variables `BOBO_AUTOTEST`, `BOBO_AUTOTEST4` … `BOBO_AUTOTEST8`.
- **Performances** : 60 FPS sur le stage le plus lourd, 0 fuite après 40 changements de stage (`BOBO_PERF=1`).
- Rapport détaillé, commandes et limites connues : **[`docs/RAPPORT_DE_TESTS.md`](docs/RAPPORT_DE_TESTS.md)**.

### Structure du projet

```text
bobo/
├── project.godot · export_presets.cfg · README.md
├── assets/            sprites/ · audio/ · ui/          (100 % générés par tools/gen_*.py)
├── src/
│   ├── Main.gd        chef d'orchestre : écrans, musiques, orientation, modes de test
│   ├── autoload/      Game.gd (réglages, progression) · Save.gd · Loc.gd · Audio.gd
│   ├── core/          Grid.gd · MazeGenerator.gd · Pathfinder.gd · StagePlan.gd
│   │                  Stage.gd · Progression.gd
│   ├── actors/        Robot.gd · Core.gd · ExitGate.gd · Sentinel.gd · Patrouilleur.gd
│   │                  Chasseur.gd · Gardien.gd · Boss.gd · CoeurBonus.gd · Spikes.gd
│   │                  Laser.gd · MovingBlock.gd · Door.gd · Lever.gd
│   ├── fx/            FlashWave.gd · IndicateurFleche.gd · Poussiere.gd · EffetsJeu.gd
│   └── ui/            Bouton.gd · EcranTitre.gd · EcranSelection.gd · EcranIntroMonde.gd
│                      Hud.gd · TouchControls.gd · EcranPause.gd · EcranReglages.gd
│                      EcranResultat.gd · EcranCredits.gd · VignetteDetecteur.gd · VignetteEcran.gd
├── levels/worlds.gd   les 3 mondes et les 15 stages (données)
├── locales/           fr.lang · en.lang  (74 clés chacun, format cle,texte)
├── tests/             run_tests.gd
├── tools/             art.py · gen_assets.py · gen_audio.py · gen_audio_sheet.py
│                      gen_designs.py · gen_doc.py   (Pillow + reportlab)
├── docs/              BOBO_Cahier_de_Projet.pdf · RAPPORT_DE_TESTS.md · designs/ · captures/
├── builds/            windows/ · android/
└── scenes/Main.tscn   point d'entrée (tout le reste est construit par code)
```

Toute l'interface et le jeu sont **construits par code** (GDScript) : un seul fichier `.tscn` (`scenes/Main.tscn` → `src/Main.gd`).

### Comment étendre le jeu

- **Ajouter un stage** : ajouter une entrée dans `STAGES` de `levels/worlds.gd` (id, monde, numéro, taille, clés — champ `coeurs`, ennemis, renforts, obstacles, `coef_vitesse`). Rien d'autre à modifier : `StagePlan.generer` place et valide tout seul clés, sortie et obstacles.
- **Ajouter un ennemi** : un script dans `src/actors/` qui hérite de `Sentinel.gd` (`_choisir_destination`, `_au_contact`…), puis le déclarer dans `Stage._construire_ennemis` / `_faire_apparaitre_renfort`.
- **Ajouter un obstacle** : un script dans `src/actors/` (référence `stage`, case, méthode `cases_bloquees()` éventuelle), le placer dans `StagePlan.gd` et l'instancier dans `Stage._construire_obstacles`.
- **Ajouter une langue** : dupliquer `locales/fr.lang` → `locales/xx.lang`, traduire, ajouter le code dans `Loc.LANGUES` et le libellé dans `EcranReglages`.
- **Régénérer les assets** : `python tools/gen_assets.py` (193 PNG), `python tools/gen_audio.py` (42 WAV), `python tools/gen_doc.py` (PDF). Couleurs, tailles et paramètres se règlent en tête de `tools/art.py`.

### Documentation

- [`docs/BOBO_Cahier_de_Projet.pdf`](docs/BOBO_Cahier_de_Projet.pdf) — cahier de projet (8 pages).
- [`PROJECT.md`](PROJECT.md) — plan de référence du jeu.
- [`PLAN.md`](PLAN.md) — avancement jalon par jalon + journal de bord.
- [`docs/RAPPORT_DE_TESTS.md`](docs/RAPPORT_DE_TESTS.md) — tests, performances, limites.
- [`docs/designs/`](docs/designs) — planches de design validées (Bobo, décor, ennemis, objets, interface, logo, audio, ambiance).

### Crédits

- **Concept et game design** : projet BOBO.
- **Code et level design** : GDScript sur Godot 4.7.2.
- **Graphismes** : générés par scripts Python (Pillow) — aucun asset externe.
- **Audio** : synthèse Python (37 effets + 5 musiques, dont les 6 pas de Bobo par monde, les sons de clés et la musique d'arène de boss).
- Inspiré de « Robot Navigateur v2 — Neon Grid » (projet Python/Tkinter dont BOBO est l'évolution autonome).

---

## 🇬🇧 English

**BOBO** is a 2D top-down action-puzzle game set in the dark. You play **Bobo**, a tiny lantern robot lost in mazes plunged into darkness. Only his lantern reveals walls and floor around him; outside its light, **total blackness**.

Every attempt regenerates the maze and the **light keys**. Collect every key to unlock the exit gate… but each key makes the shadows more dangerous: they speed up and new enemies appear. You get **3 lives** and a **Flash** that stuns and pushes enemies away.

| Title screen | In game |
|---|---|
| ![Title](docs/captures/j7_titre_en.png) | ![Game](docs/captures/j8_jeu.png) |
| **Stage select** | **Portrait** |
| ![Stage select](docs/captures/j7_selection_en.png) | <img src="docs/captures/j8_jeu_portrait.png" width="230"> |

### Features

- **15 stages** across **3 worlds** (DAWN, DUSK, ECLIPSE), from a 21×15 maze with no enemies to the 45×33 finale.
- **Randomly generated maze** on every attempt, with keys placed in far-away dead ends (Forest: Sylvan Key, Desert: Dusk Key, Volcano: Lava Key).
- **3 enemies with distinct AI**: Patroller (corridors), Hunter (A\* chase, 6-tile sight; chases for a good while — 7 s max — then gives up and recovers for 5 s with no detection; also gives up after 3 s without seeing Bobo), Guardian (orbits a key).
- **Escalation**: each key collected raises enemy speed by 8 % and spawns one more enemy far from Bobo.
- **4 hazards**: spike traps, laser beams, moving blocks (the A\* pathfinder avoids them), doors + levers.
- **1 power**: **Flash** (3 s stun, 1-tile knockback, 4 s cooldown).
- **3 environments** (visual skin only — same mazes, same hazards, same rules): **Forest** (World 1: moss green, tufts, fireflies), **Desert** (World 2: pink sand, ripples), **Volcano** (World 3: embers, glowing lava cracks) — per-world floor/wall tiles and night tint, generated by scripts.
- **Enemies & hazards themed per world** (same behaviour, same hitboxes): green woodland shades (leaves), plum/gold desert shades (crescents, rings), orange lava shades (cracks, embers); spikes, laser, moving block, door and lever follow the biome (coral "danger" colours stay identical for readability).
- **Animations** (purely visual, no gameplay change): enemies hover (Patroller, Hunter) or breathe (Guardian) with a pulsing halo; the Hunter flashes "!" when it spots Bobo and turns grey during its rest; spikes blink while warning then spark; the laser shimmers and flashes on ignition; moving-block chevrons pulse while sliding; the door pulses then fades open (0.3 s); the lever flips with an amber halo.
- **Animated Bobo walk**: 4-beat cycle (contact / passing), bounce, squash-and-stretch, slight forward lean in profile, lantern pulsing on every step. Footstep effects follow the world: **Forest** green leaves + fireflies + moss-green ring, **Desert** pink sand + golden grains + pink ring, **Volcano** embers + ash + lava crack + orange ring.
- **Per-world enemy effects**: while moving, Patroller and Hunter trail their biome particles (leaves/fireflies, sand/golden grains, embers/ash); the Hunter's alert bursts these particles around it; the Guardian orbits them around itself with a matching ground ring.
- **End-of-world bosses** (phase 2 of stage x-5, after the portal): **different arena per boss** — **Forest 13×9** (77 tiles, zoom 0.85, 4 corner trunks), **Desert 15×11** (117 tiles, zoom 0.75, 4 pillars + 2 sand blocks), **Volcano 17×11** (135 tiles, zoom 0.66, 6 lava spikes + 2 basalt blocks) — and 3 bosses — **Sylvan Guardian** (Forest), **Dusk Guardian** (Desert), **Lava Colossus** (Volcano) — all with **10 HP** (10 diamonds in the HUD) and **alone in the arena** (no shades summoned). Each boss **uses its world's weapon**: **Pistol** (Forest: straight bolt), **Frost Breath** (Desert: 3-shard ice cone), **Hammer** (Volcano: shock orb); their projectiles cost 1 life and stop on walls/pillars. Flash stays the base weapon: −1 HP, boss invulnerable for 2 s. **Enhanced animation**: bounce and sway while walking, shake when hit, stretch when firing, visible frozen / stunned states. Nothing changes in the 15 stages before the portal.
- **Weapons** (unlocked per world, on top of the always-available Flash — **Flash and weapon are both usable at the same time**, the weapon no longer replaces Flash): **Light Pistol** (World 1, straight 7-tile shot: −1 boss HP / kills the shade hit), **Frost Breath** (World 2, 3-tile cone: freezes shades 4 s, boss 2.5 s and makes it fragile ×2), **Hammer** (World 3, 2-tile shockwave: knocks back 2 tiles; wall/pillar = shade destroyed, boss −1 HP + stunned 2 s). **Activation**: **Space** → Flash (PC) / **double-tap** (mobile); the **special weapon fires automatically** (PC and mobile) when Bobo faces an enemy / the boss within weapon range and the cooldown is ready (Enter or gamepad X still triggers it manually). Weapon pickups with their own look: **Golden bolt** (Pistol), **Frost cloud** (Frost Breath), **Shock orb** (Hammer). In **normal stages**: first random weapon pickup around 15 s (stays 20 s), then a **new one every 2 min** (120 s) → **Pistol ×2, Frost ×1 or Hammer ×1** uses. In the **boss arena**: same rules as stages — **Pistol ×2, Frost ×1, Hammer ×1 uses**, one weapon at a time, **no timer** (HUD: icon + ×N). The boss drops a random weapon from its world on every HP lost; once a weapon is **fully used**, the next one (random from the world) appears on the ground **5 s later**. Picking another weapon replaces the current one.
- **Healing hearts** (boss arena; yellow hearts now only heal, keys open the gate): spawn on a random free tile every 10 s while Bobo has fewer than 3 lives (max 2 on the ground, gone after 12 s) → +1 life (cap 3).
- **Panel-less HUD**: the big blue backing panel is gone; icons and texts use a dark outline + soft shadow (readable on any background); the weapon chip (name + uses gauge or timer) sits between the keys and the timer in landscape; in portrait the slot stacks **two gauges** (FLASH + selected weapon, or FLASH alone with no weapon); key counter instead of hearts; the boss shows only its life icons (full / empty) centred under the HUD.
- **Effects**: weapon gained (ring + coloured shards), weapon lost or switched, healing heart picked up (green ring + "+1"), pickup spawn / blink / expire, key picked up, shade destroyed, boss hit (flashes white + life pip bursts) and defeated (burst + "VAINCU !").
- **4 difficulty modes** (Settings > Difficulty, saved, applied to the next stage): **Easy** (5 lives, boss 10 HP, enemies ×0.85; half-HP: Forest Flash −0.5 / Pistol −1; Desert 2 Flash = −0.5 / weapons −1; Volcano 3 Flash = −0.5 / weapons −0.5, half-diamonds in the HUD), **Normal** (3 lives, boss 10 HP, ×1.0 - default; **same half-HP damage rules as Easy**: Forest Flash −0.5 / Pistol −1; Desert 2 Flash = −0.5 / weapons −1; Volcano 3 Flash = −0.5 / weapons −0.5), **Hard** (3 lives, boss 12 HP, enemies ×1.15), **Impossible** (1 life, boss 10 HP, enemies ×1.25; boss: Forest 3 Flash or 2 weapon hits per HP, Desert 4/3, Volcano 5/4).
- **Boss movement effects**: trail and ground ring on each step per world (Forest: leaves + fireflies; Desert: sand + golden grains; Volcano: embers + ash), spawn burst.
- **Real Godot 2D lighting**: `CanvasModulate` night, `PointLight2D` lantern/flash/lasers/portal/cores, `LightOccluder2D` walls for cast shadows.
- **Full UI**: title, stage select (records, padlocks, total), world intro, compact HUD, pause, settings, stage clear / failed, ending + credits.
- **French / English** (auto-detected from the OS + selector), **landscape and portrait**, **mouse + keyboard + gamepad + touch** (free joystick that only appears while touching, anywhere below the HUD, and disappears on release; **double-tap = Flash**, **weapon fires automatically when facing an enemy**; no Flash button; Pause button at the top right; portrait HUD on a single 52 px compact bar: lives, Flash + weapon, keys, timer, pause).
- **Local save** `user://save.json` (cleared stages, best times, settings). Flexible unlocking: a clear opens the next stage; **3 cleared stages out of 5** open the next world.
- **All sounds and music generated by scripts**: 37 SFX + 5 looping tracks — including **key sounds** (key picked up, all keys), weapons (shot, frost, hammer, gained, ended), boss (appear, hit, summon, defeated) and healing/weapon pickups. **Per-world Bobo footsteps**: Forest = leaf rustle + soft wooden knock, Desert = long sandy breath, Volcano = dry stone clack + ember crackle (2 variants A/B alternating, ±4 % pitch, quiet volume, played on each footstep).
- **Offline**, no account, no server, no external assets.

### Controls

| Action | PC | Touch | Gamepad |
|---|---|---|---|
| Move | Click a tile (A\* path) · WASD / arrows | **Free joystick**: appears wherever you touch (anywhere below the HUD), drag to move — no tap-to-move | Stick / D-pad |
| Flash | **Space** or E (1 press, instant) | **Double-tap** the joystick (two quick taps at the same spot, instant) | A |
| Special weapon | **Automatic** when Bobo faces an enemy / the boss in range (or **Enter** manually) | **Automatic** when Bobo faces an enemy / the boss in range | X (manual) |
| Switch weapon (owned weapons) | **X** or **Tab** (or click the weapon icon in the HUD) | Tap the weapon icon in the HUD | LB / RB |
| Pause (menu) | **A** (or P) | Pause button (top right) | Start |

Screen shortcuts: **Enter** confirm / continue, **A** (or Esc) back / close in menus (stage select, intro, settings, result, credits), **R** replay (result screen). In game, **Esc no longer opens the menu**: press **A** to open and close the pause. *QWERTY note: A is also move-left (WASD) — use P in that case.*

### Run it

**While playing, the mouse cursor is hidden**: press **A** (or P) to open the Pause menu — the cursor comes back in the menu so you can click (RESUME, RESTART, SETTINGS, MAIN MENU) — and hides again when you resume. The ⏸ round button at the top right stays clickable (touch / mouse).

**Standalone downloads** — use the buttons at the top of this page.

- **Windows 10/11 64-bit**: [**BOBO.exe**](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.exe) (standalone, ~121 MB, game data embedded) — double-click, nothing to install. It is attached to the [GitHub release](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest) because it exceeds git's 100 MB per-file limit; locally it is produced as `builds/windows/BOBO.exe` (git-ignored). SHA-256: `52d7ebde500591c1ea35cdf95c622d79c3bd8537566e1538e91631723505ef9a`.
- **Android**: [**BOBO.apk**](https://github.com/ahmed-yahiaoui2004/bobo/releases/latest/download/BOBO.apk) (~71 MB, arm64-v8a + armeabi-v7a). The APK is **signed with the debug key** (v2 + v3): allow "install unknown apps" on your phone to install it. SHA-256: `55191f512e0a3e555889057e14b53b77051db29b1a8d561d9fe592940093ff5c`.
- Rebuild the Android package (Android 4.7.2 templates + Android SDK + JDK 17 installed, paths set in Godot editor settings, debug keystore generated): `Godot_v4.7.2-stable_win64_console.exe --headless --path . --export-debug "Android" builds/android/BOBO.apk`.

**Updating from v1.0 or v1.1** — the game is offline, there is no auto-update: just download the file again from the buttons above or from the [v1.1.1 release](https://github.com/ahmed-yahiaoui2004/bobo/releases/tag/v1.1.1).
- **Windows**: close the old BOBO, replace `BOBO.exe` with the new one (same name, anywhere) and launch it. Your save (`%APPDATA%\BOBO\save.json`: cleared stages, records, settings) is kept.
- **Android**: install the new APK **over the old one** (same app `com.bobo.labyrinthe`, same signing key) — progress and settings are kept. Do not uninstall the old version first (that would erase the local save).
- **From source** (Godot **4.7.2** standard, no C#): open the editor and press F5, or `Godot_v4.7.2-stable_win64.exe --path .`.
- **Rebuild the Windows executable**: `Godot_v4.7.2-stable_win64_console.exe --headless --path . --export-release "Windows Desktop" builds/windows/BOBO.exe` (official 4.7.2 export templates required).

### Tests

```powershell
& $gc --headless --path . -s res://tests/run_tests.gd   # 2,237 headless checks
```

Windowed self-tests: `BOBO_AUTOTEST` (movement), `_4` (keys, gate, lives, flash), `_5` (AI, escalation, contact), `_6` (hazards), `_7` (full screen flow), `_8` (keys, boss arena, weapons, healing hearts, Flash/weapon controls, HUD). Performance/leak run: `BOBO_PERF=1`. Full report: [`docs/RAPPORT_DE_TESTS.md`](docs/RAPPORT_DE_TESTS.md) (in French).

### Extending the game

- **New stage**: add an entry to `STAGES` in `levels/worlds.gd`; `StagePlan.generer` places and validates keys, exit and hazards automatically.
- **New enemy**: subclass `Sentinel.gd` in `src/actors/`, register it in `Stage._construire_ennemis` / `_faire_apparaitre_renfort`.
- **New hazard**: script in `src/actors/`, placement in `StagePlan.gd`, instantiation in `Stage._construire_obstacles`.
- **New language**: copy `locales/fr.lang` → `locales/xx.lang`, translate, add the code to `Loc.LANGUES`.
- **Regenerate assets**: `python tools/gen_assets.py` (193 PNG), `python tools/gen_audio.py` (42 WAV), `python tools/gen_doc.py` (PDF).

### Credits

Concept & game design: BOBO project · Code & level design: GDScript on Godot 4.7.2 · Graphics: generated with Python scripts (Pillow) · Audio: Python synthesis (37 SFX + 5 music loops). Inspired by “Robot Navigator v2 — Neon Grid”. All assets are generated by scripts; none are third-party.
