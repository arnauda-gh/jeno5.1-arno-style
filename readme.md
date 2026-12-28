[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

# JeNo 5.1 — ArnoStyle

Personnalisation compacte et rabaissée de la frame FPV **JeNo 5.1 (v1.6.0)** basée sur le projet open-source [WE-are-FPV/JeNo-5.1](https://github.com/WE-are-FPV/JeNo-5.1), **calculée sur mesure pour loger un VTX Walksnail Avatar HD V2 Pro (Dual Antenna) à l'arrière** tout en conservant la rigidité des bras 6 mm.

![Rendu 3D studio — JeNo 5.1 ArnoStyle avec Bumper V4, Aileron V3 et Walksnail Avatar HD V2 Pro](images/render_arnostyle_hero.png)

---

## Sommaire

- [Présentation & philosophie](#présentation--philosophie)
- [Comparaison : JeNo 5.1 Base vs ArnoStyle](#comparaison--jeno-51-base-vs-arnostyle)
- [Exemple de configuration (Walksnail Avatar HD V2 Pro)](#exemple-de-configuration-walksnail-avatar-hd-v2-pro)
- [TPU améliorés (`02-tpu/`)](#tpu-améliorés-02-tpu)
  - [Front Bumper 25° ArnoStyle V4 (refonte complète)](#front-bumper-25-arnostyle-v4-refonte-complète)
  - [Aileron / Shark Fin ArnoStyle V3 (arc intérieur renforcé)](#aileron--shark-fin-arnostyle-v3-arc-intérieur-renforcé)
- [Usinage & découpe carbone (`01-frame/`)](#usinage--découpe-carbone-01-frame)
- [Structure du dépôt](#structure-du-dépôt)
- [Crédits & remerciements](#crédits--remerciements)

---

## Présentation & philosophie

La **JeNo 5.1 ArnoStyle** combine le meilleur de deux approches :
- Les **épaisseurs éprouvées et les bras 6 mm** du **JeNo 5.1 officiel (v1.6.0)** (`Bottom 2,5 mm`, `Mid 2,5 mm`, `Top 2,0 mm`, `Cam plates 3,0 mm`).
- L'esprit **compact et rabaissé** inspiré du **PlatyStyle** : corps raccourci de **27,8 mm**, suppression de la paire d'entretoises avant (**6 entretoises au lieu de 8**), et hauteur de cage ramenée de **30 mm à 25 mm**.
- **Baie arrière dimensionnée pour le Walksnail Avatar HD V2 Pro Dual Antenna** (`33,5 × 33,5 × 10,5 mm`) : suffisamment basse pour abaisser le centre de gravité, mais avec 25 mm d'entretoises (vs 23 mm sur PlatyStyle) pour conserver un passage propre du VTX, des pigtails double antenne et de la stack.

---

## Comparaison : JeNo 5.1 Base vs ArnoStyle

### Comparaison 3D à l'échelle

![Comparaison 3D JeNo 5.1 Base vs JeNo 5.1 ArnoStyle](images/comparison_frames_3d.png)

### Comparaison géométrique 2D (plaques & profil latéral)

![Comparaison géométrique 2D JeNo 5.1 Base vs JeNo 5.1 ArnoStyle](images/comparison_frames_2d.png)

### Tableau récapitulatif des spécifications

| Caractéristique | JeNo 5.1 Base (v1.6.0) | PlatyStyle *(référence)* | **JeNo 5.1 ArnoStyle** | Écart vs Base |
| :--- | :---: | :---: | :---: | :---: |
| **Longueur Bottom Plate** | 158,5 mm | ~130 mm *(split)* | **130,7 mm** | **−27,8 mm** |
| **Longueur Top Plate** | 134,1 mm | ~105 mm | **106,4 mm** | **−27,7 mm** |
| **Hauteur totale cage (Z)** | 41,1 mm | 28,1 mm | **34,3 mm** | **−6,8 mm** |
| **Entretoises verticales** | 8 × 30 mm | 6 × 23 mm | **6 × 25 mm** | **−2 pcs / −5 mm** |
| **Entretoises cam (avant)** | 2 × 20 mm | 2 × 20 mm | **2 × 20 mm** | Identique |
| **Bottom / Mid / Top** | 2,5 / 2,5 / 2,0 mm | 2,5 / 2,5 / 2,0 mm | **2,5 / 2,5 / 2,0 mm** | Identique |
| **Bras (Arms)** | 6,0 mm | 5,5 mm | **6,0 mm** | Identique |
| **Poids carbone estimé*** | 109,3 g | ~95 g | **102,1 g** | **−7,2 g** |
| **Poids entretoises alu*** | 10,1 g | ~6,2 g | **6,8 g** | **−3,3 g** |
| **Total carbone + entretoises*** | **119,3 g** | ~101 g | **108,9 g** | **−10,4 g** |
| **Intégration VTX arrière** | DJI O3 / O4 Pro / Std | Analogique compact | **Walksnail Avatar HD V2 Pro Dual Antenna** | Calculé sur mesure |

<sub>* Estimation théorique basée sur du carbone 3K à 1,55 g/cm³ et des entretoises aluminium M3 Ø5 mm (hors visserie et TPU).</sub>

---

## Exemple de configuration (Walksnail Avatar HD V2 Pro)

Cette frame a été calculée autour du montage suivant :

| Composant | Référence / Spécification | Remarques |
| :--- | :--- | :--- |
| **Châssis** | JeNo 5.1 ArnoStyle (`dxf v4`) | Bottom 2,5 mm · Top 2,0 mm · Mid 2,5 mm · Bras 6,0 mm · Cam plates 25° 3,0 mm |
| **Entretoises** | 6 × M3 Ø5 mm (H = 25 mm) + 2 × M3 Ø5 mm (L = 20 mm) | Cage abaissée à 25 mm |
| **VTX / Système HD** | **Walksnail Avatar HD V2 Pro (Dual Antenna)** | Encombrement arrière `33,5 × 33,5 × 10,5 mm` (montage 20×20 / 25,5×25,5 mm prévu dans la bottom plate) |
| **Caméra FPV** | Walksnail Avatar HD Pro (19/20 mm) | Tilt optimisé 25°, FOV 100 % dégagé |
| **Protection avant** | `jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl` | TPU 95A (~10,1 g) |
| **Aileron / Turtle** | `jeno5_arnostyle_fin_v3.stl` | TPU 95A (~14,7 g), arc intérieur renforcé |
| **Protection arrière / antennes** | `jeno5_1.5+_bumper_back.stl` & `jeno5_1.6_antennas_doublelinear.stl` | Double antenne linéaire Walksnail |

---

## TPU améliorés (`02-tpu/`)

Les deux pièces critiques personnalisées pour la version ArnoStyle ont été **entièrement reconstruites de zéro en CAO paramétrique B-Rep (FreeCAD)** à partir des cotes exactes du plan `jeno_5_1.6.0_arnostyle_v4.dxf` (fournies en **`.step` éditable** et **`.stl` 100 % étanche**).

### Front Bumper 25° ArnoStyle V4 (refonte complète)

![Comparaison Front Bumper V3 vs V4](images/comparison_bumper_v3_vs_v4.png)

**Fichiers recommandés :**
- `02-tpu/jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl` *(impression)*
- `02-tpu/jeno5_1.6_bumper_front_25deg_arnostyle_v4.step` *(source CAO)*

**Améliorations par rapport à la V3 :**
- **Symétrie exacte** (`X = ±17,50 mm`, correction du décalage asymétrique de `+0,65 mm` de la V3).
- **Alignement exact des deux entretoises avant** (`Ø5 mm` basse à `Y=56,35 / Z=4,70` et haute à `Y=44,76 / Z=28,89`) avec clip en C sur l'entretoise basse et lamages M3 (`Ø6,2 mm`) sur les joues.
- **Armure avant 4,2 mm strictement parallèle à la pente 25,6°** des cam plates ArnoStyle (`3,0 mm`), sans aucune intrusion dans le canal caméra 20 mm (`|X| ≥ 10 mm`).
- **Emboîtement précis sur la bottom plate 2,5 mm** (`+0,15 mm` de jeu TPU) avec patin inférieur de protection (`2,55 mm`) et **slot Bando d'absorption de choc** dans le menton avant.
- **Vérification booléenne :** `0,000 mm³` de collision avec le carbone, les entretoises et l'aileron V3.

### Aileron / Shark Fin ArnoStyle V3 (arc intérieur renforcé)

![Comparaison Aileron V2 Blender vs V3 FreeCAD renforcé](images/comparison_fin_v2_vs_v3.png)

**Fichiers recommandés :**
- `02-tpu/jeno5_arnostyle_fin_v3.stl` *(impression)*
- `02-tpu/jeno5_arnostyle_fin_v3.step` *(source CAO)*

**Améliorations par rapport à l'édition Blender V2 :**
- **Maillage 100 % propre et étanche** (*watertight*, 1 seul corps solide, `0` arête ouverte, `0` arête non-manifold — contre 138 arêtes ouvertes, 270 erreurs non-manifold et 137 fragments sur la V2 Blender).
- **Arc intérieur arrière massivement renforcé** : épaisseur portée de **~2,5–3,0 mm à 6,2 mm** avec une **colonne dorsale continue** de la base jusqu'au sommet (×2,2 en épaisseur) pour résister aux chocs LiPo et au *turtle mode* sans déchirure.
- **Congés anti-amorces (`R2,2–R2,4 mm`)** dans toutes les fenêtres latérales et à la racine de l'arc intérieur.
- **Ajustement exact sur la top plate 2,0 mm (`DXF v4`)** : oreilles de fixation centrées sur les entretoises avant (`X = ±16,48 mm`), bague exacte sur l'entretoise cam supérieure (`Ø5,2 mm`), dégagement complet des slots de strap LiPo et `0,000 mm³` de collision avec le Front Bumper V4.

> **Conseils d'impression (TPU 95A) :**
> - **Buse :** 0,4 mm · **Hauteur de couche :** 0,20 mm · **Périmètres :** 3 à 4 parois · **Remplissage :** 30–40 % gyroïde (ou 100 % sur le bumper avant pour un usage Bando intensif).
> - **Orientation :** Bumper V4 sur le flanc ou à plat ; Aileron V3 à plat sur sa base (ou sur le flanc pour orienter les couches dans le sens de l'arc intérieur pour une résistance maximale au délaminage).

---

## Usinage & découpe carbone (`01-frame/`)

![Guide d'usinage des plaques ArnoStyle](images/arno_tutorial.png)

| Pièce | Épaisseur | Quantité | Détails d'usinage |
| :--- | :---: | :---: | :--- |
| **Arm** (bras) | 6,0 mm | x4 | Chanfrein 1 mm (2 faces) + pressnuts (`Ø6,4 × 3,5 mm`, `Ø4,3 × 4 mm`) |
| **Key** | 6,0 mm | x1 | — |
| **Bottom** | 2,5 mm | x1 | Chanfrein 1 mm + 4 poches prof. 0,5 mm |
| **Top 01** | 2,0 mm | x1 | Chanfrein 0,7 mm + 4 fraisages |
| **Mid plate** | 2,5 mm | x1 | 4 fraisages M3 + 4 fraisages M2 |
| **Cam plates 25°** | 3,0 mm | x2 | — |

![Plan 2D des pièces ArnoStyle](images/jeno_5_1.6.0_arnostyle_(1).jpg)

---

## Structure du dépôt

```text
.
├── 01-frame/   # Fichiers de la frame carbone (DXF v1–v4, STEP, STL, SVG, PDF)
├── 02-tpu/     # Pièces imprimables en TPU (STL + sources STEP / Blender)
├── images/     # Rendus studio, comparatifs 2D/3D et guide d'usinage
├── LICENSE     # Licence CC BY 4.0 (héritée de WE-are-FPV/JeNo-5.1)
└── readme.md   # Documentation du projet
```

<details>
<summary><strong>Inventaire détaillé des fichiers (01-frame & 02-tpu)</strong></summary>

### `01-frame/`
- `jeno_5_1.6.0_arnostyle_v4.dxf` — **dernière version recommandée pour la découpe CNC**
- `jeno_5_1.6.0_arnostyle.dxf`, `_v2.dxf`, `_v3.dxf` — itérations précédentes
- `jeno_5_1.6.0_arnostyle_(1).svg` — export vectoriel SVG
- `jeno_5_1.6.0_arnostyle.stl` — assemblage 3D visuel ArnoStyle
- `jeno_5_1.6.0_all_versions.dxf` / `.pdf` & `jeno_5_1.6.0.step` — fichiers officiels JeNo 5.1 v1.6.0 (référence)
- `jeno_platystyle.step` — référence CAO PlatyStyle

### `02-tpu/`
- **Nouvelles pièces ArnoStyle recommandées (FreeCAD B-Rep, STEP + STL) :**
  - `jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl` / `.step` — **Front Bumper 25° V4 (recommandé)**
  - `jeno5_arnostyle_fin_v3.stl` / `.step` — **Aileron renforcé V3 (recommandé)**
- **Pièces TPU officielles WE are FPV (compatibles ArnoStyle) :**
  - `jeno5_1.5+_bumper_back.stl` — bumper arrière
  - `jeno5_1.6_antennas_doublelinear.stl` — support double antenne linéaire (Walksnail / O4)
  - `jeno5_1.x_arm_classic.stl` — protections de bras Classic
  - `jeno5_1.x_capacitorspike_mount_horizontal.stl` — support condensateur horizontal
  - `jeno5_1.6_bumper_front_25deg.stl` — bumper avant JeNo 1.6 officiel (référence)
- **Archives & bases de travail :**
  - `jeno5_1.6_bumper_front_25deg_arnostyle_v3.stl` — ancienne version du bumper avant
  - `jeno5_custom-fin-tpu.step` / `.stl` — aileron d'origine par Saturn FPV (base du remix)
  - `ailerons_edit_arnostyle.stl`, `ailerons_edit_arnostyle2.stl`, `.blend` — anciennes itérations Blender de l'aileron

</details>

---

## Crédits & remerciements

Un grand merci aux créateurs de la communauté FPV open-source dont le travail a rendu cette personnalisation possible :

- **Équipe [WE are FPV](https://www.wearefpv.fr/)** (**nochamo**, **Jerome / Jéjé FPV**, **MotardGeek**) — conception du châssis open-source **[JeNo 5.1](https://github.com/WE-are-FPV/JeNo-5.1)** ([page Printables](https://www.printables.com/model/339099-jeno-51-drone-frame)) et des TPU officiels (`bumper_back`, `antennas_doublelinear`, `bumper_front_25deg`, `arm_classic`, `capacitorspike_mount_horizontal`).
- **Alex / [Heim FPV](https://www.youtube.com/@heim_fpv589)** (équipe `#bandolovers`) — co-conception du **kit TPU Bando** officiel du JeNo 5.1 (bumpers avant/arrière et protections de bras).
- **[Platy FPV](https://www.youtube.com/channel/UCqOLDBE34WiqytAgCRManAg)** — créateur du remix **[JeNo 5.1" - PlatyStyle Edition](https://www.printables.com/model/744619-jeno-51-platystyle-edition)** (`jeno_platystyle.step`), source d'inspiration majeure pour l'architecture compacte et rabaissée.
- **Saturn FPV** — créateur de l'aileron TPU d'origine (**JeNo 5.1 Fin / Aileron** sur Printables, `jeno5_custom-fin-tpu.step` / `.stl`) ayant servi de base géométrique à la version ArnoStyle renforcée.

Ce projet reste sous licence **CC BY 4.0**, dans le respect de la licence d'origine du dépôt [WE-are-FPV/JeNo-5.1](https://github.com/WE-are-FPV/JeNo-5.1).
