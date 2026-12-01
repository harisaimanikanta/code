#!/bin/bash
# v9: full re-render (new hands + bone roll + wrist lift, AgX look, warmer skin); resumable after a container restart:
# old frames are cleared once (marker frames/.v9), then film.py skips frames already on disk. Post has no word captions.
cd "$(dirname "$0")"
export CINEMA_KIT=/home/user/code/.claude/skills/voiceover-to-video/blender/cinema
if [ ! -f frames/.v9 ]; then rm -rf frames_v7 frames; mkdir -p frames; touch frames/.v9; fi
for s in or office ward corridor xray berlin amphi town nobel cathlab anatomy; do
  echo "== $s $(date +%T)"
  python3 film.py --set $s --render --res 720x1280 --samples 20 --step 2 --out frames >> logs/v9_$s.log 2>&1
done
echo "ALL DONE $(date +%T)"
python3 post.py > logs/post.log 2>&1; echo "PIPELINE_EXIT $? $(date +%T)"
