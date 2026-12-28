# JeNo 5.1 — ArnoStyle

Personnalisation de la frame FPV **JeNo 5 (v1.6.0)** basée sur le dépôt officiel [WE-are-FPV/JeNo-5.1](https://github.com/WE-are-FPV/JeNo-5.1).

![Rendu 3D de la frame JeNo 5 ArnoStyle](images/c31ae323-f225-4910-b39d-4d0f32006940.png)

## Aperçu & usinage

![Vue CAO 3D de la frame](images/screenshot_2026-08-19_123636.png)

![Guide d'usinage des plaques ArnoStyle](images/arno_tutorial.png)

| Pièce | Épaisseur | Quantité | Détails d'usinage |
| :--- | :---: | :---: | :--- |
| **Arm** (bras) | 6 mm | x4 | Chanfrein 1 mm (2 faces) + pressnuts (`Ø6.4 × 3.5 mm`, `Ø4.3 × 4 mm`) |
| **Key** | 6 mm | x1 | — |
| **Bottom** | 2.5 mm | x1 | Chanfrein 1 mm + 4 poches prof. 0.5 mm |
| **Top 01** | 2 mm | x1 | Chanfrein 0.7 mm + 4 fraisages |
| **Mid plate** | 2.5 mm | x1 | 4 fraisages M3 + 4 fraisages M2 |
| **Cam plates 25°** | 3 mm | x2 | — |

![Plan 2D des pièces ArnoStyle](images/jeno_5_1.6.0_arnostyle_(1).jpg)

## Structure du dépôt

```text
.
├── 01-frame/   # Fichiers de la frame carbone (DXF, STEP, STL, SVG, PDF)
├── 02-tpu/     # Pièces imprimables en TPU (STL) et leurs sources (STEP, Blender)
├── images/     # Aperçus, visuels et captures de référence
└── readme.md   # Documentation du projet
```

## `01-frame/` — Frame carbone

Fichiers décrivant la frame (version officielle 1.6.0 et variantes personnalisées **ArnoStyle**) :

- **Découpe CNC / plans 2D**
  - `jeno_5_1.6.0_all_versions.dxf` / `jeno_5_1.6.0_all_versions.pdf` — plans complets officiels JeNo 5 v1.6.0
  - `jeno_5_1.6.0_arnostyle.dxf` — variante ArnoStyle (v1)
  - `jeno_5_1.6.0_arnostyle_v2.dxf` — variante ArnoStyle (v2)
  - `jeno_5_1.6.0_arnostyle_v3.dxf` — variante ArnoStyle (v3)
  - `jeno_5_1.6.0_arnostyle_v4.dxf` — variante ArnoStyle (v4)
  - `jeno_5_1.6.0_arnostyle_(1).svg` — export vectoriel SVG
- **Modèles 3D**
  - `jeno_5_1.6.0.step` — modèle CAO officiel JeNo 5 v1.6.0
  - `jeno_platystyle.step` — variante CAO PlatyStyle
  - `jeno_5_1.6.0_arnostyle.stl` — export STL de la frame ArnoStyle

## `02-tpu/` — Pièces TPU & sources 3D

Pièces à imprimer en TPU (les fichiers `.3mf` et `.gcode` ont été retirés pour ne garder que les modèles réutilisables ; à reslicer selon votre imprimante et votre filament) :

- **Pièces JeNo 5 (v1.5+ / v1.6 / v1.x)**
  - `jeno5_1.5+_bumper_back.stl` — bumper arrière
  - `jeno5_1.6_bumper_front_25deg.stl` — bumper avant 25° (standard)
  - `jeno5_1.6_bumper_front_25deg_arnostyle_v3.stl` — bumper avant 25° (ArnoStyle v3)
  - `jeno5_1.6_antennas_doublelinear.stl` — support d'antennes double linéaire
  - `jeno5_1.x_arm_classic.stl` — protection de bras (Classic)
  - `jeno5_1.x_capacitorspike_mount_horizontal.stl` — support condensateur horizontal
- **Pièces personnalisées & sources**
  - `ailerons_edit_arnostyle.blend` / `ailerons_edit_arnostyle1.blend` — sources Blender des ailerons
  - `ailerons_edit_arnostyle.stl` / `ailerons_edit_arnostyle2.stl` — exports STL des ailerons
  - `jeno5_custom-fin-tpu.step` / `jeno5_custom-fin-tpu.stl` — aileron TPU personnalisé (source CAO + export STL)

## `images/` — Visuels & références

Contient les images de référence, aperçus `ArnoStyle`, captures d'écran et le guide d'usinage (`arno_tutorial.png`).

## Crédit

Basé sur le projet open source **[WE-are-FPV/JeNo-5.1](https://github.com/WE-are-FPV/JeNo-5.1)**.
