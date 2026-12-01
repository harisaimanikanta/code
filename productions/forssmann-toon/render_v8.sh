#!/bin/bash
# v8: re-render every set with characters (new hands, skin, AgX look); keep the anatomy frames; then post (no word captions).
# Resumable: film.py skips frames already on disk, and the v7 frames are moved aside only once.
cd "$(dirname "$0")"
export CINEMA_KIT=/home/user/code/.claude/skills/voiceover-to-video/blender/cinema
if [ ! -f frames/.v8 ]; then
  mkdir -p frames_v7
  python3 - <<'PY'
import json, os, shutil
sb = json.load(open('storyboard.json')); fps = 24
keep = set()
for s in sb['shots']:
    if s['set'] == 'anatomy': keep.update(range(round(s['t0'] * fps), round(s['t1'] * fps) + 1))
for f in os.listdir('frames'):
    if f.endswith('.png') and int(f[:-4]) not in keep: shutil.move('frames/' + f, 'frames_v7/' + f)
PY
  touch frames/.v8
fi
for s in or office ward corridor xray berlin amphi town nobel cathlab anatomy; do
  echo "== $s $(date +%T)"
  python3 film.py --set $s --render --res 720x1280 --samples 20 --step 2 --out frames >> logs/v8_$s.log 2>&1
done
echo "ALL DONE $(date +%T)"
python3 post.py > logs/post.log 2>&1; echo "PIPELINE_EXIT $? $(date +%T)"
