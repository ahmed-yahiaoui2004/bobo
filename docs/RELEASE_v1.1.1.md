# BOBO v1.1.1 — Aventure complète : clés, armes, boss & difficultés

Mise à jour majeure pour **Windows** et **Android** : les 15 stages gardent leur labyrinthe, avec désormais des clés à collecter, des armes spéciales, un boss de fin de monde et 4 modes de difficulté.

## Nouveautés depuis la v1.1

### Clés & pickups
- Les cœurs de progression deviennent des **clés par monde** : **Clé Sylvestre** (Forêt), **Clé du Crépuscule** (Désert), **Clé de Lave** (Volcan) — même rôle : toutes les clés ouvrent le portail.
- Nouveaux sons de clé : **`cle_ramassee`** (Cling-cling métallique, 2 pings de trousseau + étincelle) et **`toutes_cles`** quand toutes les clés sont réunies. Un seul son par clé (plus de chevauchement avec l'ennemi renfort ni avec le portail).
- Pickups d'armes à identité propre : **Éclair doré** (Pistolet), **Nuage de givre** (Givre), **Orbe de choc** (Marteau). Les cœurs jaunes de l'arène restent des **cœurs de soin** (+1 vie).

### Armes spéciales
- **Pistolet de lumière** (Monde 1) : tir droit 7 cases — **×2 utilisations**. **Souffle de givre** (Monde 2) : cône 3 cases, gèle 4 s (boss 2,5 s + fragile ×2) — **×1**. **Marteau** (Monde 3) : onde 2 cases, repousse, mur = dégâts/élimination, boss étourdi 2 s — **×1**.
- Stages normaux : 1er pickup d'arme vers 15 s, puis un **nouveau toutes les 2 min** (reste 20 s au sol).
- **PC** : `Espace` = Flash, `Entrée` = arme spéciale (manuel) ; l'arme part aussi **automatiquement** quand Bobo vise un ennemi / le boss à portée et que la recharge est prête.
- **Mobile** : double-tap = Flash ; l'arme spéciale est **automatique** quand Bobo vise un ennemi / le boss à portée.
- **Arène de boss** : mêmes règles qu'en stage (Pistolet ×2, Givre ×1, Marteau ×1, une seule arme à la fois, ramasser une autre remplace) ; **pas de chrono** ; HUD = **icône + ×N**. Le boss lâche une arme au hasard dans son monde à chaque PV perdu ; une seule arme au sol à la fois ; après usage complet de l'arme en cours, la suivante (aléatoire dans le monde) apparaît **5 s après**.

### Boss de fin de monde
- **Phase 2 des stages x-5**, après le portail : **Gardien Sylvestre** (Forêt), **Gardien du Crépuscule** (Désert), **Colosse de Lave** (Volcan) — **10 PV**, **seuls dans l'arène** (aucune ombre invoquée).
- **Arènes différentes par boss** : **Forêt 13×9** (77 cases, 4 troncs aux coins), **Désert 15×11** (117 cases, 4 piliers + 2 blocs de sable), **Volcan 17×11** (135 cases, 6 pics + 2 blocs de basalte) — zoom « couverture » plein écran, caméra qui suit Bobo.
- Chaque boss **utilise l'arme de son monde** : Pistolet (rayon droit), Givre (cône de 3 éclats), Marteau (orbe de choc) ; ses projectiles blessent 1 vie et s'arrêtent aux murs.
- **Animation renforcée** : rebond + balancement en marche, tremblement quand touché, étirement au tir, états gelé/étourdi ; **effets de mouvement** par monde (Forêt feuilles/lucioles, Désert sable/grains dorés, Volcan braises/cendres) + gerbe d'apparition.
- Cœurs de soin dans l'arène (toutes les 10 s si moins de 3 vies, max 2 au sol) ; à 0 PV, le portail s'ouvre puis `MISSION ACCOMPLIE`.

### 4 modes de difficulté (Réglages > Difficulté)
| Mode | Vies | Boss PV | Ennemis | Dégâts des boss |
|---|---|---|---|---|
| **Facile** | 5 | 10 | ×0,85 | Forêt : Flash −0,5 / Pistolet −1 · Désert : 2 Flash = −0,5 / armes −1 · Volcan : 3 Flash = −0,5 / armes −0,5 |
| **Moyen** (défaut) | 3 | 10 | ×1,00 | mêmes règles demi-PV qu'en Facile |
| **Difficile** | 3 | 12 | ×1,15 | 1 Flash ou 1 arme = −1 PV |
| **Impossible** | 1 | 10 | ×1,25 | Forêt : 3 Flash ou 2 armes = −1 PV · Désert : 4/3 · Volcan : 5/4 |

### HUD, effets & audio
- HUD « sans panneau » : icônes et textes à contour + ombre, jauges à bord sombre, compteur de clés, **demi-losanges** pour les 0,5 PV des boss, losanges de vie du boss centrés sous le HUD, chip d'arme compact (icône + ×N dans l'arène).
- Effets : arme obtenue/perdue, soin, clé ramassée, ombre éliminée, boss touché (`VAINCU !`), clignotement/expiration des pickups.
- **37 effets + 5 musiques** générés par scripts (dont musique de boss, sons d'armes, de clés et de cœurs) ; 193 PNG générés par scripts.

## Téléchargement & installation

- **Windows 10/11 64 bits** : télécharge `BOBO.exe` ci-dessous, remplace l'ancien fichier et lance-le. Sauvegarde conservée (`%APPDATA%\BOBO\save.json`).
- **Android 7+** : installe `BOBO.apk` **par-dessus l'ancienne version** (même application `com.bobo.labyrinthe`, même clé de signature) — progression et réglages conservés. VersionName **1.1.1**, versionCode **3**.

## Fichiers & empreintes SHA-256

| Fichier | Taille | SHA-256 |
|---|---|---|
| `BOBO.exe` | 126 396 184 octets (120,54 Mo) | `52d7ebde500591c1ea35cdf95c622d79c3bd8537566e1538e91631723505ef9a` |
| `BOBO.apk` | 74 710 913 octets (71,25 Mo) | `55191f512e0a3e555889057e14b53b77051db29b1a8d561d9fe592940093ff5c` |

Tests : 2 237 vérifications unitaires OK ; autotests J3–J8 OK (J8 : 30 vérifications, headless + fenêtré + exe exporté).
