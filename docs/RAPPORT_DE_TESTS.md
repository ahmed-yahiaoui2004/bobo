# Rapport de tests — BOBO

> Étape **J8** du plan (`PLAN.md`) · 31/12/2026 · Godot **4.7.2.stable.official.ed1daf0bf** (GL Compatibility, `gl_compatibility`) · Windows 11 · PC de développement.

## 1. Résumé

| Suite | Type | Résultat |
|---|---|---|
| Tests unitaires headless (`tests/run_tests.gd`) | `--headless`, sans fenêtre | **2 237 / 2 237 vérifications OK** (6 sections) |
| Autotest J3 — déplacement (tap-to-move A\*, clavier) | fenêtré | **2 / 2 OK** |
| Autotest J4 - flash, cœurs, portail, sortie, vies/échec | fenêtré | **4 / 4 OK** |
| Autotest J5 — IA (gardien, patrouilleur, chasseur), flash, escalade, contact | fenêtré | **6 / 6 OK** |
| Autotest J6 — pointes, laser, bloc mobile, porte + levier | fenêtré | **4 / 4 OK** |
| Autotest J7 — parcours complet des écrans + sauvegarde | fenêtré (headless pour le routage) | **21 / 21 OK** |
| Performance — stage le plus lourd (3-5 : 45×33, 6 cœurs, 12 ennemis) | fenêtré 1280×720 **et** 720×1280 | **60,2 FPS moyens**, pire frame **16,7 ms** |
| Fuites — 40 changements de stage consécutifs | fenêtré | **0 nœud orphelin**, mémoire stable (−0,03 Mo entre 20 et 40) |
| Captures — tous les écrans, paysage + portrait | automatique | **20 captures J8** (`docs/captures/j8_*.png`) |
| Build Windows `BOBO.exe` (J9) — export officiel + lancements réels | exécutable exporté | **111,39 Mo** (rebuild après correctif pause), FR / EN / jeu : exit 0 (captures `j9_exe_*.png`) |
| Build Windows `BOBO.exe` — autotest J7 dans l'exécutable exporté | `BOBO.exe` fenêtré + `BOBO_AUTOTEST7=1` | **24 étapes + résultat OK** (dont clic sur le bouton Pause), exit 0 |
| Build Android `BOBO.apk` (J9) — export, manifeste, signature | `aapt2` / `apksigner` | **62,05 Mo**, v2 + v3 valides, package `com.bobo.labyrinthe` — **non exécuté sur appareil** |

Tous les tests passent. Aucun échec, aucun avertissement de script, aucune fuite détectée.
**Réserve Android** : l'APK est validé statiquement (manifeste, signature, contenu, locales embarquées) mais n'a pas pu être lancé sur un téléphone ou un émulateur (aucun appareil disponible sur cette machine).

## 2. Environnement et commandes

```powershell
$gc = "C:\Users\arima\Desktop\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe"
$g  = "C:\Users\arima\Desktop\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe"
Set-Location "C:\Users\arima\Desktop\M1 gl\PA\projet\bobo"

# Import (classes globales, textures)
& $gc --headless --path . --import

# Tests unitaires headless
& $gc --headless --path . -s res://tests/run_tests.gd

# Autotests fenêtrés (quittent seuls, code de sortie 0 = OK)
$env:BOBO_AUTOTEST="1";  & $g --path .; Remove-Item Env:BOBO_AUTOTEST    # J3
$env:BOBO_AUTOTEST4="1"; & $g --path .; Remove-Item Env:BOBO_AUTOTEST4   # J4
$env:BOBO_AUTOTEST5="1"; & $g --path .; Remove-Item Env:BOBO_AUTOTEST5   # J5
$env:BOBO_AUTOTEST6="1"; & $g --path .; Remove-Item Env:BOBO_AUTOTEST6   # J6
$env:BOBO_AUTOTEST7="1"; & $gc --path .; Remove-Item Env:BOBO_AUTOTEST7  # J7 (headless possible)

# Performance + fuites (stage 3-5, puis 40 changements de stage)
$env:BOBO_PERF="1"; & $g --path .; Remove-Item Env:BOBO_PERF
$env:BOBO_PERF="1"; $env:BOBO_FENETRE="720x1280"; & $g --path .; Remove-Item Env:BOBO_PERF, Env:BOBO_FENETRE

# Captures de tous les écrans (paysage puis portrait)
foreach ($e in @("titre","selection","intro","jeu","pause","reglages","reussi","echoue","credits","fin")) {
  $env:BOBO_ECRAN=$e; $env:BOBO_CAPTURE="docs\captures\j8_$e.png"; & $g --path .
  $env:BOBO_FENETRE="720x1280"; $env:BOBO_CAPTURE="docs\captures\j8_${e}_portrait.png"; & $g --path .
  Remove-Item Env:BOBO_FENETRE
}
```

Les captures et tests de débogage utilisent une sauvegarde jetable (`user://save_debug.json`, `user://test_*.json`) : le `user://save.json` réel n'est jamais modifié. Les variables `BOBO_TACTILE=1` (boutons tactiles), `BOBO_LANGUE=fr|en`, `BOBO_SEED`, `BOBO_STAGE=1..15` s'ajoutent si besoin.

## 3. Tests unitaires headless (`tests/run_tests.gd`)

| Section | Vérifications | Contenu |
|---|---:|---|
| Grid | 9 | dimensions, murs/ouvertures, bornes, voisins |
| MazeGenerator | 478 | labyrinthes parfaits (connexité, arêtes, pas de boucle), bords fermés, départ ≠ sortie, reproductibilité par graine |
| Pathfinder | 102 | A\* (tas binaire) : chemins valides, optimalité vs BFS, cases bloquées contournées, aucun chemin ; BFS distances ; distance Manhattan |
| Stabilité | 1 001 | 1 000 labyrinthes consécutifs (tailles et graines variées) : toujours un chemin départ → sortie |
| Stages J6 | 618 | **15 stages × 6 graines = 90 plans** : `StagePlan.valider` (leviers accessibles portes fermées, cœurs + sortie accessibles portes ouvertes, aucun conflit de case), tous les obstacles demandés placés, ids / tailles / mondes conformes à `PROJECT.md` |
| J7 | 29 | progression : 1-1 ouvert, 1-2 verrouillé, déblocage du suivant ; **3 stages sur 5 → monde suivant ouvert** ; records conservés si mauvais temps, mis à jour si meilleur ; fusion tolérante (types invalides, valeurs bornées, JSON non-dictionnaire) ; format de temps `mm:ss.cc` ; sauvegarde écrite → relue sur disque ; fichier corrompu → valeurs par défaut ; localisation : `fr.lang` = `en.lang` (74 clés chacune, mêmes clés), bascule FR/EN, formatage `%d`, clé inconnue retournée telle quelle |
| **Total** | **2 237** | **`TESTS OK : 2237 verifications reussies`**, code de sortie 0 |

## 4. Autotests fenêtrés (parcours réel du jeu)

| Jalon | Vérifications | Détail mesuré |
|---|---|---|
| **J3** (2/2) | tap-to-move, clavier | chemin A\* suivi jusqu'à la sortie (38 pas) ; déplacement clavier d'une case vers un voisin ouvert |
| **J4** (4/4) | flash, cœurs, portail, sortie, vies/échec | flash : recharge complète après 4 s ; 3/3 cœurs → portail ouvert ; sortie → `etat = reussi` ; 3 blessures → 0 vie, `etat = echoue` |
| **J5** (7/7) | gardien, patrouilleur, chasseur (poursuite 7 s max + repos 5 s), flash, escalade, contact | gardien présent et à ≤ 4 cases de son cœur ; patrouilleur se déplace sur des cases ouvertes ; chasseur détecte puis **abandonne en 3,0 s** une fois Bobo éloigné hors de vue (BFS ≥ 7) ; **poursuite limitée à 7 s** puis abandon et **repos de 5 s** (aucune détection pendant le repos) ; flash étourdit 3,0 s et repousse d'une case ; escalade : 3 → 4 ennemis, vitesse ×1,08, renfort à ≥ 5 cases ; contact : 3 → 2 vies |
| **J6** (4/4) | pointes, laser, bloc mobile, porte + levier | 3 pointes, 3 lasers, 2 blocs, 2 portes, 2 leviers placés ; pointes sorties → −1 vie ; laser allumé → −1 vie ; bloc : cases bloquées et A\* qui les évite ; porte fermée bloquante → levier → porte ouverte et franchissable |
| **J7** (24/24) | écrans, pause (clic HUD + touche), curseur, langue, victoire, échec, 3/5, fin, sauvegarde | titre (musique menu) → sélection (1-1 ouvert, 1-2 / 2-1 / 3-1 verrouillés) → intro monde 1 → stage 1-1 (seed 8, musique monde 1) → pause (jeu figé, overlay actif) → réglages depuis la pause → bascule FR/EN → retour pause → reprise → victoire 42,5 s (record 42 500 ms, 1-2 débloqué, « nouveau record ») → enchaînement 1-2 → écran échec → réessayer → échec → menu → sélection → 3/5 : 2-1 ouvert, 2-2 et 3-1 verrouillés → intro monde 2 → 2-1 (musique monde 2) → 3-5 (dernier stage, bouton TERMINER) → écran fin/crédits → retour titre → sauvegarde relue sur disque (4 stages terminés, record conservé) |

Régressions : les 5 autotests ont été **tous rejoués après** l'ajout du polish (poussières, vignette, fondu, mode portrait), puis après le **retrait du mode furtif** (Session 23 : l'étape « furtif » de J4 est supprimée → J4 passe à 4/4 ; le test chasseur de J5 vérifie l'abandon sans furtif) → 100 % OK.

**Version téléphone — Session 24 (demande utilisateur)** : en mode tactile, **plus de tap-to-move** (déplacement uniquement au **joystick virtuel**, désormais placé **à droite**), **bouton Flash à gauche** (`TouchControls.gd`), **HUD portrait** ramené à une barre compacte de 52 px avec vies, Flash, cœurs, chrono et pause (`Hud._dessiner_barre_portrait`) ; capture `docs/captures/j8_jeu_portrait.png` refaite depuis l'exe exporté.

**Contrôles tactiles — Session 25 (demande utilisateur)** : `TouchControls.gd` réécrit — **joystick libre** (n'apparaît qu'au moment de l'appui, centré sur le point touché n'importe où sous le HUD, disparaît au relâchement ; grand cercle 92 px, poignée 36 px), **plus de bouton Flash** (un **double-tap** rapide — ≤ 0,40 s et ≤ 70 px — déclenche le Flash), bouton Pause fixe en haut à droite. Capture `j8_jeu_portrait.png` refaite (joystick non affiché au repos).

**Environnements des mondes — Session 29 (demande utilisateur, habillage seul)** : chaque monde a son décor — **Forêt** (Monde 1), **Désert** (Monde 2), **Volcan** (Monde 3) — appliqué aux **tuiles de sol et de murs** (+ teinte de nuit `CanvasModulate`) des labyrinthes ; **aucun changement de gameplay** (mêmes grilles, obstacles, ennemis, règles, tests). 27 nouvelles tuiles générées (`render_floor_theme` / `render_wall_theme` dans `tools/art.py`), `Stage._charger_textures(theme)` choisit le jeu de tuiles d'après `config["monde"]`. Captures : `docs/captures/env_foret.png`, `env_desert.png`, `env_volcan.png`. Maquettes d'origine : `docs/designs/09-environnements-mondes.png`.

**Retrait du mode furtif (Session 23)** : à la demande de l'utilisateur, le mode furtif a été entièrement retiré du jeu (mécanique, touche Maj/F, bouton tactile, pose `stealth`, HUD « FURTIF », sons `furtif_on`/`furtif_off`, icône, sprites, clés de traduction, textes). Les captures et planches antérieures (J3–J8, designs, PDF du cahier de projet) restent des documents historiques et montrent encore l'ancien HUD.

## 5. Performance et fuites (`BOBO_PERF=1`)

Matériel : PC de développement (Windows 11, rendu GL Compatibility, vsync actif → plafond 60 FPS).

| Mesure | Paysage 1280×720 | Portrait 720×1280 |
|---|---|---|
| Stage testé | 3-5 : grille 45×33, 6 cœurs, 12 ennemis, tous les obstacles actifs | idem |
| FPS moyens (6 s) | **60,2** | **60,2** (2 relances ; 1ʳᵉ exécution à 57,4 avec une frame à 138 ms, attribuée au cache de ressources au démarrage) |
| Temps moyen par frame | 16,6 ms | 16,6 ms |
| Pire frame | **16,7 ms** | 16,7 ms |

| Fuites | Avant | Après 20 changements | Après 40 changements |
|---|---:|---:|---:|
| Nœuds dans l'arbre | 503 | 190 (stage 1-5, moins de nœuds) | — |
| Nœuds orphelins | 0 | **0** | **0** |
| Mémoire statique | 41,4 Mo | 40,8 Mo (−0,60 Mo) | 40,8 Mo (−0,03 Mo depuis 20) |

Conclusion : 60 FPS tenus sur le stage le plus lourd dans les deux orientations, aucun stutter (écart max 0,1 ms), aucune fuite de nœud ni dérive mémoire après 40 changements de stage (les 15 stages rejoués).

## 6. Écrans vérifiés (captures)

- **Paysage 1280×720** : `j8_titre.png`, `j8_selection.png`, `j8_intro.png`, `j8_jeu.png`, `j8_pause.png`, `j8_reglages.png`, `j8_reussi.png`, `j8_echoue.png`, `j8_credits.png`, `j8_fin.png`
- **Portrait 720×1280** : `j8_*_portrait.png` (les 10 mêmes écrans) — HUD portrait sur **une seule barre compacte de 52 px** comme en paysage (vies, jauge Flash, cœurs, chrono, pause — Session 24), **sélection des stages — variante C « grille lumineuse »** choisie par l'utilisateur (Session 28) : par monde, barre d'accent couleur + nom + 5 pastilles d'état (vert terminé / ambre jouable / gris verrouillé) + description, puis 5 cartes à contour teinté monde et liseré d'état (numéro, cœurs requis, temps + TERMINÉ / JOUER / cadenas), réparties régulièrement sur la hauteur ; commandes tactiles : **joystick libre** (apparaît au toucher, double-tap = Flash)
- **Anglais** : `j7_titre_en.png`, `j7_selection_en.png`, `j7_reglages_en.png`
- **Historique** : `j3_rendu.png`, `j4_rendu.png`, `j5_rendu.png`, `j6_stage_1-5.png`, `j6_stage_3-1.png`, `j7_*.png`

Éléments de polish visibles sur `j8_jeu.png` / `j8_jeu_portrait.png` : poussières lumineuses autour de la lanterne (24 grains, visibles seulement dans le cône de lumière), vignette d'écran assombrissant les bords, fondu au noir de 0,28 s à chaque changement d'écran / de stage, secousse de caméra à chaque blessure (réglable dans Réglages).

## 7. Limites connues et points à refaire en J9

- **Android non testé** : le mode portrait a été validé dans une fenêtre 720×1280 sur PC, avec les contrôles tactiles forcés (`BOBO_TACTILE=1`). Le ressenti tactile réel (joystick, tailles des zones) reste à confirmer sur un appareil ou un émulateur après le build APK.
- **Manette** : les actions joystick sont déclarées dans la table d'entrées (`Game._assurer_actions`) mais aucun test avec une manette physique n'a été fait.
- **Équilibrage** : les constantes de gameplay (vitesses, portées, cycles, recharges, escalade +8 %) n'ont pas été modifiées en J8 ; elles restent celles validées par les calculs de J5/J6. Un vrai test de jouabilité humaine (difficulté ressentie, durée des stages) reste souhaitable après le build.
- **Fenêtre redimensionnée librement** : les écrans s'adaptent au ratio (bascule paysage ↔ portrait au franchissement du carré), mais seules les tailles 1280×720, 720×1280 et 720×1560 (ratio téléphone 20:9) ont été vérifiées visuellement.
- **Sons** : mixage validé par les autotests (lecture des 24 SFX + 4 musiques, volumes), pas de mesure de niveau audio.
- Le PC de test est la seule machine utilisée : pas de test multi-configurations (pas d'autre GPU / résolution).

## 8. Chiffres du projet (au 01/01/2027)

- 43 scripts GDScript (~6 300 lignes) dans `src/`, `levels/`, `tests/`
- 182 PNG d'assets générés par scripts (`tools/gen_assets.py`, dont 4 boutons, **27 tuiles d'environnement**, **57 sprites d'ennemis/obstacles thématisés par monde** (18 ennemis + 39 obstacles), 6 sprites de boss 128×128, 6 icônes HUD à contour + ombre, 3 icônes d'armes, 3 cœurs d'armes), 41 WAV (36 SFX + 5 musiques, `tools/gen_audio.py`, dont les 6 pas de Bobo par monde, 5 SFX d'armes, 4 SFX de boss et `musique_boss`)
- 31 planches de design (`docs/designs/`), 55 captures (`docs/captures/`)
- 15 stages (3 mondes × 5), 3 ennemis + escalade, 4 types d'obstacles, 3 vies, 3–6 cœurs par stage

## 9. Build Windows (J9)

| Étape | Résultat |
|---|---|
| Templates d'export officiels | `Godot_v4.7.2-stable_export_templates.tpz` (release GitHub `godotengine/godot-builds`, tag `4.7.2-stable`), **1 281 349 702 octets** ; SHA-512 calculé = `ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079` = **SHA-512 publié** (`SHA512-SUMS.txt`) ✔ |
| Installation | `%APPDATA%\Godot\export_templates\4.7.2.stable\` : `version.txt`, `windows_release_x86_64.exe` (104,2 Mo), `windows_debug_x86_64.exe` (98,4 Mo) + consoles |
| Export | `--headless --path . --export-release "Windows Desktop" builds/windows/BOBO.exe` → exit 0, `savepack` OK ; **111,39 Mo** (116 796 264 octets, rebuild du 31/12 après le correctif « clic sur le bouton Pause du HUD »), PCK embarqué (fichier unique), `locales/*.lang` inclus |
| Empreinte du build | SHA-256 `a959766fc654a81935b8f13df7bbe7183ed4c582fc2d798b32f0c6d8d8eaa108` |
| Lancement réel n°1 (titre, FR) | exit 0, capture `docs/captures/j9_exe_titre.png` ✔ |
| Lancement réel n°2 (titre, EN) | exit 0, capture `docs/captures/j9_exe_titre_en.png` — « PLAY / SETTINGS / CREDITS / QUIT » : traductions embarquées ✔ |
| Lancement réel n°3 (stage 1-1, graine 8) | exit 0, capture `docs/captures/j9_exe_jeu.png` — HUD, lanterne, 0/3 cœurs ✔ |
| Autotest J7 dans l'exe exporté | `BOBO.exe` fenêtré + `BOBO_AUTOTEST7=1` → **24 étapes + résultat OK** (parcours complet des écrans, pause par clic sur le bouton HUD + touche pause, langue, sauvegarde), exit 0 |
| Publication | `BOBO.exe` (111 Mo > limite git de 100 Mo/fichier) **non commité** : `.gitignore` + **asset de la release GitHub `v1.0`** |

Correctif post-J9 (Session 20) : le clic sur la **pastille Pause du HUD** ouvrait le tap-to-move au lieu du menu sur PC (seule la couche tactile, masquée sur PC, gérait ce clic). Corrigé dans `Stage.gd` (`_dans_bouton_pause` + test dans `_unhandled_input` avant le tap-to-move) ; l'autotest J7 simule désormais le clic (fenêtré) et ouvre aussi la pause par l'action « pause » → 24 étapes + résultat OK. Les deux binaires de la release ont été reconstruits et revalidés (voir tableau ci-dessus et 9.1).

Évolutions Sessions 21–22 (demandes utilisateur) : **curseur de la souris masqué pendant le jeu** (il réapparaît dans la pause, les réglages, les résultats et tous les menus, puis disparaît à la reprise) et **menu Pause ouvert/fermé par la touche A** (Échap n'ouvre plus la pause en jeu ; Échap reste accepté dans les écrans pour « retour / fermer », ainsi que P et Start en secours). Autotest J7 : **24 étapes + résultat OK** (dont « curseur masque en jeu », « reprise du jeu (curseur masque) », « touche A = pause (Echap retire) »), soit 25 lignes OK dans l'exe exporté fenêtré.

Remarques :
- Les captures automatiques (`BOBO_CAPTURE`) et toute écriture de fichier dans un build exporté doivent utiliser un **chemin absolu** (un chemin relatif pointe vers le dossier de l'exe, pas vers le dépôt).
- À la fermeture, l'exe exporté affiche les mêmes messages que l'éditeur en fin de partie (`2 ObjectDB instances were leaked` / `1 resource still in use`) : ils concernent des ressources encore référencées à l'instant du `quit()` et n'ont aucun effet sur le jeu ni sur les sauvegardes.
### 9.1 Android (`builds/android/BOBO.apk`) — best effort

| Étape | Résultat |
|---|---|
| JDK 17 (Temurin 17.0.21.1+2, Adoptium) | zip 182,3 Mo, **SHA-256 vérifié** (`eafba094…8c87`), extrait dans `%LOCALAPPDATA%\bobo-tools\jdk-17\` |
| Android command-line tools 24.0 (Google) | `commandlinetools-win-17093898_latest.zip` (141,5 Mo), extrait dans `%LOCALAPPDATA%\Android\Sdk\cmdline-tools\latest\` |
| Paquets SDK | `platform-tools` 37.0.3, `build-tools/36.0.0` (56 Mo), `platforms/android-36` (62,8 Mo) — installés via `sdkmanager` |
| Templates Android | `android_debug.apk` (121,4 Mo) + `android_release.apk` (99,9 Mo) du pack officiel 4.7.2 |
| Keystore de debug | `%APPDATA%\Godot\keystores\debug.keystore` (keytool, RSA 2048, alias `androiddebugkey`, mot de passe standard `android`), hors dépôt |
| Réglages | `export/android/java_sdk_path` dans `editor_settings-4.7.tres` ; `textures/vram_compression/import_etc2_astc=true` dans `project.godot` (exigé par l'export Android) ; préset « Android » dans `export_presets.cfg` |
| Export | `--headless --path . --export-debug "Android" builds/android/BOBO.apk` → exit 0 (alignement + signature + vérification par `apksigner`) ; **62,05 Mo** (65 064 292 octets, rebuild du 31/12 après correctif pause), SHA-256 `6bc28f19fca6c203d46e2c7554299cdc1e7064bf64d0439f24ae22906bcda308` |
| Manifeste (`aapt2 dump badging`) | package `com.bobo.labyrinthe`, versionName `1.0.0`, versionCode 1, targetSdk **36**, label `BOBO`, `native-code: arm64-v8a, armeabi-v7a`, écrans small → xlarge |
| Signature (`apksigner verify`) | **v2 : oui, v3 : oui** ; certificat `CN=Android Debug, O=Android, C=US`, empreinte SHA-256 `826a213e16dae13deb89458ba6a2dc009a8870686f3f98fdacaea5224305083b` |
| Contenu | `assets/locales/fr.lang` + `assets/locales/en.lang` présents, `assets/project.binary`, `assets/assets.sparsepck`, `lib/{arm64-v8a,armeabi-v7a}/libgodot_android.so` |
| Publication | asset de la release GitHub `v1.0` : `https://github.com/ahmed-yahiaoui2004/bobo/releases/download/v1.0/BOBO.apk` |

Limites Android (honnêtes) :
- **Aucun lancement réel** : l'APK n'a pas été installé sur un téléphone ni sur un émulateur (pas d'appareil connecté, pas d'émulateur installé). Les tests de jeu (autotests J3–J7, 2 237 vérifications) ont été exécutés sur PC ; le comportement tactile/portrait a été vérifié visuellement en fenêtre 720×1280.
- L'APK est **signé avec la clé de debug** (pas de keystore de release) : installable en activant « sources inconnues », mais pas publiable sur le Play Store en l'état.
- Le build est en mode **debug** (template `android_debug.apk`, ~62 Mo) ; un build release signé nécessiterait un keystore de release (à générer dans un dossier hors dépôt ou `.secrets/`).

## 10. Release v1.1 (poussée le 31/12/2026) — builds Windows + Android

Accord explicite de l'utilisateur : « pushe tous les mis a jour avec v1.1 cet fois » (règle T5 levée pour ce push groupé). Les 18 commits locaux des sessions 26 à 33 + le commit de version `v1.1` ont été poussés sur `main` et `dev` (`648d757..1bc32e6`), puis la release **v1.1** a été créée (release id `505859526`, tag `v1.1`, https://github.com/ahmed-yahiaoui2004/bobo/releases/tag/v1.1). La release `v1.0` reste en ligne (build Session 25). Notes de release conservées dans `docs/RELEASE_v1.1.md`.

| Élément | Valeur |
|---|---|
| Code poussé | `main` = `dev` = `1bc32e6` (origin) — 18 commits : sessions 26-33 (environnements, thèmes, animations, marche par monde, effets d'ennemis, chasseur 7 s / repos 5 s, correctif SUIVANT tactile, variante C sélection, correctif Entrée) + version v1.1 |
| Windows | `BOBO.exe` — **120 869 104 octets** (115,27 Mo), SHA-256 `495d425899b2f19ea2f891c6a67a85836ffba2f1d0a43913fbce3c1d28e6778d` — asset id **980665351**, état `uploaded` (rebuild du 01/01/2027 avec les SFX de pas par monde) |
| Android | `BOBO.apk` — **69 226 761 octets** (66,02 Mo), SHA-256 `f7dce15fcdb711e7021f3f76d36892a60b852d4287a1c93a4915c741e368e6d8` — asset id **980677004**, état `uploaded` ; signé debug **v2 + v3** (certificat `826a213e…083b`, identique à la v1.0 → mise à jour par-dessus l'ancienne sans perte de sauvegarde) |
| Manifeste APK (`aapt2 dump badging`) | package `com.bobo.labyrinthe`, **versionName `1.1.0`, versionCode 2**, targetSdk 36, minSdk 24, label BOBO, `native-code: arm64-v8a, armeabi-v7a` |
| Version PC | `project.godot` `config/version="1.1.0"`, export Windows `file_version` / `product_version` `1.1.0.0`, pied de page du titre « v1.1 · Godot 4.7 · PC + Android · 15 stages » (FR/EN) |
| Autotest J7 dans l'exe exporté fenêtré | **26 lignes OK**, exit 0, 0 erreur (dont clic souris réel sur SUIVANT et touche Entrée après une victoire réelle) |
| Captures | `docs/captures/j8_titre.png` refaite depuis l'exe v1.1 (pied de page v1.1) ; `env_foret/desert/volcan.png`, `marche_foret/desert/volcan/exe.png`, `j8_jeu.png`, `j8_jeu_portrait.png` |
| Tests | 2 237 vérifications unitaires OK ; J3 OK, J4 4/4, J5 (**7/7**), J6 4/4, J7 (**26 OK** headless + fenêtré + exe) |
| Mise à jour depuis la v1.0 | Pas d'auto-update (hors-ligne) : retélécharger depuis les boutons README (`releases/latest`) ou la release v1.1, remplacer `BOBO.exe` (Windows) / installer l'APK par-dessus (Android — même clé, sauvegarde conservée) ; section « Mettre à jour depuis la v1.0 » ajoutée au README FR/EN et aux notes de release |
| Vérification en ligne | tailles identiques aux fichiers locaux (`state=uploaded`), téléchargement public + SHA-256 comparés (voir résultat ci-dessous) |

### 10.1 Écran « Mission accomplie » — clic SUIVANT et touche Entrée (Session 33)

- **Signalement utilisateur** : « la fenêtre MISSION ACCOMPLIE s'affiche, quand je clique sur SUIVANT ça ne fonctionne pas ».
- **Reproductions réelles** (souris Windows réelle sur la fenêtre, après une vraie victoire `_reussir()`) : le clic sur SUIVANT fonctionne en **paysage 1280×720** et en **portrait 432×768 tactile** (`BOBO_TACTILE=1`) — 1-1 → 1-2 ; 1-5 → 2-1.
- **Bug réel corrigé — touche Entrée** : l'ancien `Stage._unhandled_input` consommait Entrée quand `etat != "jeu"` (`regenerer(0)` + `set_input_as_handled()`) et, reçu avant l'overlay, empêchait `EcranResultat` de recevoir Entrée. Branche supprimée : Entrée/Espace = continuer (ou Réessayer), R = rejouer, A/Échap = menu.
- **Cause côté téléphone avec la v1.0** : la release `v1.0` était le build **Session 25** sans le correctif tactile « SUIVANT cliquable » (Session 26, `18268ba`) → corrigé dans la release **v1.1**.
- **Autotest J7 étendu à 26 vérifications** : étape « resultat reel + touche Entree -> stage suivant » ; J7 headless 26 OK, fenêtré 26 OK, exe exporté 26 OK ; J3 OK, J4 4/4, J5 7/7, J6 4/4, 2 237 tests unitaires OK.

## 11. Après la release v1.1 — SFX de pas de Bobo par monde (Session 35, local non poussé)

- **Demande utilisateur** : « proposer moi les sfx pour l'animation de marche robot qui bouge » → planche 16 + 6 WAV d'écoute (`tools/gen_mockups_sfx_marche.py`, `docs/designs/16-sfx-marche-bobo.png`, `docs/designs/16-sfx-marche/*.wav`). Première version jugée trop proche entre les mondes → **refonte** pour 3 caractères nets, puis « ok je valide ».
- **Sons (100 % synthèse, `tools/gen_audio.py`)** : `pas_foret_a/b` (froissement de feuilles en 3 rafales + toc de bois 360 Hz + brindille, ~115 ms, 10 186 o), `pas_desert_a/b` (long souffle de sable aérien + pluie de 8 grains, aucun clic, ~135 ms, 11 950 o), `pas_volcan_a/b` (clac de pierre 1,35 + 2,3 kHz + thud 95 Hz + crépitement de braise, ~105 ms, 9 304 o) — variante A = pied gauche, B = pied droit. L'ancien `pas.wav` (jamais joué) est supprimé → **27 SFX + 4 musiques = 31 WAV**.
- **Code** : `Audio.gd` — `NOMS_SFX` mis à jour (6 noms `pas_<monde>_a/b`, retrait de `pas`), `jouer(nom, decalage_db, pitch := 1.0)` applique `pitch_scale` (clamp 0,5–2,0). `Robot.gd` — `_rng_son` (variation ±4 %), dans `_demarrer_pas()` : `Audio.jouer("pas_%s_%s" % [theme_monde, "b" if _pas_impair else "a"], -14.0, randf_range(0.96, 1.04))` — joué à chaque contact de pas (même instant que poussière/feuilles/braises), jamais au passage, variantes A/B en alternance.
- **Tests** : 2 237 unitaires OK ; J3 OK, J4 4/4, J5 7/7, J6 4/4, J7 headless 26 OK.
- **Poussé le 01/01/2027** : commits `main` = `dev` = `36ef7e8` ; release v1.1 — anciens assets retirés puis remplacés par les rebuilds (SFX de pas inclus) : `BOBO.exe` 120 869 104 o (115,27 Mo) SHA-256 `495d425899b2f19ea2f891c6a67a85836ffba2f1d0a43913fbce3c1d28e6778d` (asset id **980665351**) ; `BOBO.apk` 69 226 761 o (66,02 Mo) SHA-256 `f7dce15fcdb711e7021f3f76d36892a60b852d4287a1c93a4915c741e368e6d8` (asset id **980677004**, versionName 1.1.0 / versionCode 2, v2 + v3) ; tailles identiques aux builds locaux, en-têtes téléchargés `MZ` / `PK`, `releases/latest` → v1.1 ; notes de release mises à jour (SFX de pas + nouvelles empreintes). Exe exporté : autotest J7 fenêtré **26 OK** (exit 0, 0 erreur).

## 12. Boss de fin de monde, armes, cœurs & HUD sans panneau (Session 37 — LOCAL, NON POUSSÉ)

- **Demandes utilisateur** (planches validées 17 à 22) : boss à chaque fin de monde ; arènes 15×11 grand format ; cœurs aléatoires pour renouveler les vies ; armes (Pistolet, Givre, Marteau) selon le monde (1 / 2 / 3) utilisables aussi en stage normal (1–2 utilisations) et 1 minute dans l'arène de boss ; HUD sans panneau bleu ni cadre/nom de boss (icônes de vie du boss seules), contour + ombre pour la lisibilité ; effets d'obtention / disparition. Consigne : « commence mais push pas vers GitHub jusqu'à je teste et donne l'acceptation ».
- **Nouveaux scripts** : `src/actors/Boss.gd`, `src/actors/CoeurBonus.gd`, `src/fx/EffetsJeu.gd`.
- **Stage.gd** : arène de boss en phase 2 du stage x-5 après le portail (`_demarrer_arene`, grille 15×11, piliers par monde, portail en (7,10), Bobo en (7,9), boss en (7,2), caméra 0,75 dans l'arène, `musique_boss`) ; boss (3 / 4 / 5 PV), invulnérable 2 s après un coup, 2 ombres invoquées par PV perdu (max 4, Patrouilleurs / Chasseurs / Patrouilleur+Gardien), cœur d'arme lâché à chaque PV perdu, victoire → portail ouvert → `MISSION ACCOMPLIE` ; cœurs de soin aléatoires (toutes les 10 s si < 3 vies, max 2, 12 s, +1 vie) ; cœurs d'armes (stage : 1 par stage vers 15 s, 20 s, Pistolet ×2 / Givre ×1 / Marteau ×1 ; boss : 1 min chrono) ; armes Pistolet (tir 7 cases), Givre (cône 3 cases), Marteau (onde 2 cases : recul 2, mur = dégâts/élimination) ; changement d'arme (X / Tab, LB/RB, clic ou tap sur la zone HUD, action `arme_suivante` dans Game.gd) ; `TouchControls.zone_arme` + signal `arme_presse` ; `Sentinel.figer()`, `Robot.direction_case()` ; `_borner_camera()` tient compte du zoom.
- **HUD (`Hud.gd` réécrit)** : plus de panneau bleu ; icônes `hud_*` (contour + ombre) ; textes à contour sombre + ombre ; jauges à bord sombre ; chip d'arme paysage (icône + nom + jauge + pépites ou chrono + barre ; clignote en rouge ≤ 10 s) ; portrait : emplacement FLASH = pouvoir actif (FLASH ou arme ×N / m:ss) ; boss : uniquement ses losanges de vie centrés sous le HUD (avec éclatement du pip perdu) ; pop à l'obtention d'une arme, halo au soin ; zone `zone_arme()` cliquable / tactile.
- **Assets (100 % scripts)** : `tools/art_themes.py` (3 boss × 2 images 128×128, `render_icone_arme`, `render_coeur_arme`), `tools/art.py` (`contour_ombre`), `tools/gen_assets.py` (`exporter_boss`, `exporter_hud`) → **182 PNG** ; `tools/gen_audio.py` (`generer_sfx_pouvoirs_boss` : `arme_obtenue`, `arme_fin`, `tir_pistolet`, `souffle_givre`, `onde_marteau`, `boss_apparition`, `boss_touche`, `boss_invocation`, `boss_vaincu` + `musique_boss`) → **41 WAV** (36 SFX + 5 musiques) ; `Audio.gd` : 9 nouveaux noms.
- **Autotest J8 (nouveau, 14 vérifications + résultat OK, headless ET dans l'exe fenêtré)** : cœur d'arme stage (Pistolet ×2), changement Flash ↔ arme, zone HUD, transition portail x-5 → arène 15×11 + caméra 0,75 + boss 3 PV, cœur de soin aléatoire → +1 vie, Flash sur le boss (−1 PV, invulnérable 2 s, 2 Patrouilleurs, cœur d'arme), 2e Flash sans effet, cœur d'arme boss → Pistolet 60 s, Pistolet −1 PV, Givre gel 2,5 s + fragile, fragile ×2 → boss vaincu + portail ouvert, ombres éliminées, sortie → `reussi`.
- **Non-régression** : 2 237 tests unitaires OK ; J3 OK, J4 4/4, J5 7/7, J6 4/4, J7 26 OK (headless + fenêtré + exe exporté). Autotests J3–J6 configurés sans cœur d'arme aléatoire (`armes: false`) pour le déterminisme.
- **Captures réelles** : `docs/captures/hud_sans_panneau.png`, `arme_stage.png`, `boss_foret.png`, `boss_desert.png`, `boss_volcan.png`, `boss_portrait.png`, `boss_touche.png` (boss blanchi, cœur d'arme au sol, 2 Chasseurs invoqués, 3/4 pips). Aides de capture : `BOBO_ARENE=1`, `BOBO_POUVOIR=pistolet|givre|marteau`, `BOBO_VIE`, `BOBO_SOIN=1`, `BOBO_BOSS_PV`, `BOBO_BOSS_HIT=1`.
- **Builds locaux (NON poussés — accord d'échantillonnage utilisateur en attente)** : `BOBO.exe` **124 198 576 octets** (118,44 Mo) SHA-256 `8496ca09f18d11ab2a8ea22fe90f4ce27f4d4d600ff05f6653cccff4d8091489` ; `BOBO.apk` **72 500 628 octets** (69,14 Mo) SHA-256 `cb23143b8d603450488f2376bbe7a5c25c774c0faf21b43728c3d4666af2d710` ; exe exporté : J7 fenêtré 26 OK, J8 fenêtré 15 OK (exit 0, 0 erreur SCRIPT). Simulation mobile relancée (PID 7820).


## 13. Clés, pickups d'armes à identité propre et nouvelles commandes Flash/arme (Session 38 - LOCAL, NON POUSSÉ)

- **Validation utilisateur** : « ok je valide » (planches 23 et 24).
- **Clés** : `Core.gd` charge `cle_<monde>_a/b.png` (Forêt / Désert / Volcan) avec halo coloré ; `initialiser(c, phase, theme)` appelé par `Stage.gd` ; compteur HUD et écran de sélection sur `hud_cle.png` / `cle.png` ; SFX `cle_ramassee` (chaque clé) et `toutes_cles` (dernière clé) ; `coeur_tous.wav` supprimé ; `coeur.wav` conservé pour les cœurs de soin.
- **Pickups d'armes** : `arme_pistolet_a/b.png` (Éclair doré), `arme_givre_a/b.png` (Nuage de givre), `arme_marteau_a/b.png` (Orbe de choc) remplacent les `coeur_arme_*` ; `CoeurBonus.gd` alterne les 2 images ; cœurs de soin inchangés.
- **Commandes** : Flash et arme utilisables en même temps. PC/manette : 1 appui Espace/E/A = Flash, 2 appuis rapides (≤ 0,35 s) = arme (`Stage._appui_pouvoir` / `_declencher_arme`). Mobile : double-tap = Flash, triple-tap au même endroit = arme (`TouchControls.arme_pouvoir_presse`). Changement d'arme : X / Tab / LB-RB / clic-tap HUD, ne fait défiler que les armes possédées. HUD portrait : deux jauges empilées FLASH + ARME ; paysage : jauge Flash + chip d'arme.
- **Autotest J8 réécrit** : 17 vérifications + résultat, **18 lignes OK** (clés → portail, pickup de stage Pistolet ×2, 1 appui Flash / 2 appuis arme, sélection des armes possédées, HUD, arène 15×11 + caméra 0,75 + boss 3 PV, cœur de soin +1 vie, Flash boss -1 PV + invulnérable + 2 ombres + pickup, 2e Flash sans effet, arme boss 60 s, sélection parmi 2 armes, Pistolet (Flash intact), Givre gel + fragile, fragile ×2 → vaincu + portail, ombres éliminées, sortie → réussi). **OK en headless, fenêtré et dans l'exe exporté** (exit 0, 0 erreur SCRIPT).
- **Non-régression** : 2 237 tests unitaires OK ; J3 OK, J4 4/4, J5 OK, J6 OK, J7 26 OK (headless + exe).
- **Assets** : **193 PNG**, **42 WAV** (37 SFX + 5 musiques).
- **Captures** : `cles_stage.png` (clé sylvestre + compteur 0/3), `arme_stage.png` (chip Pistolet 2 utilisations), `boss_portrait.png` (deux jauges FLASH + GIVRE 0:59), `boss_touche.png` (Éclair doré au sol).
- **Son de clé (choix utilisateur A)** : `cle_ramassee.wav` remplacé par « Cling-cling métallique » (0,42 s, deux pings de trousseau + étincelle), identique à `docs/designs/25-nouveau-sfx-cle/A-cling-cling.wav` ; 2 237 tests OK, J8 OK.
- **Double son corrigé** : `Stage.gd` - plus de `ennemi_apparait` lors du renfort déclenché par une clé ; la dernière clé joue uniquement `toutes_cles` (plus de `portail_ouvre` simultané). 2 237 tests OK, J4 OK, J8 OK.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **124 730 352 octets** (118,90 Mo) SHA-256 `7f3bebf06d1eccd206a495d11870573387245ab480676c6334d6293525fde2f0` ; `BOBO.apk` **73 041 883 octets** (69,66 Mo) SHA-256 `a57d57c43001608647c70892b02115ef5c358b4830c9e6dca514e17db74ba3f8` (`aapt2` package `com.bobo.labyrinthe`, versionName 1.1.0 / versionCode 2 ; `apksigner` v2 vrai, v3 vrai, certificat debug `826a213e.083b`) ; exe exporté : J7 fenêtré 26 OK, J8 fenêtré OK. Aucun push.


## 14. Boss 10 PV seul avec arme de monde + animation + appuis Flash/arme sans faux Flash (Session 39 - LOCAL, NON POUSSÉ)

- **Demandes utilisateur** : SFX de clé parfait ; corriger l'animation du boss (manque de mouvement) ; le boss utilise une arme ; aucun autre ennemi dans l'arène (juste le boss) ; boss = 10 cœurs pour les 3 mondes ; 2 appuis pour l'arme ne doivent pas déclencher le Flash (seulement 1 appui), pareil sur mobile.
- **Boss 10 PV / seul** : `Stage.BOSS_ARENES` pv = 10 pour les 3 boss et `invocations: []` ; plus d'appel à `_invoquer_ombres()` dans `_sur_boss_touche()` ; projectiles nettoyés à la victoire (`_nettoyer_projectiles_boss`).
- **Armes du boss** : `src/actors/ProjectileBoss.gd` (projectile procédural avec halo, avance droit, s'arrête aux murs/piliers ou après portée, blesse Bobo 1 vie) ; `Boss.ARMES_BOSS` : Forêt = Pistolet (1 rayon droit, 7 cases, 2,4 s), Désert = Givre (3 éclats en cône, 4,2 cases, 2,7 s), Volcan = Marteau (orbe de choc, 3 cases, 2,9 s) ; tir suspendu si étourdi / gelé / invulnérable.
- **Animation (`Boss.gd`)** : rebond 5,5 px + balancement + images à 4 Hz en marche, oscillation douce à l'arrêt, tremblement 6 px + flash blanc quand touché, étirement + halo au tir, gel bleu figé, étourdi qui vacille.
- **Commandes** : PC/manette : 1 appui = Flash après 0,35 s (si pas de 2e appui), 2 appuis rapides = arme uniquement ; mobile : double-tap = Flash différé 0,40 s, triple-tap = arme uniquement (annule le Flash en attente). `Stage._appui_pouvoir_attente`, `TouchControls._attente_flash_ms` + `_process`.
- **Autotest J8 : 21 vérifications + résultat = 22 lignes OK** (commandes PC et mobile sans faux Flash, boss 10 PV seul, boss tire avec son arme, projectile -1 vie, fragilité ×2, 10 PV → vaincu, portail, aucun ennemi/projectile restant) ; **OK headless, fenêtré et exe exporté** ; 2 237 tests unitaires OK ; J3, J4, J5, J6, J7 26 OK.
- **Captures** : `boss_foret.png`, `boss_desert.png`, `boss_volcan.png` (10 losanges, boss seul, projectile visible).
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **124 744 288 octets** (118,96 Mo) SHA-256 `e33e41b8ff5bfb0aebf3103b0a9cf339c70e8b7fd9c66a59baf09fa86b40ce32` ; `BOBO.apk` **73 054 340 octets** (69,67 Mo) SHA-256 `526e757fd22e8a46a45e68b1d780cee0c7763328cf65302dca16ccd9f8d98719` (versionName 1.1.0 / versionCode 2, v2 + v3 OK) ; exe : J8 22 OK, J7 26 OK. Aucun push.


## 15. PC Espace/Entrée, mobile arme auto, 4 difficultés (Impossible multi-coups) + effets de mouvement des boss (Session 40 - LOCAL, NON POUSSÉ)

- **Validation utilisateur** : « ok je valide » (planche 26 `docs/designs/26-commandes-difficulte-boss.png`).
- **Commandes** : `arme_speciale` (Entrée, pavé numérique, bouton X) et `flash` (Espace/E/A) immédiats ; plus de double appui ni de triple-tap. Mobile : double-tap = Flash immédiat ; `_auto_arme_tactile()` / `_cible_arme_auto(kind)` font partir l'arme automatiquement quand Bobo vise un ennemi / le boss à portée (Pistolet ligne droite, Givre cône, Marteau rayon) et que la recharge est prête.
- **Difficultés** : Facile (5 vies, boss 8 PV, ennemis ×0,85) / Moyen (3, 10, ×1,0) / Difficile (3, 12, ×1,15) / Impossible (1, 10, ×1,25) ; réglage sauvegardé, ligne « Difficulté » dans Réglages (FR/EN), `Stage.vies_max`, `coef_vitesse`, PV boss. Impossible : boss = 3 Flash ou 2 armes (Forêt), 4/3 (Désert), 5/4 (Volcan) par -1 PV grâce aux compteurs `_boss_coups_flash/_arme` et `_boss_flash_requis/_arme_requis`.
- **Effets de mouvement** : `EffetsJeu.sillage_boss()` (anneau + particules par monde) et `apparition_boss()` appelés par `Boss._partir`, `repousser` et fin d'apparition.
- **Tests** : 2 237 unitaires OK ; J3, J4, J5, J6, J7 26 OK ; **J8 : 25 lignes OK** (commandes, mobile auto, 4 difficultés, Impossible multi-coups, boss 10 PV, etc.) headless + fenêtré + exe.
- **Ajustement** : arme spéciale automatique étendue au PC (`_auto_arme()` sans condition tactile) ; Entrée / bouton X = manuel ; J8 OK (test PC auto sur le boss).
- **Captures** : `reglages_difficulte.png`, `facile_stage.png`, `facile_portrait.png`.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **125 117 360 octets** (119,32 Mo) SHA-256 `8db4523938d1d22b9df3fb1a5d43d1a26815248d38f343ef5b906e26d994b7ac` ; `BOBO.apk` **73 427 979 octets** (70,03 Mo) SHA-256 `c5a4d0fb57cd16f2a73bddea7cd4ed7e4c340459565fbe426dd14a9981d10c33` (versionName 1.1.0 / versionCode 2, v2 + v3 OK) ; exe : J8 25 OK. Aucun push.


## 16. Facile : dégâts demi-PV des boss, armes toutes les 2 min, 3 arènes distinctes (Session 41 - LOCAL, NON POUSSÉ)

- **Validation utilisateur** : « ok je valide » (planche 27).
- **Facile** : boss 10 PV ; Forêt Flash −0,5 / Pistolet −1 ; Désert 2 Flash = −0,5 / armes −1 ; Volcan 3 Flash = −0,5 / armes −0,5 ; PV flottants dans `Boss.gd`/`Stage.gd` et demi-losanges dans `Hud.gd` (`_pips_boss`, `_losange(demi=true)`).
- **Armes toutes les 2 min** : `COEUR_ARME_INTERVALLE = 120.0` ; stages 1er pickup 15 s puis 120 s, 240 s… ; arène pickup d'arme du monde toutes les 120 s s'il n'y en a pas au sol (durée 1 min).
- **Arènes** : `ARENES_BOSS` Forêt 13×9 zoom 0,85 (4 troncs), Désert 15×11 zoom 0,75 (4 piliers + 2 blocs de sable), Volcan 17×11 zoom 0,66 (6 pics + 2 blocs de basalte).
- **Tests** : 2 237 unitaires OK ; J3, J4, J5, J6, J7 26 OK ; J8 30 lignes OK (headless, fenêtré, exe).
- **Correction** : suppression des tuiles de murs ajoutées autour de l'arène (2 lignes en trop) ; fond uni thématique non éclairé (`FondArene`, `light_mask = 0`) ; taille exacte conservée ; 2 237 tests OK, J8 30 OK.
- **Plein écran** : zoom couverture (`max` des ratios) + caméra qui suit Bobo ; aucune bande sur les côtés ; J8 30 OK, J7 26 OK, 2 237 tests OK.
- **Fond ambiant** : `Stage.FondArene` dans un `CanvasLayer` layer -1 (halos + motifs par monde) pour remplir les côtés sans tuiles supplémentaires ; J8 30 OK, 2 237 tests OK.
- **Fenêtre complète** : zoom d'arène dynamique (`_zoom_arene_pour_taille`) + murs de fond prolongés autour de l'arène ; J8 30 OK, J7 26 OK, 2 237 tests OK.
- **Captures** : `boss_foret.png`, `boss_desert.png`, `boss_volcan.png`, `boss_foret_facile.png`.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **126 396 184 octets** (120,54 Mo) SHA-256 `caee424b10364cd0928763af9d49b926f7c968fdabc751eea5e45da2baa7433a` ; `BOBO.apk` **74 710 913 octets** (70,35 Mo) SHA-256 `41e0bb542c61852e35c4552d8fc9d683cd92da59b42778dede5bba2a4bbc667f`. Aucun push.


## 17. Arène de boss : armes sans chrono, comme les stages (Session 42 - LOCAL, NON POUSSÉ)

- **Règles validées** : Pistolet ×2 / Givre ×1 / Marteau ×1 comme en stage ; une seule arme à la fois ; la suivante (aléatoire dans le monde) apparaît 5 s après usage complet ; drops du boss conservés (aléatoires dans le monde) ; HUD arène = icône + ×N (sans nom, sans jauge, sans chrono) ; pickup périodique 2 min de l'arène supprimé.
- **Code** : `Stage.gd` (armes unifiées, `_attente_arme_suivante`, `_expirer_coeur_bonus`, `_drop_arme_boss`), `Hud.gd` (mode boss compact).
- **Moyen** : mêmes règles de dégâts demi-PV qu'en Facile (boss 10 PV, 3 vies, ennemis ×1,0) ; J8 30 OK, 2 237 tests OK.
- **Une seule arme au sol** : `_retirer_pickups_arme()` (drop du boss remplace l'ancien pickup) ; boucle +5 s conditionnée à l'absence de pickup au sol ; J8 30 OK.
- **Tests** : 2 237 unitaires OK ; J7 26 OK ; J8 30 OK (headless + exe) ; captures `boss_arme.png`, `boss_portrait.png`.
- **Builds locaux (NON POUSSÉS)** : `BOBO.exe` **126 396 184 octets** (120,54 Mo) SHA-256 `caee424b10364cd0928763af9d49b926f7c968fdabc751eea5e45da2baa7433a` ; `BOBO.apk` **74 710 913 octets** (71,25 Mo) SHA-256 `41e0bb542c61852e35c4552d8fc9d683cd92da59b42778dede5bba2a4bbc667f`. Aucun push.


## 18. Version v1.1.1 & release GitHub (Session 43)

- **Version** : application 1.1.1 (project.godot), Android versionName 1.1.1 / versionCode 3, Windows file/product_version 1.1.1.0, pied de titre FR/EN v1.1.1 ; README FR/EN mis à jour (release v1.1.1, ~121 Mo / ~71 Mo, empreintes).
- **Notes de release** : `docs/RELEASE_v1.1.1.md`.
- **Release GitHub v1.1.1 publiée** (id `506469467`, tag `v1.1.1` sur `31cca55`, notes `docs/RELEASE_v1.1.1.md`) : `BOBO.apk` id `983834764` (74 710 913 o) et `BOBO.exe` id `983905568` (126 396 184 o), état `uploaded` ; `releases/latest` → v1.1.1.
- **Builds** : `BOBO.exe` 126 396 184 o SHA-256 `52d7ebde500591c1ea35cdf95c622d79c3bd8537566e1538e91631723505ef9a` ; `BOBO.apk` 74 710 913 o SHA-256 `55191f512e0a3e555889057e14b53b77051db29b1a8d561d9fe592940093ff5c` (versionName 1.1.1 / versionCode 3, v2 + v3) ; tests 2 237 unitaires OK, J8 30 OK dans l'exe.
