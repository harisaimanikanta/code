# Cinema kit v7 - sculpted cartoon bodies from signed-distance primitives (smooth unions), meshed with marching cubes.
# Why: skin-modifier tubes read as "figurines" (constant-radius arms, no shoulders/elbows) and the hand mesh started 2 cm
# past the sleeve, so hands looked detached (user feedback, lesson L071). Smooth-union SDFs give soft, continuous,
# animation-studio forms (shoulder caps, elbows, wrists that flow into chunky 4-finger cartoon hands, fingers with webbing)
# while each part stays a separate mesh where parts must slide (sleeve vs torso, leg vs leg).
# Each primitive carries bone weights; vertex weights blend between nearby primitives, so joints bend smoothly.
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

def _n(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)

class Cap:
    """Tapered capsule from a to b (surface radii ra -> rb)."""
    def __init__(s, a, b, ra, rb, bones): s.a, s.b, s.ra, s.rb, s.bones = np.array(a, float), np.array(b, float), ra, rb, bones
    def sd(s, P):
        ba = s.b - s.a; t = np.clip(((P - s.a) @ ba) / (ba @ ba), 0, 1)
        return np.linalg.norm(P - (s.a + t[:, None] * ba), axis=1) - (s.ra + (s.rb - s.ra) * t)
    def box(s): r = max(s.ra, s.rb); return np.minimum(s.a, s.b) - r, np.maximum(s.a, s.b) + r

class Ell:
    """Ellipsoid at c with semi-axes radii along the columns of axes (3x3, orthonormal)."""
    def __init__(s, c, radii, bones, axes=None):
        s.c = np.array(c, float); s.r = np.array(radii, float); s.bones = bones; s.R = np.eye(3) if axes is None else np.array(axes, float)
    def sd(s, P):
        q = (P - s.c) @ s.R; k0 = np.linalg.norm(q / s.r, axis=1); k1 = np.linalg.norm(q / (s.r * s.r), axis=1)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    def box(s): e = np.abs(s.R) @ s.r; return s.c - e, s.c + e

class Cone:
    """Rounded truncated cone (skirts, coat tails): axis a -> b, radii ra -> rb, edge rounding rr."""
    def __init__(s, a, b, ra, rb, bones, rr=0.02): s.a, s.b, s.ra, s.rb, s.bones, s.rr = np.array(a, float), np.array(b, float), ra, rb, bones, rr
    def sd(s, P):
        L = np.linalg.norm(s.b - s.a); u = (s.b - s.a) / L; t = (P - s.a) @ u
        rad = np.linalg.norm(P - s.a - t[:, None] * u, axis=1); r = s.ra + (s.rb - s.ra) * np.clip(t / L, 0, 1)
        qx = rad - (r - s.rr); qy = np.abs(t - L / 2) - (L / 2 - s.rr)
        return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - s.rr
    def box(s): r = max(s.ra, s.rb); return np.minimum(s.a, s.b) - r, np.maximum(s.a, s.b) + r

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    if k <= 0: return np.maximum(a, b)
    h = np.clip(0.5 - 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)

def field(prims, P, k):
    """Smooth union in order; a prim may carry its own blend radius (.k) and may carve (.neg = True -> smooth subtraction)."""
    d = prims[0].sd(P)
    for p in prims[1:]:
        kk = getattr(p, 'k', k)
        d = smax(d, -p.sd(P), kk) if getattr(p, 'neg', False) else smin(d, p.sd(P), kk)
    return d

def K(prim, k=None, neg=False):
    """Tag a primitive with its own blend radius and/or as a carving (subtractive) shape."""
    if k is not None: prim.k = k
    prim.neg = neg; return prim

def build(name, prims, k=0.015, h=0.003, coll=None, mat=None, scale=1.0, sigma=0.012, smooth=2):
    """Mesh the smooth union of prims (rest/armature space, unscaled) and weight it to the prims' bones.
    Returns the Blender object (not yet parented)."""
    from skimage.measure import marching_cubes
    pb = [p for p in prims if not getattr(p, 'neg', False)]
    lo = np.min([p.box()[0] for p in pb], axis=0) - 2 * h - k; hi = np.max([p.box()[1] for p in pb], axis=0) + 2 * h + k
    n = np.ceil((hi - lo) / h).astype(int) + 1
    xs, ys, zs = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    vol = field(prims, G, k).reshape(n)
    V, Fc, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h), gradient_direction='ascent')
    V = V + lo
    # bone weights from distance to each primitive (soft-min style), so a joint blends between its two segments
    prims_w = [p for p in prims if not getattr(p, 'neg', False)]
    D = np.stack([p.sd(V) for p in prims_w], 1); dmin = D.min(1, keepdims=True)
    W = np.exp(-(D - dmin) / sigma)
    bw = {}
    for j, p in enumerate(prims_w):
        items = p.bones.items() if isinstance(p.bones, dict) else [(p.bones, 1.0)]
        for b, f in items: bw[b] = bw.get(b, 0) + W[:, j] * f
    tot = sum(bw.values())
    me = bpy.data.meshes.new(name); me.from_pydata((V * scale).tolist(), [], Fc.tolist()); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    o = bpy.data.objects.new(name, me)
    if coll is not None: coll.objects.link(o)
    for b, w in bw.items():
        w = w / tot; vg = o.vertex_groups.new(name=b)
        idx = np.nonzero(w > 0.02)[0]
        for i in idx: vg.add([int(i)], float(w[i]), 'REPLACE')
    if mat is not None: me.materials.append(mat)
    return o

# ------------------------------------------------------------------ cartoon hand (4 fingers: thumb + 3)
def hand_frame(wr, kn, sd):
    """Local axes at rest: d = wrist->knuckles, w = across the palm (index side negative), nrm = palm normal."""
    d = _n(np.array(kn) - np.array(wr)); w = _n(np.array((0, 1, 0)) - d * d[1]); nrm = np.cross(d, w)
    return d, w, nrm

def finger_specs(wr, kn, sd):
    """(name, base, dir, len1, len2, radius) for the stylized 5-finger hand; shared by the rig (bones) and the mesh.
    v9 (user: hands "still not good" twice): proportions of a feature-animation hand - flat palm, fingers ~0.85 x palm length,
    slightly tapered with small gaps between them (not fused sausages, not a splayed rake), thumb from the thenar pad."""
    sx = 1 if sd == 'L' else -1
    wr, kn = np.array(wr, float), np.array(kn, float); d, w, nrm = hand_frame(wr, kn, sd)
    L = np.linalg.norm(kn - wr) / 0.1          # palm-length scale (rig places knuckles ~0.1 below the wrist)
    palm_side = -sx * nrm
    out = []
    for name, off, fan, ln, r in (('index', -0.0265, -0.045, 0.9, 0.0099), ('middle', -0.0088, -0.01, 0.98, 0.0102),
                                  ('ring', 0.0088, 0.028, 0.93, 0.0097), ('pinky', 0.0262, 0.07, 0.74, 0.0086)):
        base = kn + (d * (0.0 - abs(off) * 0.28) + w * off) * L; dr = _n(d + w * fan + palm_side * 0.04)
        out.append((name, base, dr, 0.045 * ln * L, 0.037 * ln * L, r * L))
    tb = wr + (d * 0.036 - w * 0.03 + palm_side * 0.012) * L
    td = _n(d * 0.8 - w * 0.44 + palm_side * 0.42)
    out.append(('thumb', tb, td, 0.034 * L, 0.028 * L, 0.0128 * L))
    return out

def hand_prims(wr, kn, sd):
    wr, kn = np.array(wr, float), np.array(kn, float); d, w, nrm = hand_frame(wr, kn, sd)
    sx = 1 if sd == 'L' else -1; palm_side = -sx * nrm; back = -palm_side
    L = np.linalg.norm(kn - wr) / 0.1
    hb, fb = 'hand.' + sd, 'forearm.' + sd; ax = np.stack([d, w, nrm], 1)
    P = [Cap(wr - d * 0.055 * L, wr + d * 0.01 * L, 0.02 * L, 0.0215 * L, {fb: 1.0}),
         K(Ell(wr + d * 0.05 * L, (0.05 * L, 0.04 * L, 0.0145 * L), hb, axes=ax), 0.01),                       # flat palm
         K(Ell(wr + d * 0.082 * L, (0.018 * L, 0.04 * L, 0.0138 * L), hb, axes=ax), 0.016),   # knuckle line (square top)
         K(Ell(wr + (d * 0.04 - w * 0.022 + palm_side * 0.007) * L, (0.036 * L, 0.023 * L, 0.016 * L),
               {hb: 0.55, 'thumb1.' + sd: 0.45}, axes=ax), 0.012),                                              # thenar (thumb) pad
         K(Ell(wr + (d * 0.045 + w * 0.026 + palm_side * 0.006) * L, (0.034 * L, 0.014 * L, 0.011 * L), hb, axes=ax), 0.008)]   # heel, pinky side
    for name, base, dr, l1, l2, r in finger_specs(wr, kn, sd):
        b1, b2 = name + '1.' + sd, name + '2.' + sd; j = base + dr * l1; tip = base + dr * (l1 + l2)
        P.append(K(Ell(base + back * r * 0.25, (r * 1.15, r * 1.1, r * 1.05), b1, axes=ax), 0.006))         # knuckle bump into palm
        P.append(K(Cap(base, j, r, r * 0.95, b1), 0.003))
        P.append(K(Ell(j + back * r * 0.08, (r * 0.99, r * 0.99, r * 0.99), {b1: 0.5, b2: 0.5}), 0.004))  # middle joint (no pinch)
        P.append(K(Cap(j, tip, r * 0.95, r * 0.82, b2), 0.003))                                             # tapered, rounded tip
        nw = _n(np.cross(back, dr)); nax = np.stack([dr, nw, back], 1)
        P.append(K(Ell(tip - dr * r * 0.75 + back * r * 0.62, (r * 0.75, r * 0.62, r * 0.16), b2, axes=nax), 0.0015))   # fingernail
    return P


# ------------------------------------------------------------------ sculpted cartoon head (head-local units: chin-level origin, face -Y)
def head_prims(fem=False, age=30, eye_x=0.035, eye_z=0.12, nose=1.0, mouth_w=1.0):
    """Big readable masses first (cranium, face, jaw, cheeks), then features with tight blends: brow ridge, bulb nose with
    bridge and wings, sculpted lips with a carved mouth line, chin. Proportions from the reference study (Pixar,
    Sprite Fright, CGMeetup humans): the nose is the most prominent form, the mouth is wide, the chin is defined."""
    f = 0.93 if fem else 1.0; H = 'head'
    P = [Ell((0, 0.014, 0.148), (0.09 * f, 0.104 * f, 0.103), H),                               # cranium
         K(Ell((0, -0.022, 0.085), (0.074 * f, 0.078, 0.078), H), 0.03),                         # face / jaw mass
         K(Ell((0, -0.05, 0.03), (0.046 * f, 0.042, 0.032), H), 0.025)]                          # jaw / chin block
    for sx in (-1, 1):
        P.append(K(Ell((sx * 0.042 * f, -0.064, 0.088), (0.03, 0.026, 0.026), H), 0.018))      # cheeks (apples)
        P.append(K(Cap((sx * 0.012, -0.088, 0.142), (sx * 0.05 * f, -0.078, 0.145), 0.011, 0.008, H), 0.012))   # brow ridge
    P.append(K(Ell((0, -0.074, 0.02), (0.026, 0.02, 0.018), H), 0.014))                        # chin
    n = nose
    P.append(K(Cap((0, -0.092, 0.128), (0, -0.104 - 0.006 * n, 0.094), 0.0075 * n, 0.0105 * n, H), 0.008))   # nose bridge
    P.append(K(Ell((0, -0.112 - 0.008 * (n - 1), 0.084), (0.0175 * n, 0.016 * n, 0.0155 * n), H), 0.008))   # nose bulb
    for sx in (-1, 1): P.append(K(Ell((sx * 0.0135 * n, -0.1, 0.078), (0.009 * n, 0.009, 0.0075), H), 0.006))   # nostril wings
    mw = mouth_w
    P.append(K(Cap((-0.021 * mw, -0.09, 0.061), (0.021 * mw, -0.09, 0.061), 0.006, 0.006, H), 0.01))    # upper lip
    P.append(K(Cap((-0.018 * mw, -0.087, 0.047), (0.018 * mw, -0.087, 0.047), 0.0068, 0.0068, H), 0.01))  # lower lip
    P.append(K(Cap((-0.024 * mw, -0.0955, 0.0545), (0.024 * mw, -0.0955, 0.0545), 0.0022, 0.0022, H), 0.003, neg=True))   # mouth line
    for sx in (-1, 1):
        P.append(K(Ell((sx * 0.026 * mw, -0.092, 0.054), (0.004, 0.006, 0.006), H), 0.004, neg=True))   # mouth corners
        P.append(K(Ell((sx * eye_x, -0.099, eye_z), (0.02, 0.013, 0.014), H), 0.01, neg=True))            # eye sockets
    return P
