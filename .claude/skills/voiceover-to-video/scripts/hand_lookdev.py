# Hand look-dev: builds ONLY the SDF hand (sdfbody.hand_prims) at rest and renders back / palm / side / 3-4 views on a neutral
# backdrop, so hand shape can be iterated in seconds.   python scripts/hand_lookdev.py --out DIR [--samples 24]
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'cinema'))
import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import ck; ck.set_fps(24)
from ck import *
import human, sdfbody as B
argv = sys.argv[1:]
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
OUT = arg('--out', '/tmp/handdev'); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; C = sc.collection
setup_render(sc, (600, 600), int(arg('--samples', '24')), mblur=False, noise=0.03)
world(sc, '#6a6f78', 0.6)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except TypeError: pass
human.set_style('toon')
wr, kn = (0.2, 0.0, 0.8), (0.2, 0.0, 0.7)     # left hand hanging down (rest pose)
mat = human.toon_skin('#cc8c68')
o = B.build('hand', B.hand_prims(wr, kn, 'L'), k=0.004, h=0.0009, coll=C, mat=mat, sigma=0.006)
cuff = ck.cyl(C, (0.2, 0.0, 0.83), 0.032, 0.06, ck.m_fabric('#e8e5db', 0.8, 340.0), name='cuff')
area(C, (0.9, -1.0, 1.4), (0.2, 0, 0.75), 1.5, '#fff1e0', 260, 'key')
area(C, (-0.8, -0.6, 0.9), (0.2, 0, 0.75), 1.5, '#cfe0ff', 90, 'fill')
area(C, (0.0, 1.0, 1.2), (0.2, 0, 0.75), 1.0, '#ffffff', 160, 'rim')
c = (0.2, 0.0, 0.74)
views = {'side_back': (0.55, 0.0, 0.74), 'palm': (-0.15, 0.0, 0.74), 'front_edge': (0.2, -0.45, 0.74), 'three_q': (0.45, -0.35, 0.85)}
for n, p in views.items():
    cd = bpy.data.cameras.new(n); cd.lens = 50; cam = bpy.data.objects.new('cam_' + n, cd); C.objects.link(cam)
    cam.location = p; cam.rotation_euler = (Vector(c) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
