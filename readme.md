[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

# JeNo 5.1 — ArnoStyle

Version compacte et rabaissée du châssis [WE-are-FPV/JeNo-5.1](https://github.com/WE-are-FPV/JeNo-5.1) (v1.6.0), adaptée pour rentrer un **Walksnail Avatar HD V2 Pro Dual Antenna** à l'arrière tout en gardant les bras en 6 mm.

![JeNo 5.1 ArnoStyle](images/render_arnostyle_hero.png)

## Différences avec le JeNo 5.1 de base

- Corps raccourci de **27,7 mm** (bottom 130,8 mm / top 106,4 mm)
- Hauteur d'entretoises passée de **30 mm à 25 mm**, avec **6 entretoises** au lieu de 8
- Épaisseurs carbone conservées : bras 6 mm, bottom 2,5 mm, mid 2,5 mm, top 2 mm, cam plates 3 mm
- Arrière dimensionné pour un **Walksnail Avatar HD V2 Pro Dual Antenna** (`33,5 × 33,5 × 10,5 mm`)
- Gain théorique d'environ **10,4 g** sur la structure (carbone + entretoises)

![Comparaison 2D JeNo Base vs ArnoStyle](images/comparison_frames_2d.png)

| | JeNo 5.1 Base | ArnoStyle | Écart |
| :--- | :---: | :---: | :---: |
| Bottom plate (2,5 mm) | 158,5 mm | 130,8 mm | −27,7 mm |
| Top plate (2,0 mm) | 134,1 mm | 106,4 mm | −27,7 mm |
| Hauteur cage (Z) | 41,1 mm | 34,5 mm | −6,6 mm |
| Entretoises verticales | 8 × 30 mm | 6 × 25 mm | −2 / −5 mm |
| Bras / Mid / Cam plates | 6 / 2,5 / 3 mm | 6 / 2,5 / 3 mm | — |
| Carbone + entretoises (est.) | ~119,3 g | ~108,9 g | −10,4 g |

## Exemple de setup

- **Frame :** `01-frame/jeno_5_1.6.0_arnostyle_v4.dxf`
- **Entretoises :** 6 × 25 mm (corps) + 2 × 20 mm (cage caméra)
- **VTX :** Walksnail Avatar HD V2 Pro Dual Antenna (à l'arrière, montage 20×20 ou 25,5×25,5)
- **Caméra :** Walksnail Avatar HD Pro (tilt 25°)
- **Moteurs :** 2406 (ou 2207 / 2306)
- **Antennes VTX :** double stick TrueRC 5.8 GHz LHCP (U.FL)
- **Antenne RX/TX :** TBS Crossfire Immortal-T intégrée sous le front bumper V4
- **TPU :** `jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl`, `jeno5_arnostyle_fin_v3.stl`, `jeno5_1.x_arm_arnostyle_v2.stl`, `jeno5_arnostyle_antennas_truerc.stl`, `jeno5_1.5+_bumper_back.stl`

## Découpe & usinage (`01-frame/`)

![Guide d'usinage](images/arno_tutorial.png)

| Pièce | Épaisseur | Qté | Usinage |
| :--- | :---: | :---: | :--- |
| Arm | 6,0 mm | ×4 | Chanfrein 1 mm (2 faces) + pressnuts (`Ø6,4×3,5 mm`, `Ø4,3×4 mm`) |
| Key | 6,0 mm | ×1 | — |
| Bottom | 2,5 mm | ×1 | Chanfrein 1 mm + 4 poches prof. 0,5 mm |
| Top 01 | 2,0 mm | ×1 | Chanfrein 0,7 mm + 4 fraisages |
| Mid plate | 2,5 mm | ×1 | 4 fraisages M3 + 4 fraisages M2 |
| Cam plates 25° | 3,0 mm | ×2 | — |

## TPU (`02-tpu/`)

### Front bumper 25° V4

- Fichiers : `02-tpu/jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl` / `.step` (~10,4 g en TPU 95A)
- Refait de zéro d'après le `dxf v4` : symétrique, aligné sur les 2 entretoises avant, parallèle aux cam plates 25°, prévu pour la bottom en 2,5 mm.
- **Support Crossfire Immortal-T intégré** sous le nez : tunnel Ø3,5 mm avec logement central Ø5,6 mm, fente inférieure pour clipser l'antenne sans débrancher l'U.FL, canal de sortie coax vers l'arrière et 2 passages rilsans encastrés.

![Front Bumper V4](images/bumper_front_v4.png)

### Aileron V3

- Fichiers : `02-tpu/jeno5_arnostyle_fin_v3.stl` / `.step` (~8,9 g en TPU 95A)
- Reconstruit proprement en CAO (étanche, sans défauts de maillage) en gardant le poids et la souplesse de la V2 pour amortir les chocs, avec l'arc intérieur renforcé (`4,2 mm` contre `~2,5 mm` avant) et des congés dans les angles pour éviter que ça ne déchire.

![Aileron V3](images/aileron_v3.png)

### Bumpers de bras V2

- Fichiers : `02-tpu/jeno5_1.x_arm_arnostyle_v2.stl` / `.step` (~4,4 g / bras en TPU 95A)
- Semelle pleine de `2,0 mm` prise directement sous les 4 vis moteur M3 (lamages `Ø6,2 mm`, `1,2 mm` serrés sous les têtes — prévoir des vis M3×9 ou M3×10 mm) pour que le dessous ne puisse plus se décoller.
- Chaussette affinée (`2,0 mm` sur les côtés + lèvre haute `1,0 mm`) et garde-cloche profil bas (`+7,4 mm` au-dessus du bras, dégagement interne `Ø32,2 mm` compatible moteurs larges **2406** ainsi que 2207 / 2306).

![Bumpers de bras V2](images/arm_bumper_v2.png)

### Support double antenne TrueRC

- Fichiers : `02-tpu/jeno5_arnostyle_antennas_truerc.stl` / `.step` (~7,6 g en TPU 95A)
- Adapté aux **entretoises arrière 25 mm** de l'ArnoStyle (`X = ±11,5 mm`), entretoises laissées séparées en bas pour le passage des câbles / bumper arrière sans gêner le Walksnail Avatar HD V2 Pro.
- Deux tubes inclinés en V (`Ø4,2 mm` interne) compatibles sticks **TrueRC Matchstick / Singularity** (`Ø3,5–4,0 mm`) avec fentes latérales `1,9 mm` pour passer le coax sans débrancher les U.FL.

![Support antennes TrueRC](images/antennas_truerc.png)

## Structure du dépôt

```text
.
├── 01-frame/          # Frame actuelle (dxf v4 + stl)
├── 02-tpu/            # TPU compatibles prêts à imprimer (stl + step)
├── 03-frame-history/  # Anciennes versions de la frame (v1–v3)
├── 04-tpu-history/    # Anciennes versions des TPU (bumper v3, ailerons Blender)
├── images/            # Visuels et guide d'usinage
├── LICENSE            # CC BY 4.0
└── readme.md
```

## Usage de l'IA

- **Conception manuelle :** design et itérations de la frame carbone (`dxf v1` à `v4`), cotes d'intégration du Walksnail Avatar HD V2 Pro, guide d'usinage (`arno_tutorial.png`), premiers prototypes TPU et retours terrain.
- **Assisté par IA :** rangement du dépôt, génération des scripts CAO FreeCAD pour les TPU actuels (front bumper V4, aileron V3, bumpers de bras V2, support antennes TrueRC) avec vérification des collisions, rendus 3D Blender / tracés 2D et rédaction de la documentation. Les TPU générés en CAO n'ont pas encore tous été testés en vol — vérifier le serrage et les jeux au montage.

## Crédits

- **[WE are FPV](https://www.wearefpv.fr/)** (`nochamo`, `Jerome / Jéjé FPV`, `MotardGeek`) — frame originale [JeNo 5.1](https://github.com/WE-are-FPV/JeNo-5.1) ([Printables](https://www.printables.com/model/339099-jeno-51-drone-frame)) et TPU officiels (`bumper_back`, `capacitorspike_mount_horizontal`).
- **[Heim FPV](https://www.youtube.com/@heim_fpv589)** (`#bandolovers`) — co-conception du kit TPU Bando officiel.
- **[Platy FPV](https://www.youtube.com/channel/UCqOLDBE34WiqytAgCRManAg)** — [JeNo 5.1 PlatyStyle Edition](https://www.printables.com/model/744619-jeno-51-platystyle-edition), inspiration pour le format compact.
- **Saturn FPV** — *JeNo 5.1 Fin / Aileron* sur Printables, base de l'aileron.
