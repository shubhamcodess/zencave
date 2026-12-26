#!/bin/sh
# traces the mouth of the cave from every place along the path, then packs it for the page
cd "$(dirname "$0")" && mkdir -p out && for v in "wide 2048 1285" "tall 1040 1800" "near 1280 1139" "lip 1100 979" "deep 960 854" "inner 840 747"; do python3 scene.py $v 28 dusk || exit 1; done
python3 pack.py wide:2048 tall:1040 near:1280 lip:1100 deep:960 inner:840 && cd ../ui && python3 places.py
