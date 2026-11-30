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

def field(prims, P, k):
    d = prims[0].sd(P)
    for p in prims[1:]: d = smin(d, p.sd(P), k)
    return d

def build(name, prims, k=0.015, h=0.003, coll=None, mat=None, scale=1.0, sigma=0.012, smooth=2):
    """Mesh the smooth union of prims (rest/armature space, unscaled) and weight it to the prims' bones.
    Returns the Blender object (not yet parented)."""
    from skimage.measure import marching_cubes
    lo = np.min([p.box()[0] for p in prims], axis=0) - 2 * h - k; hi = np.max([p.box()[1] for p in prims], axis=0) + 2 * h + k
    n = np.ceil((hi - lo) / h).astype(int) + 1
    xs, ys, zs = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    vol = field(prims, G, k).reshape(n)
    V, Fc, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h), gradient_direction='ascent')
    V = V + lo
    # bone weights from distance to each primitive (soft-min style), so a joint blends between its two segments
    D = np.stack([p.sd(V) for p in prims], 1); dmin = D.min(1, keepdims=True)
    W = np.exp(-(D - dmin) / sigma)
    bw = {}
    for j, p in enumerate(prims):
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
    """(name, base, dir, len1, len2, radius) for the stylized hand; shared by the rig (bones) and the mesh."""
    sx = 1 if sd == 'L' else -1
    wr, kn = np.array(wr, float), np.array(kn, float); d, w, nrm = hand_frame(wr, kn, sd)
    out = []
    for name, off, fan, ln in (('index', -0.0215, -0.13, 0.96), ('middle', 0.0, 0.0, 1.05), ('ring', 0.0215, 0.13, 0.93)):
        base = kn - d * 0.004 + w * off; dr = _n(d + w * fan)
        out.append((name, base, dr, 0.039 * ln, 0.033 * ln, 0.0103))
    tb = wr + d * 0.03 + w * -0.03 + np.array((-sx * 0.008, 0, 0))
    td = _n(np.array((-sx * 0.25, -0.65, -0.72)))
    out.append(('thumb', tb, td, 0.034, 0.03, 0.0118))
    return out

def hand_prims(wr, kn, sd):
    wr, kn = np.array(wr, float), np.array(kn, float); d, w, nrm = hand_frame(wr, kn, sd)
    hb, fb = 'hand.' + sd, 'forearm.' + sd
    P = [Cap(wr - d * 0.055, wr + d * 0.01, 0.0215, 0.0235, {fb: 1.0}),
         Ell(wr + d * 0.047, (0.047, 0.042, 0.0205), hb, axes=np.stack([d, w, nrm], 1)),
         Ell(wr + d * 0.028 + w * -0.024, (0.03, 0.019, 0.019), {hb: 0.7, 'thumb1.' + sd: 0.3}, axes=np.stack([d, w, nrm], 1))]
    for name, base, dr, l1, l2, r in finger_specs(wr, kn, sd):
        P.append(Cap(base, base + dr * l1, r, r * 0.95, name + '1.' + sd))
        P.append(Cap(base + dr * l1, base + dr * (l1 + l2), r * 0.95, r * 0.9, name + '2.' + sd))
    return P
