# JeNo 5.1 ArnoStyle — Pipeline de regénération (DXF -> TPU -> Vérif -> Images)
# Outils requis : Python 3 (make deps), FreeCAD (freecadcmd ou Flatpak), Blender

VENV     ?= .venv
PYTHON   ?= $(if $(wildcard $(VENV)/bin/python),$(VENV)/bin/python,python3)
FREECAD  ?= $(shell command -v freecadcmd 2>/dev/null || echo "flatpak run --filesystem=host --command=freecadcmd org.freecad.FreeCAD")
BLENDER  ?= blender

.PHONY: all deps dxf tpu tpu-bumper tpu-aileron tpu-arm tpu-antennas tpu-crossfire verify images-2d images-3d images clean help

all: dxf tpu verify images ## Tout regénérer (DXF, TPU, vérifications, images 2D & 3D)

deps: ## Créer le venv Python (.venv) et installer les dépendances
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r scripts/requirements.txt

dxf: ## Extraire les contours exacts et les STL de référence depuis le dernier DXF
	$(PYTHON) scripts/extract_dxf.py

tpu-bumper: dxf ## Générer le front bumper V4 (STEP + STL)
	$(FREECAD) scripts/build_front_bumper.py

tpu-aileron: dxf ## Générer l'aileron V3 (STEP + STL)
	$(FREECAD) scripts/build_aileron.py

tpu-arm: dxf ## Générer le bumper de bras V2 (STEP + STL)
	$(FREECAD) scripts/build_arm_bumper.py

tpu-antennas: dxf ## Générer le support double antenne TrueRC (STEP + STL)
	$(FREECAD) scripts/build_antennas_truerc.py

tpu-crossfire: dxf ## Générer le support Crossfire Immortal-T dédié (STEP + STL)
	$(FREECAD) scripts/build_crossfire_mount.py

tpu: tpu-bumper tpu-aileron tpu-arm tpu-antennas tpu-crossfire ## Générer tous les TPU dans 02-tpu/

verify: dxf ## Vérifier étanchéité, poids et collisions des TPU
	$(PYTHON) scripts/verify_tpus.py

images-2d: ## Regénérer arno_tutorial.png et comparison_frames_2d.png
	$(PYTHON) scripts/render_2d.py

images-3d: dxf ## Regénérer tpu_kit.png et render_arnostyle_hero.png (Blender Cycles)
	$(BLENDER) --background --python scripts/render_3d.py

images: images-2d images-3d ## Regénérer toutes les images 2D et 3D

clean: ## Supprimer les fichiers intermédiaires (.build/)
	rm -rf .build

help: ## Afficher les cibles disponibles
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'
