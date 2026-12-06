"""Builds the 3D head used by the Head and Portrait headers from the headshot.

The face surface comes from MediaPipe face landmarks found in the photo (real depth), the person mask from MediaPipe's
selfie segmentation. Everything the photo can't see (skull, back of the hair, cap, ears, neck) is modelled as signed
distance shapes fitted to the photo's silhouette. The combined field is meshed with marching cubes, simplified, and
written to assets/head/ together with the textures the shader needs.

Run with a Python that has mediapipe 0.10.21, opencv, numpy<2, scipy, scikit-image, pyfqmr and pillow:
    python tools/head/build_head.py [--preview]
"""
import json, sys, os, math, struct
import numpy as np, cv2
from scipy import ndimage
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "assets", "jack-walker-headshot.webp")
OUT = os.path.join(ROOT, "assets", "head")
TMP = os.environ.get("HEAD_TMP", "/tmp")
PREVIEW = "--preview" in sys.argv
STEP = float(os.environ.get("HEAD_STEP", "0.03" if PREVIEW else "0.02"))

img = cv2.imread(SRC); H, W = img.shape[:2]; rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# ---------- landmarks and person mask ----------
cache = os.path.join(TMP, "head_lm.json")
if os.path.exists(cache):
    D = json.load(open(cache))
else:
    import mediapipe as mp
    with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=1) as fm:
        lm = fm.process(rgb).multi_face_landmarks[0].landmark
    E = set(tuple(sorted(e)) for e in mp.solutions.face_mesh.FACEMESH_TESSELATION)
    adj = {}
    for a, b in E: adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    T = sorted({tuple(sorted((a, b, c))) for a, b in E for c in adj[a] & adj[b]})
    oval = [list(e) for e in mp.solutions.face_mesh.FACEMESH_FACE_OVAL]
    with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0) as ss:
        m = ss.process(rgb).segmentation_mask
    cv2.imwrite(os.path.join(TMP, "head_mask.png"), (np.clip(m, 0, 1) * 255).astype(np.uint8))
    D = {"pts": [[p.x * W, p.y * H, p.z * W] for p in lm], "tris": T, "oval": oval}
    json.dump(D, open(cache, "w"))
LM = np.array(D["pts"]); TRIS = np.array(D["tris"])
MASK = cv2.imread(os.path.join(TMP, "head_mask.png"), 0).astype(np.float32) / 255

# ---------- model space ----------
# X right, Y up, Z toward the camera; 1 unit = half the face width at the ears. The photo is treated as an orthographic
# view straight down -Z, so a point's photo pixel is (cx + X*S, cy - Y*S).
a, b = LM[234], LM[454]
S = float(np.hypot(*(b[:2] - a[:2]))) / 2
cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
z0 = (a[2] + b[2]) / 2
def to_model(p): return np.array([(p[0] - cx) / S, (cy - p[1]) / S, -(p[2] - z0) / S])
LMm = np.array([to_model(p) for p in LM])
def n(v): return v / np.linalg.norm(v)
R = n(LMm[263] - LMm[33]); U = LMm[10] - LMm[152]; U = n(U - R * (U @ R)); F = np.cross(R, U)
mid_ears = (LMm[234] + LMm[454]) / 2
P = dict(  # tunable shape parameters (head frame offsets in units)
    O_up=.28, O_back=.42, skull=(1.0, 1.3, 1.36),
    crown_up=.42, crown_back=.04, crown=(1.16, 1.36, 1.62), band=.26, band_tilt=.06,
    brim_len=1.0, brim_w=1.0, brim_y=.34, brim_tilt=.42, brim_curve=.3, brim_t=.03,
    hair_end=-1.26, hair_front=.78, hair_back=.2, hair_pad=.06,
    neck_r=(.74, .66), neck_x=.16, neck_z=-.3,
)
O = mid_ears + U * P["O_up"] - F * P["O_back"]
print("S", round(S, 1), "cx cy", round(cx), round(cy), "R", R.round(3), "U", U.round(3), "F", F.round(3), "O", O.round(3))

# ---------- the grid ----------
X0, X1, Y0, Y1, Z0, Z1 = -2.1, 2.1, -2.35, 2.25, -2.3, 2.4
xs = np.arange(X0, X1, STEP, dtype=np.float32); ys = np.arange(Y0, Y1, STEP, dtype=np.float32); zs = np.arange(Z0, Z1, STEP, dtype=np.float32)
GX, GY, GZ = np.meshgrid(xs, ys, zs, indexing="ij")
print("grid", GX.shape, GX.size / 1e6, "M")
def hf(px, py, pz):  # world -> head frame
    dx, dy, dz = px - O[0], py - O[1], pz - O[2]
    return dx * R[0] + dy * R[1] + dz * R[2], dx * U[0] + dy * U[1] + dz * U[2], dx * F[0] + dy * F[1] + dz * F[2]
HX, HY, HZ = hf(GX, GY, GZ)

def ell(x, y, z, rx, ry, rz):
    k0 = np.sqrt((x / rx) ** 2 + (y / ry) ** 2 + (z / rz) ** 2); k1 = np.sqrt((x / rx ** 2) ** 2 + (y / ry ** 2) ** 2 + (z / rz ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def capsule(px, py, pz, A, B, r):
    pa = np.stack([px - A[0], py - A[1], pz - A[2]]); ba = np.array(B) - np.array(A)
    h = np.clip((pa[0] * ba[0] + pa[1] * ba[1] + pa[2] * ba[2]) / (ba @ ba), 0, 1)
    return np.sqrt((pa[0] - ba[0] * h) ** 2 + (pa[1] - ba[1] * h) ** 2 + (pa[2] - ba[2] * h) ** 2) - r

# ---------- face heightfield (front surface along Z) from the landmark mesh ----------
FS = 2  # heightfield samples per grid step
fx = np.arange(X0, X1, STEP / FS); fy = np.arange(Y0, Y1, STEP / FS)
ZF = np.full((len(fx), len(fy)), -9.0, np.float32)
for t in TRIS:
    A, B, C = LMm[t]
    mnx, mxx = min(A[0], B[0], C[0]), max(A[0], B[0], C[0]); mny, mxy = min(A[1], B[1], C[1]), max(A[1], B[1], C[1])
    i0, i1 = np.searchsorted(fx, mnx), np.searchsorted(fx, mxx); j0, j1 = np.searchsorted(fy, mny), np.searchsorted(fy, mxy)
    if i1 <= i0 or j1 <= j0: continue
    qx, qy = np.meshgrid(fx[i0:i1], fy[j0:j1], indexing="ij")
    d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
    if abs(d) < 1e-9: continue
    w0 = ((B[1] - C[1]) * (qx - C[0]) + (C[0] - B[0]) * (qy - C[1])) / d
    w1 = ((C[1] - A[1]) * (qx - C[0]) + (A[0] - C[0]) * (qy - C[1])) / d
    w2 = 1 - w0 - w1; ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
    z = w0 * A[2] + w1 * B[2] + w2 * C[2]
    blk = ZF[i0:i1, j0:j1]; ZF[i0:i1, j0:j1] = np.where(ins & (z > blk), z, blk)
inside = ZF > -8
# the face's top rows sit under the cap brim: trim the hull a little at the top so the brow ridge blends into the skull
dist_in = ndimage.distance_transform_edt(inside) * STEP / FS; dist_out = ndimage.distance_transform_edt(~inside) * STEP / FS
DM = np.where(inside, -dist_in, dist_out)  # 2D signed distance to the face outline
_, idx = ndimage.distance_transform_edt(~inside, return_indices=True)
ZFe = ZF[idx[0], idx[1]]; ZFe = ndimage.gaussian_filter(np.where(inside, ZF, ZFe), 1.0)
ZFs = np.where(inside, ndimage.gaussian_filter(ZF * inside, .6) / np.maximum(ndimage.gaussian_filter(inside.astype(np.float32), .6), 1e-3), ZFe)
def samp2(arr, px, py):
    ix = np.clip((px - X0) / (STEP / FS), 0, arr.shape[0] - 1.001); iy = np.clip((py - Y0) / (STEP / FS), 0, arr.shape[1] - 1.001)
    return ndimage.map_coordinates(arr, [ix.ravel(), iy.ravel()], order=1).reshape(px.shape)
zf = samp2(ZFs, GX, GY); dm = samp2(DM, GX, GY)

# ---------- silhouette rows (for the hair) ----------
def mask_rows():
    out = {}
    for y in ys:
        v = int(round(cy - y * S));
        if v < 0 or v >= H: continue
        row = MASK[v] > .22; xsr = np.nonzero(row)[0]
        if len(xsr) < 10: continue
        out[float(y)] = ((xsr[0] - cx) / S, (xsr[-1] - cx) / S)
    return out
ROWS = mask_rows()
yl = np.array(sorted(ROWS)); lo = np.array([ROWS[k][0] for k in yl]); hi = np.array([ROWS[k][1] for k in yl])
lo = ndimage.gaussian_filter1d(lo, 2); hi = ndimage.gaussian_filter1d(hi, 2)

# ---------- components ----------
skull = ell(HX, HY, HZ, *P["skull"])
# skull may not poke through the face: inside the face outline it's cut back behind the face surface
w_in = np.clip(-dm / .12 + .5, 0, 1)
skull = np.maximum(skull, GZ - (zf - .04 + (1 - w_in) * 9))
face = np.maximum.reduce([GZ - zf, (zf - 1.3) - GZ, dm])
skin = smin(skull, face, .06)
# jaw: from the face's jaw line back to the neck
skin = smin(skin, ell(HX, HY + .62, HZ - .18, .82, .55, .86), .12)
ears = np.minimum(ell(HX + .98, HY + .05, HZ + .02, .1, .3, .2), ell(HX - .98, HY + .05, HZ + .02, .1, .3, .2))
skin = smin(skin, ears, .06)
neck_c = np.array([P["neck_x"], 0, P["neck_z"]])
nx_, nz_ = (GX - neck_c[0]) / P["neck_r"][0], (GZ - neck_c[2]) / P["neck_r"][1]
neck = np.maximum((np.sqrt(nx_ ** 2 + nz_ ** 2) - 1) * min(P["neck_r"]), GY + .45)
neck = np.maximum(neck, -(GY + 2.25))
skin = smin(skin, neck, .22)
# hair: under the cap, around the skull, as wide as the photo's silhouette at each height, ending around the jaw
hl = np.interp(GY, yl, lo); hh_ = np.interp(GY, yl, hi)
hc, hw = (hl + hh_) / 2, np.maximum((hh_ - hl) / 2 + P["hair_pad"], .2)
ang = np.arctan2(HX, -HZ)
# depth: the back follows the skull's curve (plus the hair's thickness), tucks in toward the nape, then the ends flip out
hb = P["skull"][1] + .35
ellip = (P["skull"][2] + P["hair_back"]) * np.sqrt(np.clip(1 - (HY / hb) ** 2, .02, 1))
end = P["hair_end"] + .11 * np.sin(ang * 7 + 1) + .06 * np.sin(ang * 13 + 2) + .035 * np.sin(ang * 29) - .08 * np.clip(np.abs(np.sin(ang * 3.1415 / 3.1415)) , 0, 1) * 0
flip = .1 * np.clip(1 - (HY - end) / .22, 0, 1)
hdep = np.maximum(ellip, 1.02) + flip
wob = 1 + .035 * np.sin(HY * 11 + ang * 3) + .02 * np.sin(ang * 17 + HY * 5)   # a little unevenness, so it isn't a shell
hair = (np.sqrt(((GX - hc) / (hw * wob)) ** 2 + (np.minimum(HZ, 0) / (hdep * wob)) ** 2) - 1) * .8
front = P["hair_front"] - .4 * np.clip(-(HY + .05), 0, 1.3) + .05 * np.sin(HY * 9)
hair = smax(hair, HZ - front, .2)                       # the lower hair sits further back, with a rounded front edge
hair = smax(hair, -(HY - end), .18)                      # rounded, uneven ends
hair = np.maximum(hair, np.where(GZ > -.1, -dm - .03, -9))  # never over the face
hair = np.maximum(hair, HY - (P["band"] + .1))   # under the cap
# cap: a crown shell over the head, cut at the band, with a brim and a button
cr = P["crown"]
crown = ell(HX, HY - P["crown_up"], HZ + P["crown_back"], *cr)
crown = np.maximum(crown, -(HY - (P["band"] + P["band_tilt"] * HZ)))
bz = HZ - (cr[2] - P["crown_back"] - .2)                # brim starts at the crown's front
by = HY - (P["brim_y"] + P["brim_tilt"] * bz - P["brim_curve"] * (HX / P["brim_w"]) ** 2)
plate = np.sqrt((HX / P["brim_w"]) ** 2 + (np.maximum(bz, 0) / P["brim_len"]) ** 2) - 1
brim = np.maximum(np.abs(by) - P["brim_t"], plate * .6)
brim = np.maximum(brim, -(bz + .35))
button = np.sqrt(HX ** 2 + (HY - (P["crown_up"] + cr[1] - .02)) ** 2 + (HZ + P["crown_back"]) ** 2) - .075
cap = np.minimum(np.minimum(crown, brim), button)
# glasses arms, from the frames' outer corners back over the ears
def mpt(u, v, z): return np.array([(u - cx) / S, (cy - v) / S, z])
armL = capsule(GX, GY, GZ, mpt(402, 468, .72), mpt(395, 452, -.25), .022)
armR = capsule(GX, GY, GZ, mpt(780, 432, .72), mpt(792, 418, -.25), .022)
frames = np.minimum(armL, armR)
# T-shirt collar
q = np.sqrt(((GX - neck_c[0]) / (P["neck_r"][0] + .02)) ** 2 + ((GZ - neck_c[2]) / (P["neck_r"][1] + .02)) ** 2) - 1
collar = np.sqrt((q * .7) ** 2 + (GY + 1.68) ** 2) - .07

parts = [skin, hair, cap, frames, collar]
sdf = np.minimum.reduce(parts)
mat_names = ["skin", "hair", "cap", "frames", "collar"]
np.save(os.path.join(TMP, "head_sdf.npy"), sdf)

# ---------- preview: what the front view shows, laid over the photo ----------
inside3 = sdf < 0
front = np.where(inside3.any(2), inside3.shape[2] - 1 - np.argmax(inside3[:, :, ::-1], axis=2), -1)
mats = np.argmin(np.stack([p for p in parts]), axis=0)
cols = np.array([[255, 140, 0], [160, 60, 255], [0, 200, 80], [255, 0, 0], [0, 120, 255]], np.float32)
ov = rgb.astype(np.float32).copy()
for i in range(len(xs)):
    for j in range(len(ys)):
        k = front[i, j]
        if k < 0: continue
        u, v = int(cx + xs[i] * S), int(cy - ys[j] * S); s = int(STEP * S / 2) + 1
        if 0 <= u < W and 0 <= v < H: ov[max(0, v - s):v + s, max(0, u - s):u + s] = ov[max(0, v - s):v + s, max(0, u - s):u + s] * .55 + cols[mats[i, j, k]] * .45
cv2.imwrite(os.path.join(TMP, "head_front.png"), cv2.cvtColor(cv2.resize(ov.astype(np.uint8), (W // 2, H // 2)), cv2.COLOR_RGB2BGR))
# side and top silhouettes
side = inside3.any(0).T[::-1]; top = inside3.any(1).T[::-1]
sm = np.argmin(np.stack(parts), axis=0)
# side view: looking from the right (+X), Y up, Z to the right; coloured by the material nearest the viewer
occ = inside3; sidek = np.where(occ.any(0), np.argmax(occ, axis=0), -1)  # first inside voxel from -X... use +X side below
sidek = np.where(occ.any(0), occ.shape[0] - 1 - np.argmax(occ[::-1], axis=0), -1)
simg = np.zeros((occ.shape[1], occ.shape[2], 3), np.uint8) + 255
for j in range(occ.shape[1]):
    for k in range(occ.shape[2]):
        i = sidek[j, k]
        if i >= 0: simg[j, k] = cols[mats[i, j, k]]
cv2.imwrite(os.path.join(TMP, "head_side.png"), cv2.cvtColor(cv2.resize(simg[::-1], None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST), cv2.COLOR_RGB2BGR))
json.dump({"S": S, "cx": cx, "cy": cy, "R": R.tolist(), "U": U.tolist(), "F": F.tolist(), "O": O.tolist(), "grid": [X0, Y0, Z0, STEP], "shape": list(sdf.shape)}, open(os.path.join(TMP, "head_frame.json"), "w"))
print("done")

if PREVIEW: sys.exit(0)

# ---------- mesh ----------
from skimage import measure
import pyfqmr
verts, faces, _, _ = measure.marching_cubes(sdf, 0, spacing=(STEP, STEP, STEP))
verts = verts + np.array([X0, Y0, Z0])
print("marching cubes", len(verts), len(faces))
sim = pyfqmr.Simplify(); sim.setMesh(verts, faces)
sim.simplify_mesh(target_count=int(os.environ.get("HEAD_TRIS", "36000")), aggressiveness=6, preserve_border=True, verbose=0)
verts, faces, _ = sim.getMesh(); verts = verts.astype(np.float32); faces = faces.astype(np.int64)
print("simplified", len(verts), len(faces))
def tri_sample(arr, p):
    q = (p - np.array([X0, Y0, Z0])) / STEP
    return ndimage.map_coordinates(arr, [q[:, 0], q[:, 1], q[:, 2]], order=1, mode="nearest")
# normals from the field's gradient (smooth, independent of the simplified triangles)
gx, gy, gz = np.gradient(sdf, STEP)
N = np.stack([tri_sample(gx, verts), tri_sample(gy, verts), tri_sample(gz, verts)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
# material weights, soft across boundaries: skin, hair, cap, shirt (+ frames as the remainder)
pd = np.stack([tri_sample(p, verts) for p in parts], 1)  # skin hair cap frames collar
dmin = pd.min(1, keepdims=True); wts = np.clip(1 - (pd - dmin) / .035, 0, 1); wts /= wts.sum(1, keepdims=True)
mat = np.stack([wts[:, 0], wts[:, 1], wts[:, 2], wts[:, 4]], 1)
# brim: cap surface in front of the crown
hv = np.stack(hf(verts[:, 0], verts[:, 1], verts[:, 2]), 1)
brimw = np.clip((tri_sample(crown, verts) - tri_sample(brim, verts)) / .04, 0, 1) * wts[:, 2]
# photo visibility: faces the camera, and nothing is in front of it along the photo's line of sight
facing = np.clip((N[:, 2] - .22) / .33, 0, 1) ** 1.3
occ = np.zeros(len(verts), bool)
for t in np.arange(.06, 3.0, .025):
    q = verts + np.array([0, 0, t]); ok = q[:, 2] < Z0 + sdf.shape[2] * STEP - STEP
    occ |= ok & (tri_sample(sdf, q) < -.005)
pv = facing * (~occ)
pv = np.where(occ, 0, pv)
# smooth the visibility a little over the mesh so its edge isn't jagged
adjm = {}
pv2 = pv.copy()
for _ in range(2):
    acc = np.zeros(len(verts)); cnt = np.zeros(len(verts))
    for k in range(3):
        a_, b_ = faces[:, k], faces[:, (k + 1) % 3]
        np.add.at(acc, a_, pv2[b_]); np.add.at(cnt, a_, 1); np.add.at(acc, b_, pv2[a_]); np.add.at(cnt, b_, 1)
    pv2 = .5 * pv2 + .5 * acc / np.maximum(cnt, 1)
pv = np.minimum(pv, pv2 * 1.15)
pv = pv * (1 - np.clip(brimw * 1.5, 0, 1))  # the photo barely sees the brim: it gets cap fabric instead
os.makedirs(OUT, exist_ok=True)
lo3 = verts.min(0); hi3 = verts.max(0); sc = (hi3 - lo3) / 65535
qv = np.round((verts - lo3) / sc).astype(np.uint16)
qn = np.clip(np.round(N * 127), -127, 127).astype(np.int8)
qm = np.round(np.clip(mat, 0, 1) * 255).astype(np.uint8)
# ambient occlusion: how much of the field closes in along the normal (soft contact shadows under the brim, chin, ears)
ao = np.ones(len(verts))
for d_, w_ in zip((.05, .1, .2, .35, .55), (.9, .7, .5, .3, .2)):
    ao -= w_ * np.clip(d_ - tri_sample(sdf, verts + N * d_), 0, None) / d_ * .5
ao = np.clip(ao, .25, 1)
qb = np.round(np.clip(np.stack([pv, brimw, ao, np.zeros_like(pv)], 1), 0, 1) * 255).astype(np.uint8)
assert len(verts) < 65536
with open(os.path.join(OUT, "mesh.bin"), "wb") as fo:
    fo.write(struct.pack("<4sII", b"HEAD", len(verts), len(faces)))
    fo.write(np.array([*lo3, *sc], np.float32).tobytes())
    fo.write(qv.tobytes()); fo.write(np.concatenate([qn, np.zeros((len(qn), 1), np.int8)], 1).tobytes())
    fo.write(qm.tobytes()); fo.write(qb.tobytes()); fo.write(faces.astype(np.uint16).tobytes())
print("mesh.bin", os.path.getsize(os.path.join(OUT, "mesh.bin")) // 1024, "KB")

# ---------- textures ----------
# photo, with the person mask as alpha (the shader ignores sky that shows through the hair)
alpha = cv2.GaussianBlur(np.clip((MASK - .15) / .7, 0, 1), (0, 0), 1.2)
Image.fromarray(np.dstack([rgb, (alpha * 255).astype(np.uint8)])).save(os.path.join(OUT, "photo.webp"), quality=90, method=6)
# which photo pixels show hair / cap, from the model's own front view
fm = np.full((H, W), -1, np.int8)
for i in range(len(xs)):
    for j in range(len(ys)):
        k = front[i, j]
        if k < 0: continue
        u, v = int(cx + xs[i] * S), int(cy - ys[j] * S); s2 = int(STEP * S / 2) + 1
        if 0 <= u < W and 0 <= v < H: fm[max(0, v - s2):v + s2, max(0, u - s2):u + s2] = mats[i, j, k]
lum = rgb.astype(np.float32).mean(2) / 255
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
def quilt(ok, size, patch, n, seed, rot=False):
    rs = np.random.default_rng(seed); ys_, xs_ = np.nonzero(ok)
    out = np.zeros((size, size, 3), np.float32); wsum = np.zeros((size, size, 1), np.float32)
    win = np.outer(np.hanning(patch + 2)[1:-1], np.hanning(patch + 2)[1:-1])[..., None].astype(np.float32)
    good = 0; tries = 0
    while good < n and tries < n * 60:
        tries += 1; i = rs.integers(len(ys_)); y, x = ys_[i] - patch // 2, xs_[i] - patch // 2
        if y < 0 or x < 0 or y + patch > H or x + patch > W: continue
        if ok[y:y + patch, x:x + patch].mean() < .9: continue
        p = rgb[y:y + patch, x:x + patch].astype(np.float32)
        if rs.random() < .5: p = p[:, ::-1]
        oy, ox = rs.integers(size), rs.integers(size)
        for dy in (0, -size):
            for dx in (0, -size):  # wrap, so the texture tiles
                y0_, x0_ = oy + dy, ox + dx; ya, yb, xa, xb = max(0, y0_), min(size, y0_ + patch), max(0, x0_), min(size, x0_ + patch)
                if ya >= yb or xa >= xb: continue
                out[ya:yb, xa:xb] += p[ya - y0_:yb - y0_, xa - x0_:xb - x0_] * win[ya - y0_:yb - y0_, xa - x0_:xb - x0_]
                wsum[ya:yb, xa:xb] += win[ya - y0_:yb - y0_, xa - x0_:xb - x0_]
        good += 1
    res = out / np.maximum(wsum, 1e-3)
    return np.clip(res, 0, 255).astype(np.uint8), good
hair_ok = (fm == 1) & (MASK > .9) & (lum < .42)
hair_tex, ng = quilt(hair_ok, 512, 56, 900, 3); print("hair patches", ng, hair_ok.sum())
Image.fromarray(hair_tex).save(os.path.join(OUT, "hair.webp"), quality=86)
red = (hsv[..., 0] < 12) | (hsv[..., 0] > 165); cap_ok = (fm == 2) & (MASK > .9) & ~(red & (hsv[..., 1] > 70)) & (lum > .2)
cap_ok = ndimage.binary_erosion(cap_ok, iterations=6)
cap_tex, ng = quilt(cap_ok, 256, 40, 400, 5); print("cap patches", ng, cap_ok.sum())
Image.fromarray(cap_tex).save(os.path.join(OUT, "cap.webp"), quality=86)
# skin: patches around the cheek, chin and nose landmarks, both sides (sun and shade), so the median sits between them
sp = np.concatenate([rgb[int(LM[i][1]) - 9:int(LM[i][1]) + 9, int(LM[i][0]) - 9:int(LM[i][0]) + 9].reshape(-1, 3) for i in (205, 425, 50, 280, 199, 4, 151)])
lsp = sp @ np.array([.3, .59, .11]); skin = sp[np.argsort(lsp)[int(len(lsp) * .72)]].astype(np.float32)   # toward the lit side
hair_c = np.median(rgb[hair_ok], axis=0); cap_c = np.median(rgb[cap_ok], axis=0)
# the photo with my head taken out (for the Portrait header). The fill is grown from the background only (never from skin
# or the shirt): the whole person is masked, inpainted at a quarter size from the sky and rock around it, then only the
# part above the collar is swapped in, so the shirt and backpack stay as they were.
collar_v = int(cy - (-1.62) * S)
person = ndimage.binary_dilation(MASK > .06, iterations=10)
# only what the 3D head covers when it faces front is taken out; anything of me it doesn't cover stays in the print
cover = np.zeros((H, W), bool)
for i in range(len(xs)):
    for j in range(len(ys)):
        if front[i, j] < 0 or ys[j] < -1.76: continue
        u, v = int(cx + xs[i] * S), int(cy - ys[j] * S); s2 = int(STEP * S / 2) + 1
        if 0 <= u < W and 0 <= v < H: cover[max(0, v - s2):v + s2, max(0, u - s2):u + s2] = True
head_px = ndimage.binary_erosion(cover & (MASK > .05), iterations=3)   # a little inside the head's edge, which covers it
np.save(os.path.join(TMP, "head_cover.npy"), cover)
# each row is filled with a smooth blend between the background just left and just right of me, then softened
fill = rgb.astype(np.float32).copy(); bgm = ~person
for v in range(H):
    xsr = np.nonzero(person[v])[0]
    if not len(xsr): continue
    xl, xr = xsr[0], xsr[-1]
    lc = np.median(rgb[v, max(0, xl - 70):max(1, xl - 22)].reshape(-1, 3), 0) if xl > 30 else None   # a little way out,
    rc = np.median(rgb[v, min(W - 1, xr + 22):min(W, xr + 70)].reshape(-1, 3), 0) if xr < W - 30 else None  # past stray curls
    if lc is None: lc = rc
    if rc is None: rc = lc
    if lc is None: continue
    t = np.clip((np.arange(W) - xl) / max(1, xr - xl), 0, 1)[:, None]; t = t * t * (3 - 2 * t)
    fill[v, person[v]] = (lc * (1 - t) + rc * t)[person[v]]
fill = cv2.GaussianBlur(fill, (0, 0), sigmaX=8, sigmaY=14)
fill += np.random.default_rng(1).normal(0, 2.2, fill.shape)  # a little grain, like the rest of the photo
k_ = np.clip(cv2.GaussianBlur(head_px.astype(np.float32), (0, 0), 1.5) * 1.3, 0, 1)[..., None]
card = np.clip(rgb * (1 - k_) + fill * k_, 0, 255).astype(np.uint8)
Image.fromarray(card).save(os.path.join(OUT, "card.webp"), quality=84)
meta = {"S": S, "cx": cx, "cy": cy, "W": W, "H": H, "R": R.tolist(), "U": U.tolist(), "F": F.tolist(), "O": O.tolist(),
        "skin": (skin / 255 / .98).clip(0, 1).round(3).tolist(), "hair": (hair_c / 255).round(3).tolist(), "cap": (cap_c / 255).round(3).tolist(),
        "collarY": -1.62, "verts": int(len(verts)), "tris": int(len(faces))}
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print(meta)
