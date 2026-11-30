#!/bin/bash
# Resumable full render (v7): every set in its own Blender process (lesson L043). First the graphics anchors pass (screen
# positions of heart / tube tip / heads for the explainer labels), then frames on twos at 720x1280, 20 spp + OIDN, no haze.
cd "$(dirname "$0")"; mkdir -p logs
SETS="anatomy or ward office corridor xray berlin amphi town nobel cathlab"
for s in $SETS; do echo "== anchors $s $(date +%T)"; ${BLENDER_PY:-python3} film.py --set $s --anchors > logs/anchors_$s.log 2>&1 || echo "ANCHORS FAILED $s"; done
for s in $SETS; do
  echo "== $s $(date +%T)"
  ${BLENDER_PY:-python3} film.py --set $s --render --res ${RES:-720x1280} --samples ${SAMPLES:-20} --step 2 --out frames >> logs/$s.log 2>&1
done
echo "ALL DONE $(date +%T)"
