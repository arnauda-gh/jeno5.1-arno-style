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

- **Frame :** `01-frame/jeno_5_1.6.0_arnostyle_v5.dxf`
- **Entretoises :** 6 × 25 mm (corps) + 2 × 20 mm (cage caméra)
- **VTX :** Walksnail Avatar HD V2 Pro Dual Antenna (à l'arrière, montage 20×20 ou 25,5×25,5)
- **Caméra :** Walksnail Avatar HD Pro (tilt 25°)
- **Moteurs :** 2406 (ou 2207 / 2306)
- **Antennes VTX :** double stick TrueRC 5.8 GHz LHCP (U.FL)
- **Antenne RX/TX :** TBS Crossfire Immortal-T sous la bottom plate (support dédié `jeno5_arnostyle_crossfire_mount.stl`)
- **TPU :** `jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl`, `jeno5_arnostyle_aileron_v3.stl`, `jeno5_1.x_arm_arnostyle_v2.stl`, `jeno5_arnostyle_antennas_truerc.stl`, `jeno5_arnostyle_crossfire_mount.stl`, `jeno5_1.5+_bumper_back.stl`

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

![Kit TPU ArnoStyle](images/tpu_kit.png)

- **Front bumper 25° V4** (`jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl` / `.step`, ~7,4 g) — symétrique et arrondi d'après le `dxf v5`, enveloppe complète des cam plates et des coins avant de la bottom plate (`X = ±17,4 mm`), paroi avant `3,6 mm`, chanfreins intérieurs (~48°) sur les joues et le pont inférieur pour dégager le champ de vision caméra.
- **Support Crossfire Immortal-T** (`jeno5_arnostyle_crossfire_mount.stl` / `.step`, ~2,4 g) — fixé sous la bottom plate par les 2 vis M3 avant + **collier rilsan encastré** faisant le tour du pont carbone (zéro porte-à-faux, impression à plat sans support). Profil en triangle glissant devant/derrière et côtés biseautés, antenne collée directement au carbone, grand berceau (`18,4 × 8,6 × 7,9 mm`) pour le T moulé et passage du coax directement dans le triangle avant.
- **Aileron V3** (`jeno5_arnostyle_aileron_v3.stl` / `.step`, ~5,8 g) — s'arrête juste derrière les vis avant (`Y = 22,8 mm`) pour laisser un maximum de place à la LiPo, profil affiné et arrondi à l'avant qui s'élargit vers l'arrière, fixation centrale étroite (`11 mm`) sur l'entretoise supérieure, ajouré avec arc intérieur renforcé (`≥4 mm`).
- **Support double antenne TrueRC** (`jeno5_arnostyle_antennas_truerc.stl` / `.step`, ~5,9 g) — clips fins en C (`1,5 mm` de paroi, ouverts côté VTX pour zéro surépaisseur devant les entretoises) sur les **entretoises arrière 25 mm** (`X = ±11,5 mm`), séparés en bas pour le passage des câbles / bumper arrière, tubes en V `Ø4,2 mm` compatibles sticks **TrueRC Matchstick / Singularity** avec fentes latérales `1,9 mm`.
- **Bumpers de bras V2** (`jeno5_1.x_arm_arnostyle_v2.stl` / `.step`, ~3,2 g / bras) — profil affiné (`24,9 mm` de large, paroi `1,7 mm`), semelle `2,0 mm` prise sous les 4 vis moteur M3 (lamages `Ø6,2 mm`, vis M3×9 ou M3×10) avec **trou d'aération du bout de bras débouché** pour le flux d'air, garde-cloche profil bas (`Ø32,2 mm` interne, compatible moteurs **2406**, 2207 et 2306).

## Structure du dépôt

```text
.
├── 01-frame/          # Frame actuelle (dxf v5 + stl)
├── 02-tpu/            # TPU compatibles prêts à imprimer (stl + step)
├── 03-frame-history/  # Anciennes versions de la frame (v1–v4)
├── 04-tpu-history/    # Anciennes versions des TPU (bumper v3, ailerons Blender)
├── images/            # Visuels et guide d'usinage
├── scripts/           # Scripts de génération (DXF, FreeCAD, vérif, rendus)
├── Makefile           # Regénération complète du projet
├── LICENSE            # CC BY 4.0
└── readme.md
```

### Regénération (`Makefile`)

Prérequis : Python 3, FreeCAD (natif ou Flatpak) et Blender.

```bash
make deps   # installe les dépendances Python dans .venv/
make        # regénère les TPU, vérifie les collisions et regénère les images 2D/3D
make help   # liste toutes les cibles (dxf, tpu, verify, images-2d, images-3d, clean)
```

## Usage de l'IA

- **Conception manuelle :** design de la frame carbone (`dxf v1` à `v5`), intégration du Walksnail Avatar HD V2 Pro, guide d'usinage et premiers prototypes TPU.
- **Assisté par IA :** organisation du dépôt, conception/modification des TPU actuels (front bumper V4, support Crossfire, aileron V3, bumpers de bras V2, support antennes TrueRC), visuels et documentation. L'aileron V3 et les bumpers de bras V2 sont testés et validés ; le front bumper V4, le support Crossfire et le support antennes TrueRC restent à tester.

## Crédits

- **[WE are FPV](https://www.wearefpv.fr/)** (`nochamo`, `Jerome / Jéjé FPV`, `MotardGeek`) — frame originale [JeNo 5.1](https://github.com/WE-are-FPV/JeNo-5.1) ([Printables](https://www.printables.com/model/339099-jeno-51-drone-frame)) et TPU officiels (`bumper_back`, `capacitorspike_mount_horizontal`).
- **[Heim FPV](https://www.youtube.com/@heim_fpv589)** (`#bandolovers`) — co-conception du kit TPU Bando officiel.
- **[Platy FPV](https://www.youtube.com/channel/UCqOLDBE34WiqytAgCRManAg)** — [JeNo 5.1 PlatyStyle Edition](https://www.printables.com/model/744619-jeno-51-platystyle-edition), inspiration pour le format compact.
- **Saturn FPV** — *JeNo 5.1 Fin / Aileron* sur Printables, base de l'aileron.
