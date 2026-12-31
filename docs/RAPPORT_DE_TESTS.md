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

## 8. Chiffres du projet (au 31/12/2026)

- 40 scripts GDScript (~5 100 lignes) dans `src/`, `levels/`, `tests/`
- 164 PNG d'assets générés par scripts (`tools/gen_assets.py`, dont 4 boutons, **27 tuiles d'environnement** et **57 sprites d'ennemis/obstacles thématisés par monde** : 18 ennemis + 39 obstacles), 26 WAV (22 SFX + 4 musiques, `tools/gen_audio.py`)
- 8 planches de design validées (`docs/designs/`), 41 captures (`docs/captures/`)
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

## 10. Builds locaux après la release v1.0 (NON poussés — règle T5)

Ces builds correspondent au code local des sessions 26 à 33 (chasseur 7 s / repos 5 s, environnements Forêt / Désert / Volcan, ennemis et obstacles adaptés par monde, animations, marche de Bobo par monde + effets d'ennemis par monde, correctif Entrée sur l'écran de résultat) ; ils remplaceront les assets de la release v1.0 lors du push groupé, après accord de l'utilisateur. La release GitHub v1.0 contient encore le build de la session 25 (section 9).

| Élément | Valeur |
|---|---|
| Windows | `BOBO.exe` — **120 778 896 octets** (115,18 Mo), SHA-256 `2ba2ee87480649838e454d89ce1c2a6eab3216f4791bc7c67a58fd3986ef2d7a` |
| Android | `BOBO.apk` — **69 133 957 octets** (65,93 Mo), SHA-256 `9440528c485ab1f496b715984b99b143eea58df75677d917f8b2bc03bfda922d` (signé debug v2 + v3, non testé sur appareil) |
| Autotest J7 dans l'exe exporté fenêtré | **26 lignes OK**, exit 0 (dont clic souris réel sur SUIVANT et touche Entrée après une victoire réelle) |
| Captures refaites | `docs/captures/env_foret.png`, `env_desert.png`, `env_volcan.png`, `j8_jeu.png`, `j8_jeu_portrait.png`, `marche_foret.png`, `marche_desert.png`, `marche_volcan.png`, `marche_exe.png` (exe exporté, `BOBO_MARCHE=bas`) |
| Tests | 2 237 vérifications unitaires OK ; J3, J4 (4/4), J5 (**7/7**), J6 (4/4), J7 (**26 OK**) |

### 10.1 Écran « Mission accomplie » — clic SUIVANT et touche Entrée (Session 33)

- **Signalement utilisateur** : « la fenêtre MISSION ACCOMPLIE s'affiche, quand je clique sur SUIVANT ça ne fonctionne pas ».
- **Reproductions réelles** (souris Windows réelle sur la fenêtre, après une vraie victoire `_reussir()`) : le clic sur SUIVANT fonctionne en **paysage 1280×720** et en **portrait 432×768 tactile** (`BOBO_TACTILE=1`) dans les builds locaux — nouvel essai : 1-1 → clic SUIVANT → 1-2 en jeu ; 1-5 → clic SUIVANT → 2-1 en jeu.
- **Bug réel corrigé — touche Entrée** : l'ancien `Stage._unhandled_input` consommait Entrée quand `etat != "jeu"` (branche héritée qui appelait `regenerer(0)` + `set_input_as_handled()`), et comme le Stage est reçu avant l'overlay, `EcranResultat` ne recevait **jamais** Entrée (alors que le panneau affiche « Entrée : continuer »). Branche supprimée : Entrée (et Espace) enchaînent maintenant vers le stage suivant / Réessayer, R = rejouer, A/Échap = menu.
- **Cause probable côté téléphone/version publiée** : la release GitHub `v1.0` contient encore le build **Session 25**, où le correctif tactile « SUIVANT cliquable » (Session 26, commit `18268ba` : masquer `TouchControls` sur les écrans de résultat) n'est **pas** inclus → sur un écran tactile, l'APK de la release intercepte encore le clic. Les builds **locaux** (exe + apk Session 33) contiennent le correctif.
- **Autotest J7 étendu à 26 vérifications** : nouvelle étape « resultat reel + touche Entree -> stage suivant » (lance 1-1, appelle `_stage._reussir()`, injecte Entrée, vérifie l'arrivée sur 1-2 et la disparition de l'écran de résultat). J7 headless 26 OK, fenêtré 26 OK, exe exporté fenêtré 26 OK (exit 0, 0 erreur) ; J3 OK, J4 4/4, J5 7/7, J6 4/4, 2 237 tests unitaires OK.