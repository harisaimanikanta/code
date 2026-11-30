#!/bin/bash
# Reference study: list videos from 3D cartoon channels, fetch thumbnails (i.ytimg.com) and tile contact sheets to look at.
#   bash study_refs.sh OUTDIR [N_PER_CHANNEL]
OUT=${1:-/tmp/refstudy}; N=${2:-30}; mkdir -p "$OUT/th"; cd "$OUT"
for ch in "@zackdfilms/shorts" "@BlenderStudio/videos" "@TheCGBros/videos" "@CGMeetup/videos" "@Pixar/videos" "@LucastheSpider/videos" "@Oddbods/videos" "@pocoyo/videos"; do
  yt-dlp --flat-playlist --playlist-end $N --print "%(id)s|%(title)s|%(view_count)s" "https://www.youtube.com/$ch" 2>/dev/null
done > all.txt
cut -d'|' -f1 all.txt | xargs -P 8 -I{} sh -c 'curl -s -f -m 20 -o th/{}.jpg https://i.ytimg.com/vi/{}/maxresdefault.jpg || curl -s -f -m 20 -o th/{}.jpg https://i.ytimg.com/vi/{}/hqdefault.jpg'
python3 - <<'PY'
from PIL import Image, ImageDraw
rows = [l.split('|') for l in open('all.txt').read().split('\n') if l]
W, H, cols, rr = 480, 270, 5, 5
for s in range(0, len(rows), cols * rr):
    sh = Image.new('RGB', (W * cols, H * rr))
    for i, r in enumerate(rows[s:s + cols * rr]):
        try: im = Image.open(f'th/{r[0]}.jpg').convert('RGB')
        except Exception: continue
        sh.paste(im.resize((W, H)), ((i % cols) * W, (i // cols) * H)); ImageDraw.Draw(sh).text(((i % cols) * W + 4, (i // cols) * H + 2), str(s + i), fill=(255, 255, 0))
    sh.save(f'sheet_{s // 25:02d}.jpg', quality=85)
PY
ls "$OUT"/sheet_*.jpg
