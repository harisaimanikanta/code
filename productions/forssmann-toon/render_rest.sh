#!/bin/bash
# v7 continuation: anchors for the character sets, wait for the running anatomy render, then the other sets, then post.
cd "$(dirname "$0")"
SETS="or ward office corridor xray berlin amphi town nobel cathlab"
for s in $SETS; do echo "== anchors $s $(date +%T)"; python3 film.py --set $s --anchors > logs/anchors_$s.log 2>&1 || echo "ANCHORS FAILED $s"; done
while pgrep -f "film.py --set anatomy --render" > /dev/null; do sleep 30; done
echo "== anatomy done $(date +%T)"
python3 film.py --set anatomy --render --res 720x1280 --samples 20 --step 2 --out frames >> logs/anatomy.log 2>&1   # finishes any gap
for s in $SETS; do
  echo "== $s $(date +%T)"
  python3 film.py --set $s --render --res 720x1280 --samples 20 --step 2 --out frames >> logs/$s.log 2>&1
done
echo "ALL DONE $(date +%T)"
python3 post.py > logs/post.log 2>&1; echo "PIPELINE_EXIT $? $(date +%T)"
