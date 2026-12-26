#!/bin/sh
# traces the mouth of the cave from every place along the path, then packs it for the page
cd "$(dirname "$0")" && mkdir -p out && python3 scene.py all 1500 1275 0 dusk && for v in "wide 2880 1807" "wideb 2560 1642" "widec 2560 1667" "tall 1080 1869" "tallb 1040 1840" "tallc 1040 1860"; do python3 scene.py $v 14 dusk || exit 1; done
python3 pack.py wide:2880 wideb:2560 widec:2560 tall:1080 tallb:1040 tallc:1040 && cd ../ui && python3 places.py
