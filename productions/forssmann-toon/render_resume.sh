#!/bin/bash
# Resume after a container restart: film.py skips frames already on disk.
cd "$(dirname "$0")"
for s in xray berlin amphi town nobel cathlab; do
  echo "== $s $(date +%T)"
  python3 film.py --set $s --render --res 720x1280 --samples 20 --step 2 --out frames >> logs/$s.log 2>&1
done
echo "ALL DONE $(date +%T)"
python3 post.py > logs/post.log 2>&1; echo "PIPELINE_EXIT $? $(date +%T)"
