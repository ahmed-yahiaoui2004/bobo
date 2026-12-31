BOBO v1.1 - Forêt, Désert & Volcan : environnements, animations et effets

Mise à jour majeure : les 3 mondes ont désormais leur décor, leurs ennemis, leurs obstacles et leurs effets animés. Mêmes labyrinthes, mêmes règles, même gameplay.

### Nouveautés
- **3 environnements** (habillage visuel uniquement) : **Forêt** (Monde 1 - AUBE, vert mousse, lucioles), **Désert** (Monde 2 - CRÉPUSCULE, sable rose, ondulations), **Volcan** (Monde 3 - ÉCLIPSE, braises, fissures de lave) - 27 tuiles de sol/murs + teinte de nuit par monde.
- **Ennemis & obstacles adaptés à chaque monde** (mêmes comportements, mêmes hitbox) : ombres sylvestres vertes, ombres du désert prune/or, ombres de lave orange ; pointes, laser, bloc mobile, porte et levier suivent le biome - 57 nouveaux sprites 64×64 (164 PNG générés par scripts).
- **Animations des ennemis et des obstacles** (purement visuelles) : flottement du Patrouilleur et du Chasseur, respiration du Gardien, halos qui pulsent, éclat « ! » + gerbe de particules quand le Chasseur repère Bobo, repos grisé ; pointes qui clignotent puis étincellent, laser qui scintille et éclate à l'allumage, chevrons du bloc mobile qui pulsent, porte qui s'ouvre en fondu (0,3 s), levier qui bascule avec halo ambre.
- **Marche de Bobo animée** : cycle en 4 temps (contact / passage), rebond, étirement-écrasement, léger penché en profil, lanterne qui pulse à chaque pas. **Effets de pas par monde** : Forêt = feuilles vertes + lucioles + anneau vert mousse ; Désert = sable rose + grains dorés + anneau rose ; Volcan = braises + cendres + fissure de lave + anneau orange.
- **Effets d'ennemis par monde** : traînée de particules du biome en déplacement, particules qui giclent à l'alerte du Chasseur, particules en orbite + anneau au sol pour le Gardien.
- **Sélection des stages en portrait** : nouvelle grille lumineuse (variante C).

### Équilibrage & corrections
- **Chasseur rééquilibré** : poursuite limitée à 7 s max (il lâche prise même s'il voit encore Bobo), puis repos de 5 s sans aucune détection ; abandon toujours après 3 s sans voir Bobo.
- **Écran « Mission accomplie »** : boutons SUIVANT / REJOUER / MENU (et RÉESSAYER / MENU) cliquables au doigt sur mobile (les contrôles tactiles sont masqués sur les écrans de résultat) ; la touche Entrée fonctionne à nouveau (Entrée / Espace = continuer, R = rejouer, A / Échap = menu).

### Téléchargements
- **Windows 10/11 64 bits** : BOBO.exe (autonome, ~115 Mo, données du jeu embarquées) - double-clic, aucune installation.
- **Android** : BOBO.apk (~66 Mo, arm64-v8a + armeabi-v7a, targetSdk 36, version 1.1.0). APK signé avec la clé de debug (v2 + v3) : autoriser à installer des applications inconnues pour l'installer. Non testé sur téléphone (best effort).

### Empreintes (SHA-256) - build v1.1 du 31/12
- BOBO.exe : d69c3778308d174370d5396972e4a2ed3154e9b9c351853a848ece32acaa65e9
- BOBO.apk : e3da90f7f675e30cbd9c47220d6a7d2fb74e040af13596eb797bc9b17b5bcf29

### Mise à jour depuis la v1.0
Pas de mise à jour automatique (jeu hors-ligne) : retélécharge le fichier ci-dessous et remplace l'ancien.
- **Windows** : ferme l'ancien BOBO, remplace `BOBO.exe` par le nouveau et relance-le — sauvegarde conservée (`%APPDATA%\BOBO\save.json`).
- **Android** : installe le nouvel APK par-dessus l'ancien (même application, même clé de signature) — progrès et réglages conservés. Ne désinstalle pas l'ancienne version d'abord.

### Contrôles
- PC : se déplacer au clic sur une case (chemin A*) ou ZQSD / WASD / flèches - Flash : Espace ou E - Menu Pause : touche A (ou P) - curseur masqué en jeu, visible dans les menus. Sur l'écran de résultat : Entrée / Espace = continuer, R = rejouer, A / Échap = menu.
- Mobile : **joystick libre** - il apparaît là où tu touches (n'importe où sous le HUD), glisse pour te déplacer, et disparaît quand tu relâches (pas de tap-to-move) - **double-tap rapide sur le joystick = Flash** (plus de bouton Flash) - bouton Pause en haut à droite. HUD portrait : vies, Flash, cœurs, chrono, pause.

### Contenu du dépôt
Sources GDScript, générateurs Python des assets (images, sons, musiques, PDF), tests automatiques (2 237 vérifications headless + autotests J3-J7, J7 en 26 vérifications), captures, documentation (README.md FR/EN avec boutons de téléchargement, docs/RAPPORT_DE_TESTS.md, PLAN.md).
