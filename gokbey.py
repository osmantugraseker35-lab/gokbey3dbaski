"""TAI T625 Gokbey - 1:100 detayli basilabilir maket.
Olculer: toplam uzunluk 15.87 m, ana rotor 13.2 m (Wikipedia), gerisi fotograflardan.
Model gercek metre ile kurulur, en sonda x10 (1:100, mm) olceklenir.
X: burundan kuyruga (+X geri), Y: yan (+Y = ucagin sag tarafi, kuyruk rotoru orada), Z: yukari.
Parcalar desteksiz basilir: iki govde yarisi (kesit yuzunde, iki basili pimle birlesir),
iki rotor, iki stabilizor, uc inis takimi, govde pimleri ve cerceveli antenler.
"""
import math
import struct
import numpy as np
from manifold3d import Manifold, CrossSection, Mesh, OpType, JoinType

S = 10.0            # m -> mm (1:100)
SEG = 48
MM = 1 / S          # modelde 1 mm, metre cinsinden

# ------------------------------------------------------------ yardimcilar
def smooth(stations, n):
    """Istasyonlari Catmull-Rom ile x boyunca yumusak ornekle."""
    st = np.array(stations, float)
    out = []
    for i in range(len(st) - 1):
        p0 = st[i - 1] if i else (2 * st[0] - st[1] if st[0, 0] == 0 else st[0])   # burunda egim korunur
        p1 = st[i]; p2 = st[i + 1]; p3 = st[min(i + 2, len(st) - 1)]
        k = max(2, int(n * (p2[0] - p1[0]) / (st[-1, 0] - st[0, 0])))
        for t in np.linspace(0, 1, k, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(st[-1])
    return np.array(out)

def loft(stations, n_ring=72, n_len=140, shrink=0.0):
    """stations: (x, z_alt, z_ust, yari_genislik, ust_ussu, alt_ussu).
    Superelips kesitlerden kapali govde. shrink: her yonden iceri ofset (m)."""
    st = smooth(stations, n_len)
    t = np.linspace(0, 2 * np.pi, n_ring, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    rings = []
    for x, zb, zt, hw, nu, nl in st:
        zb2, zt2, hw2 = zb + shrink, zt - shrink, max(hw - shrink, 1e-4)
        zc, hh = (zb2 + zt2) / 2, max((zt2 - zb2) / 2, 1e-4)
        ex = np.where(s >= 0, 2 / nu, 2 / nl)
        y = hw2 * np.sign(c) * np.abs(c) ** ex
        z = zc + hh * np.sign(s) * np.abs(s) ** ex
        rings.append(np.stack([np.full_like(y, x), y, z], 1))
    V = np.concatenate(rings)
    m, R = len(rings), n_ring
    tris = []
    for i in range(m - 1):
        a = i * R; b = (i + 1) * R
        for j in range(R):
            j2 = (j + 1) % R
            tris += [[a + j, b + j, b + j2], [a + j, b + j2, a + j2]]
    c0 = len(V); c1 = c0 + 1
    V = np.vstack([V, rings[0].mean(0), rings[-1].mean(0)])
    for j in range(R):
        j2 = (j + 1) % R
        tris += [[c0, j, j2], [c1, (m - 1) * R + j2, (m - 1) * R + j]]
    T = np.array(tris, np.uint32)
    mf = Manifold(Mesh(vert_properties=V.astype(np.float32), tri_verts=T))
    if mf.is_empty() or mf.volume() <= 0:
        mf = Manifold(Mesh(vert_properties=V.astype(np.float32), tri_verts=T[:, ::-1].copy()))
    assert mf.volume() > 0, "loft basarisiz"
    return mf

def ell(c, r, seg=SEG):
    return Manifold.sphere(1.0, seg).scale(r).translate(c)

def hull(*p):
    return Manifold.batch_hull(list(p))

def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    return Manifold.cube((hi - lo).tolist()).translate(lo.tolist())

def cyl(p0, p1, r0, r1=None, seg=SEG):
    """p0'dan p1'e silindir/koni."""
    r1 = r0 if r1 is None else r1
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); d /= L
    m = Manifold.cylinder(L, r0, r1, seg)
    # z eksenini d'ye cevir
    ang = np.degrees(np.arccos(np.clip(d[2], -1, 1)))
    ax = np.cross([0, 0, 1], d)
    if np.linalg.norm(ax) < 1e-9:
        if d[2] < 0: m = m.rotate([180, 0, 0])
    else:
        ax /= np.linalg.norm(ax)
        m = m.transform(rot_mat(ax, ang))
    return m.translate(p0.tolist())

def rot_mat(ax, deg):
    a = np.radians(deg); x, y, z = ax; c, s = np.cos(a), np.sin(a); C = 1 - c
    R = np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s],
                  [y*x*C + z*s, c + y*y*C, y*z*C - x*s],
                  [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
    return np.hstack([R, np.zeros((3, 1))]).tolist()

def prism_xz(pts, y0, y1):
    """XZ poligonunu y0..y1 arasinda kalinlastir (pencere/kapi kesici)."""
    pts = np.array(pts, float)
    if CrossSection([pts.tolist()]).area() < 0 or CrossSection([pts.tolist()]).is_empty():
        pts = pts[::-1]
    m = CrossSection([pts.tolist()]).extrude(y1 - y0)       # z = y yonu
    return m.rotate([90, 0, 0]).translate([0, y1, 0]) if True else m

def grown(pts, g):
    """Disbukey profili g kadar buyut (g < 0 kucultur)."""
    cs = CrossSection([pts])
    if cs.area() <= 0: cs = CrossSection([pts[::-1]])
    return [list(map(float, q)) for q in cs.offset(g, JoinType.Miter).to_polygons()[0]]

GAP = 0.13 * MM         # gecmelerde her yanda bosluk
PAH = 0.3 * MM          # uc ve agiz pahi

def rrect(x0, x1, z0, z1, r, n=6):
    """Kose yuvarlatilmis dikdortgen (XZ)."""
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for a in np.linspace(a0, a0 + 90, n):
            pts.append([cx + r * np.cos(np.radians(a)), cz + r * np.sin(np.radians(a))])
    return pts

def rounded(poly, r, grow=0.0):
    """Kose yuvarlatilmis cokgen (XZ); grow > 0 disa dogru buyutur."""
    if CrossSection([poly]).area() <= 0: poly = poly[::-1]
    cs = CrossSection([poly]).offset(-r, JoinType.Round, quality=24).offset(r + grow, JoinType.Round, quality=24)
    return [list(map(float, q)) for q in cs.to_polygons()[0]]

def frame_xz(outer, w):
    """Dikdortgen kapi cizgisi (kanal) icin cerceve poligonlari."""
    x0, x1, z0, z1 = outer
    return [[[x0, z0], [x1, z0], [x1, z0 + w], [x0, z0 + w]],
            [[x0, z1 - w], [x1, z1 - w], [x1, z1], [x0, z1]],
            [[x0, z0], [x0 + w, z0], [x0 + w, z1], [x0, z1]],
            [[x1 - w, z0], [x1, z0], [x1, z1], [x1 - w, z1]]]

# ------------------------------------------------------------ ANA GOVDE
#           x     z_alt  z_ust  yari_gen  ust_us  alt_us
FUS = [
    (0.00,  0.80, 1.24, 0.22, 2.0, 2.0),    # burun: ustu duz, alti yataya yakin kut koni
    (0.25,  0.745, 1.36, 0.35, 2.0, 2.0),
    (0.70,  0.66, 1.57, 0.55, 2.2, 2.4),
    (1.30,  0.56, 1.86, 0.76, 2.3, 2.8),
    (2.00,  0.50, 2.20, 0.92, 2.4, 3.2),   # on cam altinda
    (2.80,  0.48, 2.58, 1.04, 2.6, 3.6),   # on cam ustu
    (3.60,  0.47, 2.70, 1.10, 2.8, 4.0),
    (5.00,  0.47, 2.74, 1.12, 2.8, 4.0),   # kabin
    (6.80,  0.50, 2.74, 1.12, 2.8, 4.0),
    (7.70,  0.72, 2.70, 1.04, 2.7, 3.0),
    (8.50,  1.25, 2.62, 0.80, 2.4, 2.4),   # kuyruk yukselisi
    (9.40,  1.72, 2.55, 0.52, 2.2, 2.2),
    (10.8,  1.98, 2.52, 0.36, 2.1, 2.1),   # kuyruk konisi
    (12.2,  2.12, 2.52, 0.26, 2.0, 2.0),
    (13.05, 2.20, 2.50, 0.18, 2.0, 2.0),
]
fus = loft(FUS)
fus_in = loft(FUS, shrink=0.6 * MM)        # 0.6 mm ic ofset: pencere/cizgi derinligi

# motor / sanziman kaportasi
COWL = [
    (2.70, 2.40, 2.52, 0.30, 2.0, 2.0),
    (3.40, 2.40, 2.98, 0.66, 2.3, 2.0),
    (4.60, 2.40, 3.22, 0.78, 2.5, 2.0),
    (6.40, 2.40, 3.25, 0.80, 2.5, 2.0),
    (7.80, 2.40, 3.05, 0.74, 2.4, 2.0),
    (8.80, 2.40, 2.78, 0.48, 2.2, 2.0),
    (9.40, 2.42, 2.58, 0.20, 2.0, 2.0),
]
cowl = loft(COWL, n_ring=64, n_len=80)

# sponsonlar (ana teker yuvasi) - alt arka yanlar
spons = Manifold()
for sd in (1, -1):
    spons += loft([
        (6.40, 0.62, 0.70, 0.05, 2, 2),        # yassi yan cikinti (ana teker kolu yuvasi)
        (6.75, 0.55, 0.86, 0.40, 3, 3),
        (7.90, 0.55, 0.86, 0.42, 3, 3),
        (8.25, 0.62, 0.81, 0.30, 2.6, 2.6),
        (8.45, 0.70, 0.76, 0.05, 2, 2),
    ], n_ring=40, n_len=40).translate([0, sd * 1.00, 0])

# ------------------------------------------------------------ MOTOR DETAYLARI
def disc(c, d, ra, rb, t=0.01):
    """d yonune dik ince elips disk: ra yatay, rb dikey yari eksen."""
    ang = np.degrees(np.arctan2(d[1], d[0]))
    return Manifold.sphere(1.0, SEG).scale([t, ra, rb]).rotate([0, 0, ang]).translate(list(c))

det = Manifold()
ex_holes = Manifold()
ex_plugs = Manifold()          # egzoz ici siyah (renk katmani)
ex_outer = Manifold()          # egzoz disi metal (renk katmani)
for sd in (1, -1):
    # egzozlar: kaportadan cikan kisa, yuvarlak agizli boru
    p0 = np.array([7.40, sd * 0.52, 2.88]); p1 = np.array([7.98, sd * 0.84, 2.94])
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    det += hull(disc(p0, d, 0.20, 0.20), disc(p1, d, 0.23, 0.23))
    det += hull(disc(p1 - d * 0.07, d, 0.255, 0.255), disc(p1, d, 0.255, 0.255))       # agiz halkasi
    ex_holes += hull(disc(p1 - d * 0.14, d, 0.18, 0.18), disc(p1 + d * 0.05, d, 0.18, 0.18)) \
                + hull(disc(p0 + d * 0.22, d, 0.125, 0.125), disc(p1, d, 0.125, 0.125))
    # ic yuzeyi kaplayan ince siyah astar (renk katmani): oyugun icinde, cidara yapisik
    ex_plugs += (hull(disc(p0 + d * 0.22, d, 0.126, 0.126), disc(p1 - d * 0.14, d, 0.126, 0.126))
                 - hull(disc(p0 + d * 0.26, d, 0.117, 0.117), disc(p1 - d * 0.10, d, 0.117, 0.117)))
    # egzozun dis yuzu metal: 0.08 mm buyuk kabuk (kaportaya gomulu kismi asagida atilir)
    e = 0.008
    ex_outer += (hull(disc(p0, d, 0.20 + e, 0.20 + e), disc(p1, d, 0.23 + e, 0.23 + e))
                 + hull(disc(p1 - d * (0.07 + e), d, 0.255 + e, 0.255 + e), disc(p1 + d * e, d, 0.255 + e, 0.255 + e))) \
                - hull(disc(p0, d, 0.20, 0.20), disc(p1, d, 0.23, 0.23)) \
                - hull(disc(p1 - d * 0.07, d, 0.255, 0.255), disc(p1, d, 0.255, 0.255))

# rotor masti ve swashplate kabartisi
mast_base = cyl([5.55, 0, 3.15], [5.55, 0, 3.42], 0.42, 0.34)
mast = cyl([5.55, 0, 3.40], [5.55, 0, 3.80], 0.16, 0.14)
swash = cyl([5.55, 0, 3.50], [5.55, 0, 3.58], 0.30, 0.30)
for a in (30, 90, 150, 210, 270, 330):          # swashplate kulaklari
    swash += box([0.24, -0.035, 0], [0.38, 0.035, 0.08]).rotate([0, 0, a]).translate([5.55, 0, 3.50])
for sx, sy in ((-0.22, 0.24), (0.22, 0.24), (-0.22, -0.24), (0.22, -0.24)):     # kumanda cubuklari
    swash += cyl([5.55 + sx, sy, 3.30], [5.55 + 0.8 * sx, sy, 3.53], 0.032, 0.032, 12)
pin = cyl([5.55, 0, 3.78], [5.55, 0, 3.78 + 4.2 * MM - PAH], 1.4 * MM) \
      + cyl([5.55, 0, 3.78 + 4.2 * MM - PAH], [5.55, 0, 3.78 + 4.2 * MM], 1.4 * MM, 1.1 * MM)   # rotor pimi

# ------------------------------------------------------------ KUYRUK
# dikey kuyruk: ince, geriye yatik boyun; ust ucunda yuvarlak disli kutusu
FIN = [[12.05, 2.40], [12.80, 3.74], [13.30, 3.76], [13.12, 2.35]]
fin = hull(prism_xz(FIN, -0.9 * MM, 0.9 * MM),
           prism_xz([[12.20, 2.45], [12.82, 3.56], [13.12, 3.58], [13.00, 2.45]], -1.2 * MM, 1.2 * MM))
for y0, y1 in ((0.92 * MM, 0.3), (-0.3, -0.92 * MM)):       # istikamet dumeni cizgisi
    fin -= prism_xz([[12.82, 2.55], [12.86, 2.55], [13.06, 3.40], [13.02, 3.40]], y0, y1)
# ventral (alt) yuzgec + kuyruk kizagi
vfin = prism_xz([[12.55, 2.30], [12.85, 1.85], [13.05, 1.85], [13.05, 2.30]], -0.8 * MM, 0.8 * MM)
# yatay stabilizor: kuyruk ucunda, genis, uclarda geri ok acili dikey plakalar
STAB_Y = 2.20
STAB_Z = -0.035         # kuyrukta yuvanin alt ve ust duvari yeterli kalsin
def stabilizer(sd):
    m = hull(box([12.22, 0, 2.30], [12.88, sd * 0.01, 2.30 + 1.3 * MM]),
             box([12.48, sd * STAB_Y, 2.31], [12.92, sd * (STAB_Y + 0.01), 2.31 + 1.0 * MM]))
    m += hull(box([12.42, sd * STAB_Y, 2.12], [12.86, sd * (STAB_Y + 0.08), 2.13]),
              box([12.66, sd * STAB_Y, 2.78], [12.98, sd * (STAB_Y + 0.08), 2.79]))
    m -= hull(box([12.74, sd * 0.45, 2.398], [12.78, sd * 0.46, 2.5]),
              box([12.80, sd * 2.14, 2.383], [12.84, sd * 2.15, 2.5]))
    return m.translate([0, 0, STAB_Z])
# kuyruk konisi altinda kucuk kizak yuzgeci
vfin += prism_xz([[9.55, 1.95], [9.72, 1.60], [9.84, 1.60], [9.86, 1.98]], -0.8 * MM, 0.8 * MM)
# kuyruk rotoru disli kutusu: dikmenin tepesinde, geriye dogru uzayan yuvarlak govde
TR = np.array([12.95, 0.0, 3.62])
gearbox = hull(ell([12.90, 0.10, 3.62], [0.28, 0.16, 0.22]), ell([12.98, 0.0, 3.66], [0.30, 0.17, 0.23]),
               ell([13.42, 0.0, 3.70], [0.17, 0.11, 0.15]))
# kuyruk rotoru pimi sag yarida; gobek ve palalar tek parca, arka yuzu duz
tr_pin = cyl([12.95, 0.10, 3.62], [12.95, 0.57, 3.62], 1.0 * MM) + cyl([12.95, 0.57, 3.62], [12.95, 0.60, 3.62], 1.0 * MM, 0.7 * MM)
TR_IC = 0.30            # rotorun tablaya basan yuzu (y)
tail_rotor = cyl([12.95, TR_IC, 3.62], [12.95, 0.60, 3.62], 0.22) + ell([12.95, 0.60, 3.62], [0.14, 0.08, 0.14])
TRR = 1.20
TRT = 0.9 * MM
for a in (45, 135, 225, 315):
    blade = hull(box([0.12, 0, -0.10], [0.14, TRT, 0.10]),
                 box([TRR - 0.05, 0, -0.075], [TRR, TRT, 0.075]))
    blade += box([0.0, 0, -0.06], [0.16, TRT, 0.06])      # pala kokunde baglanti cubugu
    tail_rotor += blade.rotate([0, -a, 0]).translate([TR[0], TR_IC, TR[2]])
for a in (0, 90, 180, 270):          # gobek civatalari ve pala kumanda kollari
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    tail_rotor += cyl([12.95 + 0.17 * c, 0.50, 3.62 + 0.17 * s], [12.95 + 0.17 * c, 0.66, 3.62 + 0.17 * s], 0.03, 0.03, 12)
    kol = box([0.0, 0, -0.03], [0.34, TRT, 0.03]) + cyl([0.34, 0, 0], [0.34, 0.20, 0], 0.045, 0.045, 14)
    tail_rotor += kol.rotate([0, -a - 22, 0]).translate([TR[0], TR_IC, TR[2]])
tail_rotor -= cyl([12.95, 0.2, 3.62], [12.95, 0.62, 3.62], 1.0 * MM + GAP) \
              + cyl([12.95, TR_IC - 0.001, 3.62], [12.95, TR_IC + PAH, 3.62], 1.0 * MM + GAP + PAH, 1.0 * MM + GAP)

# ------------------------------------------------------------ INIS TAKIMI
TIRES = []
def wheel(c, r, w):
    TIRES.append((c, r, w))
    tire = cyl([c[0], c[1] - w / 2, c[2]], [c[0], c[1] + w / 2, c[2]], r, r, 40)
    hub_ = cyl([c[0], c[1] - w / 2 - 0.02, c[2]], [c[0], c[1] + w / 2 + 0.02, c[2]], r * 0.45, r * 0.45, 24)
    return tire + hub_

def prism_xy(pts, z0, z1, grow=0.0):
    cs = CrossSection([pts])
    if cs.area() <= 0: cs = CrossSection([pts[::-1]])
    if grow: cs = cs.offset(grow, JoinType.Miter)
    return cs.extrude(z1 - z0).translate([0, 0, z0])

# burun tekeri (cift teker, catal): dik basilir, duz tekerlek altlari tablada
# (gercekteki gibi uzun bacakli: tekerler govdenin 0.15 m daha altinda)
nose_gear = wheel([1.65, 0.13, 0.08], 0.23, 0.14) + wheel([1.65, -0.13, 0.08], 0.23, 0.14)
nose_gear += cyl([1.65, -0.22, 0.08], [1.65, 0.22, 0.08], 0.05, 0.05, 16)    # aks
nose_gear += cyl([1.65, 0, 0.08], [1.80, 0, 0.60], 0.09, 0.09, 24)          # amortisor
nose_gear += box([1.60, -0.07, 0.09], [1.72, 0.07, 0.30])
nose_gear += prism_xz([[1.74, 0.14], [1.93, 0.32], [1.76, 0.40]], -0.035, 0.035)   # makas
for sd in (1, -1):
    nose_gear += cyl([1.65, sd * 0.20, 0.08], [1.65, sd * 0.245, 0.08], 0.055, 0.055, 16)
# govdeye giren kama: dikdortgen, on koseleri pahli; 90 derece donuk ya da ters takilmaz
NOSE_KEY = [[1.68, -0.03], [1.75, -0.10], [2.00, -0.10], [2.00, 0.10], [1.75, 0.10], [1.68, 0.03]]

# ana tekerler: duz ic yuz tablaya, bacak ve destek kolu ayni duzlemde
MG_IN, MG_LEG = 1.02, 1.16

def main_key(sd):
    pts = [[7.02, MG_IN + 0.10], [7.12, MG_IN], [7.32, MG_IN], [7.32, MG_IN + 0.20], [7.02, MG_IN + 0.20]]
    return [[x, sd * y] for x, y in pts]

def main_gear(sd):
    TIRES.append(([7.20, sd * 1.12, 0.15], 0.30, 0.20))
    m = cyl([7.20, sd * MG_IN, 0.15], [7.20, sd * 1.22, 0.15], 0.30, 0.30, 40)
    m += cyl([7.20, sd * MG_IN, 0.15], [7.20, sd * 1.24, 0.15], 0.135, 0.135, 24)
    y0, y1 = sorted((sd * MG_IN, sd * MG_LEG))
    for p0, p1, r in (((7.25, 0.21), (7.12, 0.60), 0.08), ((7.18, 0.25), (6.82, 0.60), 0.065)):
        t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        leg = [[x + r * np.cos(a), z + r * np.sin(a)] for x, z in (p0, p1) for a in t]
        cs = CrossSection.batch_hull([CrossSection([[q for q in leg[:16]]]), CrossSection([[q for q in leg[16:]]])])
        m += prism_xz(cs.to_polygons()[0].tolist(), y0, y1) ^ box([0, -2, -1], [9, 2, 0.55])
    # jant halkasi, gobek kapagi, bijonlar
    face = lambda r, a, b: cyl([7.20, sd * a, 0.15], [7.20, sd * b, 0.15], r, r, 32)
    m -= face(0.22, 1.192, 1.30) - face(0.175, 1.19, 1.31)
    m += face(0.05, 1.23, 1.27)
    for a in range(0, 360, 72):
        c, s = 0.095 * np.cos(np.radians(a)), 0.095 * np.sin(np.radians(a))
        m += cyl([7.20 + c, sd * 1.23, 0.15 + s], [7.20 + c, sd * 1.262, 0.15 + s], 0.024, 0.024, 10)
    return m

# ------------------------------------------------------------ ANTEN / DETAY
small = Manifold()
small += prism_xz([[3.6, 2.70], [3.75, 2.98], [3.85, 2.98], [3.85, 2.70]], -0.8 * MM, 0.8 * MM)  # ust anten
small += prism_xz([[5.2, 0.50], [5.32, 0.25], [5.42, 0.25], [5.48, 0.50]], -0.8 * MM, 0.8 * MM)  # alt anten (teker hizasinin ustunde)

# cerceveye bagli basilan cubuk antenler
ROD_R = 0.5 * MM / np.cos(np.pi / 8)       # sekizgen, 1 mm anahtar agzi
RODS = []

def slab(o, axes, a, b, l0, l1, ch=0.0, kir=None):
    """o'dan u boyunca l0..l1, kesiti a x b olan dil; ch: l0 ucundaki pah; kir: alt arka koseyi y+z=kir'den keser."""
    M = np.column_stack([*axes, o]).tolist()
    part = lambda g, z0: Manifold.cube([a - 2 * g, b - 2 * g, l1 - z0]).translate([g - a / 2, g - b / 2, z0])
    m = hull(part(ch, l0), part(0, l0 + ch)) if ch else part(0, l0)
    if kir is not None: m = m.trim_by_plane([0, 2**-.5, 2**-.5], kir * 2**-.5)
    return m.transform(M)

# geriye yatik cubuk antenler: govdedeki ucu 1.5 x 1 mm yassi dil
for sd in (1, -1):
    base = np.array([2.70, sd * 0.42, 2.50]); u = np.array([0.22, sd * 0.05, 0.45]); u /= np.linalg.norm(u)
    n = np.cross(u, [0, 1, 0]); n /= np.linalg.norm(n)
    axes = (np.cross(n, u), n, u)                     # kalinlik, en, boy
    p0, p1 = base - 0.33 * u, base + 0.50 * u
    stick = Manifold.cylinder(float(np.linalg.norm(p1 - p0)), ROD_R, -1, 8).rotate([0, 0, 22.5]).transform(np.column_stack([*axes, p0]).tolist())
    q0 = p0 - 0.35 * MM * n          # dil geride ve 1.5 mm: onundeki panel cizgisine duvar kalsin
    kir = 0.45 * MM                  # anahtar: alt arka kose kirik, anten ters oturmaz
    RODS.append({"p0": p0, "p1": p1, "u": u, "axes": axes, "L": 0.80, "solid": stick,
                 "tab": slab(q0, axes, 1.0 * MM, 1.5 * MM, 0.0, 0.45, PAH * 0.7, kir),
                 "hole": slab(q0, axes, 1.0 * MM + 2 * GAP, 1.5 * MM + 2 * GAP, -0.4 * MM, 0.70, kir=kir - GAP * 2**.5)})

burun = ell([0.106, 0, 1.02], [0.244] * 3) ^ box([-1, -1, 0], [0.001, 1, 2])   # yuvarlak burun ucu
body = fus + burun + cowl + spons + det + mast_base + mast + swash + pin + fin + vfin + gearbox + small
body = body - ex_holes

# ------------------------------------------------------------ PENCERE / KAPI GIRINTILERI
Y = 2.0
cut = Manifold()        # camlar (renkli ciktilarda koyu cam olarak doldurulur)
# on cam (iki parca, ortada dikme)
# on kenar: ustten gorunuste x = 1.15 + 0.5 y^2 parabolu, govde yuzeyine dusurulup yandan profile cevrilir;
# arka kenar duz iner, iki alt kose genis yaricapla doner
def ust_z(x, y):
    st = smooth(FUS, 140)
    zb, zt, hw, nu = (np.interp(x, st[:, 0], st[:, k]) for k in (1, 2, 3, 4))
    return (zb + zt) / 2 + (zt - zb) / 2 * max(1 - (y / hw) ** nu, 0) ** (1 / nu)

on = [(1.15 + 0.5 * y * y, y) for y in np.linspace(0, 0.9, 40)]
on = [[x, ust_z(x, y)] for x, y in on]
on = [q for q in on if q[1] > 1.34]
WS = [[1.15, 3.00]] + on + [[1.97, 1.30], [2.39, 2.36], [2.39, 3.00]]
ws = prism_xz(rounded(WS, 0.22), -Y, Y) - box([0.9, -0.05, 0], [3.2, 0.05, 3])
cut += ws
# yan pencereler (4 adet, yuvarlak koseli, cercevesiz)
WINDOWS = [(2.58, 3.38), (3.70, 4.48), (4.62, 5.34), (5.48, 6.15)]
WZ0, WZ1, WR = 1.38, 2.32, 0.16
# burun alti cami: tabani duz, arka kenari dik, ustu kemerli, one dogru disbukey iner
CHIN = [[1.96, 0.64]] \
     + [[1.78 + 0.18 * np.cos(a), 0.94 + 0.18 * np.sin(a)] for a in np.linspace(0, np.pi / 2, 10)] \
     + [[1.65 + 0.36 * np.cos(a), 0.50 + 0.62 * np.sin(a)] for a in np.linspace(np.pi / 2, np.pi - np.arcsin(0.14 / 0.62), 16)]
CHIN = rounded(CHIN, 0.04)
for sd_y0, sd_y1 in ((0.05, Y), (-Y, -0.05)):
    # chin cami: burnun altinda, kokpit kapisinin onunde; on kenari asagi dogru one egik
    cut += prism_xz(CHIN, sd_y0, sd_y1)
    # kokpit ustu tepe cami
    cut += prism_xz(rounded([[2.72, 2.40], [3.38, 2.40], [3.18, 2.60], [2.78, 2.56]], 0.05), sd_y0, sd_y1)
    for i, (x0, x1) in enumerate(WINDOWS):
        # en ondeki (kokpit kapisi) pencerenin on kenari gercekteki gibi asagi dogru geriye egik
        poly = [[x0 - 0.06, WZ1], [x1, WZ1], [x1, WZ0], [x0 + 0.22, WZ0]] if i == 0 else [[x0, WZ1], [x1, WZ1], [x1, WZ0], [x0, WZ0]]
        cut += prism_xz(rounded(poly, WR), sd_y0, sd_y1)
# kapi cizgileri (0.35 mm kanal)
lines = Manifold()
W = 0.04
for outer in ((2.45, 3.52, 0.62, 2.62), (3.60, 6.28, 0.62, 2.63)):     # 2.63: kaporta dibinde yaprak kalmasin
    for poly in frame_xz(outer, W):
        lines += prism_xz(poly, -Y, Y)
# surgulu kapi rayi cizgileri ve gerisi panel cizgileri
lines += prism_xz([[3.60, 1.15], [7.60, 1.15], [7.60, 1.15 + W], [3.60, 1.15 + W]], -Y, Y)
lines += prism_xz([[3.60, 2.66], [7.60, 2.66], [7.60, 2.66 + W], [3.60, 2.66 + W]], -Y, Y)
for z0, z1 in ((1.0, 1.76), (2.28, 2.7)):     # aradaki bosluk kokartin yeri
    lines += prism_xz([[8.35, z0], [8.35 + W, z0], [8.35 + W, z1], [8.35, z1]], -Y, Y)
lines += prism_xz([[1.0, 0.5], [1.0 + W, 0.5], [1.0 + W, 1.6], [1.0, 1.6]], -Y, Y)
# cam yuvasi: govde yuzeyinin biraz disindan itibaren temizce oyulur (eski yontemde govde ile cam
# ayni yuzeyi paylasiyordu, pencerelerde testere disleri cikiyordu); cam 0.12 mm iceride
body = body - ((loft(FUS, shrink=-0.2 * MM) - fus_in) ^ (cut + lines))
glass = ((loft(FUS, shrink=0.12 * MM) - fus_in) ^ cut)    # renk katmani
# tepe cami kaportanin altina girince 0.2 mm yaprak birakiyordu: kaporta dolu kalir
tepe = cowl ^ prism_xz([[2.60, 2.30], [3.50, 2.30], [3.50, 2.75], [2.60, 2.75]], -Y, Y)
body += tepe
glass -= tepe
# burun yanlarinda pitot cubugu: 0.6 mm genis, 0.5 mm kabartma (desteksiz)
for sd_y0, sd_y1 in ((0.05, Y), (-Y, -0.05)):
    pitot = prism_xz([[0.92, 1.24], [1.45, 1.24], [1.45, 1.30], [0.92, 1.30]], sd_y0, sd_y1) \
          + prism_xz([[1.36, 1.18], [1.45, 1.18], [1.45, 1.30], [1.36, 1.30]], sd_y0, sd_y1)
    body += (loft(FUS, shrink=-0.5 * MM) - fus_in) ^ pitot

cowl_in = loft(COWL, n_ring=64, n_len=80, shrink=0.5 * MM)
body += cowl_in - ex_holes   # kaporta altinda kalan panel cizgisi bosluklari dolsun (kesit yuzu duz)

# ------------------------------------------------------------ DIS DETAYLAR
# olculer metre (0.1 m = 1 mm): cizgi 0.4 mm genis / 0.28 mm derin, kabartma en az 0.4 mm genis
LW, LD = 0.04, 0.028
fus_g = loft(FUS, shrink=-0.2 * MM) - loft(FUS, shrink=LD)     # cizgi derinligi kabugu
cowl_g = loft(COWL, n_ring=64, n_len=80, shrink=-0.2 * MM) - loft(COWL, n_ring=64, n_len=80, shrink=LD)
fus_b = loft(FUS, shrink=-0.035) - fus_in               # 0.35 mm kabartma kabugu
fus_r = loft(FUS, shrink=-0.022) - fus_in               # percin kabugu
cowl_b = loft(COWL, n_ring=64, n_len=80, shrink=-0.035) - loft(COWL, n_ring=64, n_len=80, shrink=0.5 * MM)
SIDES = ((0.05, Y), (-Y, -0.05))

def union(ms):
    return Manifold.batch_boolean(list(ms), OpType.Add)

def both(pts):
    return prism_xz(pts, -Y, Y)

def rect(x0, x1, z0, z1):
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]

def seg(p, q, w=LW):
    (x0, z0), (x1, z1) = p, q
    d = np.hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / d * w / 2, (x1 - x0) / d * w / 2
    return [[x0 - nx, z0 - nz], [x1 - nx, z1 - nz], [x1 + nx, z1 + nz], [x0 + nx, z0 + nz]]

def outline(x0, x1, z0, z1, r=0.06):
    poly = rect(x0, x1, z0, z1)
    return both(rounded(poly, r)) - both(rounded(poly, r, grow=-LW))

def disc_y(x, z, r, n=20):
    return cyl([x, -Y, z], [x, Y, z], r, r, n)

# kuyruk bomu yazisi ve kokart yalniz renkli dosyalarda; altlarinda percin ve cizgi birakilmaz
yazi_alani = both([[9.05, 1.90], [12.00, 2.07], [12.00, 2.46], [9.05, 2.34]])
kokart_alani = disc_y(8.55, 2.02, 0.24)

# panel cizgileri, servis kapaklari
grooves = [outline(*h) for h in (
    (0.42, 0.86, 0.92, 1.20), (6.55, 7.20, 1.62, 2.20), (6.60, 7.45, 0.95, 1.45),
    (7.55, 8.15, 1.95, 2.45), (8.65, 9.15, 1.92, 2.25), (10.35, 10.85, 2.14, 2.40))]
grooves += [both(seg(*s)) for s in (
    ((2.04, 0.62), (2.02, 1.25)), ((2.02, 1.25), (2.50, 2.38)),        # kokpit kapisi on kenari
    ((9.35, 1.60), (9.35, 2.65)), ((10.15, 1.85), (10.15, 2.65)), ((11.15, 1.95), (11.15, 2.65)),
    ((12.05, 2.05), (12.05, 2.65)), ((8.40, 2.30), (12.05, 2.30)),
    ((0.45, 0.90), (1.00, 0.84)), ((6.30, 1.55), (8.35, 1.55)))]
for x, z, r in ((7.40, 1.76, 0.09), (6.95, 1.075, 0.05), (9.75, 2.16, 0.07)):    # yakit / servis kapagi
    grooves.append(disc_y(x, z, r + LW) - disc_y(x, z, r))
body -= (fus_g ^ union(grooves)) - yazi_alani - kokart_alani

# motor kaportasi: yanda buyuk oval tel kafesli motor hava girisi, panjurlar, kapak cizgileri
INTAKE = rrect(5.70, 6.75, 2.55, 3.14, 0.27)
intake = union(prism_xz(INTAKE, *s) for s in SIDES)
teller = union([both(rect(x, x + LW, 2.4, 3.3)) for x in np.arange(5.85, 6.70, 0.145)]
               + [both(rect(5.65, 6.8, z, z + LW)) for z in (2.665, 2.805, 2.945)])     # 0.4 mm cubuklar
cowl_deep = cowl - loft(COWL, n_ring=64, n_len=80, shrink=0.45 * MM)
body -= cowl_deep ^ (intake - teller)
intake_floor = (loft(COWL, n_ring=64, n_len=80, shrink=0.40 * MM)
                - loft(COWL, n_ring=64, n_len=80, shrink=0.45 * MM)) ^ (intake - teller)
lip = union(prism_xz(rrect(5.65, 6.80, 2.50, 3.19, 0.31), *s) for s in SIDES) - intake
body += cowl_b ^ lip
louvres = union(both(seg((x, 2.74), (x + 0.08, 2.98))) for x in (6.86, 7.00, 7.14))
cowl_lines = union([louvres, outline(4.35, 5.55, 2.78, 3.04),
                    both(seg((3.30, 2.55), (3.30, 3.40))),
                    both(seg((5.55, 2.55), (5.70, 3.40))), both(seg((7.30, 2.55), (7.30, 3.40))),
                    both(seg((8.45, 2.55), (8.45, 3.40)))])
body -= (cowl_g ^ cowl_lines) - kokart_alani

# percin siralari (0.47 mm cap, 1.4 mm ara)
def row(p, q, adim=0.14):
    p, q = np.array(p, float), np.array(q, float)
    n = int(np.linalg.norm(q - p) / adim)
    return [disc_y(*(p + (q - p) * i / n), 0.0235, 10) for i in range(n + 1)]

rivets = []
for p, q in (((3.70, 2.50), (7.45, 2.50)), ((2.62, 0.72), (6.30, 0.72)), ((1.12, 0.78), (1.12, 1.40)),
             ((8.45, 1.45), (8.45, 2.45)), ((9.43, 1.90), (9.43, 2.42)), ((10.23, 2.04), (10.23, 2.42)),
             ((11.23, 2.14), (11.23, 2.42)), ((6.40, 1.64), (6.40, 2.40))):
    rivets += row(p, q)
body += (fus_r ^ union(rivets)) - cut - yazi_alani - kokart_alani

# kulplar, menteseler, surgulu kapi rayi
hw = [rect(3.22, 3.42, 1.24, 1.30), rect(3.72, 3.94, 1.24, 1.30),          # kapi kulplari
      rect(2.06, 2.20, 0.86, 0.93), rect(2.09, 2.23, 1.30, 1.37),          # kokpit kapisi menteseleri
      rect(6.30, 7.55, 1.18, 1.24), rect(7.55, 7.66, 1.15, 1.27)]          # ray ve durdurucu
body += fus_b ^ union(both(r) for r in hw)
cerceve = prism_xz(rounded(CHIN, 0.04, grow=0.045), -Y, Y) - prism_xz(CHIN, -Y, Y)     # burun alti cam cercevesi
body += fus_b ^ (cerceve - box([0.9, -0.05, 0], [3.2, 0.05, 3]))
for x, z in ((7.40, 1.76),):
    body += fus_r ^ disc_y(x, z, 0.05)

# kapi altinda boydan boru basamak: ince ag ile govdeye bagli (desteksiz), uclari govdeye donuk
for sd in (1, -1):
    body += cyl([3.30, sd * 1.04, 0.63], [5.65, sd * 1.04, 0.63], 0.055, 0.055, 20)
    for x in (3.30, 5.65):
        body += ell([x, sd * 1.04, 0.63], [0.055] * 3) + cyl([x, sd * 1.04, 0.63], [x, sd * 0.80, 0.63], 0.055, 0.055, 20)
    body += box([3.30, sd * 0.80, 0.575], [5.65, sd * 1.04, 0.685])      # ag boru kalinliginda: basamak havada baslamaz
    for x in (3.55, 4.45, 5.35):
        body += box([x, sd * 0.80, 0.55], [x + 0.09, sd * 1.02, 0.66])

# kuyruk mili kaportasi (dilimli) ve ara disli kutusu
shaft = cyl([9.20, 0, 2.525], [12.12, 0, 2.505], 0.085, 0.075, 24)
for x in (9.75, 10.35, 10.95, 11.55):
    shaft -= box([x, -0.2, 2.56], [x + LW, 0.2, 2.8])
body += shaft + ell([12.20, 0, 2.53], [0.20, 0.10, 0.11])
# sponson kuyrugunun ic yuzu baskida havada kaliyordu: altina 45 derece ag
for sd in (1, -1):
    body += hull(*(box([x, sd * y, 0.66], [x + 0.01, sd * (y + 0.01), 0.78])
                   for x, y in ((7.54, 0.06), (7.54, 0.70), (8.14, 0.70))))

# antenler (bicak), karin kancasi, seyir ve cakar isiklari
for pts in ([[10.40, 2.55], [10.52, 2.80], [10.62, 2.80], [10.64, 2.55]],
            [[10.60, 2.02], [10.72, 1.80], [10.82, 1.80], [10.84, 2.04]],
            [[4.30, 0.50], [4.40, 0.34], [4.50, 0.34], [4.54, 0.50]]):
    body += prism_xz(pts, -0.4 * MM, 0.4 * MM)
body += ell([5.55, 0, 0.475], [0.16, 0.12, 0.07])                          # yuk kancasi yuvasi
ISIK = {"isik_kirmizi": [((13.10, 0, 3.875), (0.08, 0.06, 0.06)), ((6.10, 0, 0.475), (0.07, 0.07, 0.06)),
                         ((7.45, -1.42, 0.70), (0.09, 0.05, 0.05))],
        "isik_yesil": [((7.45, 1.42, 0.70), (0.09, 0.05, 0.05))]}
for ms in ISIK.values():
    for c, r in ms:
        body += ell(c, r)

# cam silecekleri
# burun tabanindan orta dikme boyunca yukari uzanan iki kol
SILECEK = [(p, q, w) for sd in (1, -1) for p, q, w in (
    ((1.10, sd * 0.13), (1.80, sd * 0.19), 0.045), ((1.10, sd * 0.13), (1.22, sd * 0.14), 0.09))]
sil_plan = union(prism_xy(seg(p, q, w), 1.4, 3.0) for p, q, w in SILECEK)
wiper = (loft(FUS, shrink=-0.025) - fus_in) ^ sil_plan
body += wiper
glass -= wiper


# ---- renk katmanlari (sadece renkli OBJ/GLB/render icin, baskiya girmez)
# siyah: rotor direginin arkasindaki hava giris izgarasi, egzoz ici
black = intake_floor + ex_plugs
kalin = union(prism_xy(seg(p, q, w + 0.012), 1.4, 3.0) for p, q, w in SILECEK)    # silecek boyasi: ust ve yanlar
black += ((loft(FUS, shrink=-0.031) - fus) ^ kalin) - (loft(FUS, shrink=-0.025) ^ sil_plan)
metal = ex_outer - cowl - fus - ex_holes
tel = ((loft(COWL, n_ring=64, n_len=80, shrink=-0.003) - loft(COWL, n_ring=64, n_len=80, shrink=0.03)) ^ teller ^ intake) - ex_holes
# lastikler: 0.05 mm buyuk siyah kaplama
tires = Manifold()
main_gears = {sd: main_gear(sd) for sd in (1, -1)}
for c_, r_, w_ in TIRES:
    y0, y1 = c_[1] - w_ / 2 - 0.005, c_[1] + w_ / 2 + 0.005
    t = cyl([c_[0], y0, c_[2]], [c_[0], y1, c_[2]], r_ + 0.005, r_ + 0.005, 40)
    if c_[0] > 5:   # ana tekerde jant dis yuzde gri kalsin
        sd = np.sign(c_[1])
        t -= cyl([c_[0], sd * 1.18, c_[2]], [c_[0], sd * 1.3, c_[2]], 0.14, 0.14, 24)
    tires += t

# ------------------------------------------------------------ GOVDE PARCALARI
def clean(m):
    """Boolean artigi hacimsiz kirintilari at."""
    p = [q for q in m.decompose() if q.volume() > 1e-7]
    return p[0] if len(p) == 1 else Manifold.batch_boolean(p, OpType.Add)

solid = body
# stabilizor: her kama kendi yuvasinda, aralarinda 1 mm bolme. Onde sol kama (kisa ve yuksek), arkada
# sag kama (uzun ve alcak): biri otekinin yuvasina sigmaz, sol kama 90 derece de donmez. Yuvalar kor,
# bomun iki yanindaki damla bicimli kaporta agza kadar 0.6 mm cidar birakir; takiliyken yalniz birlesme
# cizgisi gorunur. Tek ust koseleri pahli, bas asagi ya da on-arka ters parca kendi yuvasina da girmez.
Z_A, Z_B = 2.30 + STAB_Z, 2.43 + STAB_Z     # stabilizer plakasinin kok yuksekligi
TENON = {-1: (12.19, 12.41, 2.2430, 2.4030, 1.0 * MM, 0.12),     # x0, x1, z0, z1, pah eni, uc
         1: (12.53, 12.80, 2.278, 2.388, 1.2 * MM, 0.12)}
KZ = 0.95 * MM                          # pahin dikey kenari
# kaporta: (x, alt, ust, yan yuz) yuvalarin cevresinde 0.6 mm cidar birakan cekirdek. Onde ve arkada
# bom yuzeyine teget incelir, alt ve ust kenari yuvarlaktir
KAPORTA = [(12.177, 2.1625, 2.4835, 0.260), (12.413, 2.1625, 2.4835, 0.239), (12.823, 2.200, 2.466, 0.202)]
BURUN, KUYRUK = 4.8 * MM, 2.5 * MM      # one ve arkaya incelme boyu
YUVARLAK = 0.5 * MM                     # alt ve ust kenar yuvarlamasi
HALKA = (12.02, 12.08)                  # bomdaki panel oyugu, kaporta altinda doldurulur

def bom_eni(x, z):
    if HALKA[0] < x < HALKA[1]:
        w = (x - HALKA[0]) / (HALKA[1] - HALKA[0])
        return (1 - w) * bom_eni(HALKA[0], z) + w * bom_eni(HALKA[1], z)
    s = body ^ box([x - 0.001, 0, z - 0.001], [x + 0.001, 1, z + 0.001])
    return 0.0 if s.is_empty() else s.bounding_box()[4]

def bom_alti(x):
    s = body ^ box([x - 0.001, 0, 1.5], [x + 0.001, 0.021, 2.4])
    return s.bounding_box()[2]

def kaporta():
    kx, alt, ust, yuz = (np.array(c) for c in zip(*KAPORTA))
    x0, x1 = kx[0] - BURUN, kx[-1] + KUYRUK
    xs = np.unique(np.concatenate([np.linspace(x0, kx[0], 25), np.linspace(kx[0], kx[-1], 17), [kx[1]],
                                   np.linspace(kx[-1], x1, 15), np.linspace(*HALKA, 5)]))
    nz, IC = 61, 0.02
    V = []
    for x in xs:
        t = min(max((kx[0] - x) / BURUN, (x - kx[-1]) / KUYRUK, 0.0), 1.0)
        s = 1 - t * t * (3 - 2 * t)                       # iki ucta egimi sifir
        a, u, f = np.interp(x, kx, alt), np.interp(x, kx, ust), np.interp(x, kx, yuz)
        if x < kx[0]: f = yuz[0] + (kx[0] - x) * 0.089
        om, yari = (a + u) / 2, (u - a) / 2 * (0.6 + 0.4 * s)
        za, zu = max(om - yari - YUVARLAK * s, bom_alti(x) + 0.004), om + yari + YUVARLAK * s + 0.002
        for z in om + (zu - za) / 2 * -np.cos(np.linspace(0, np.pi, nz)) + (za + zu) / 2 - om:
            d = min(max((abs(z - om) - yari) / (YUVARLAK * s + 1e-9), 0.0), 1.0)
            g = math.sqrt(1 - d * d)
            yb = bom_eni(x, z) - 0.002
            V.append((x, max(yb + max(f - yb, 0.0) * g * s, IC + 0.001), z))
    n, m = len(xs), len(V)
    V += [(x, IC, z) for x, _, z in V]
    F = []
    def dortgen(a, b, c, d): F.extend([(a, b, c), (a, c, d)])
    for i in range(n - 1):
        for j in range(nz - 1):
            a, b = i * nz + j, (i + 1) * nz + j
            dortgen(a, a + 1, b + 1, b)                   # dis yuz
            dortgen(m + a, m + b, m + b + 1, m + a + 1)   # ic yuz
        a, b = i * nz, (i + 1) * nz
        dortgen(a, b, m + b, m + a)
        dortgen(a + nz - 1, m + a + nz - 1, m + b + nz - 1, b + nz - 1)
    for j in range(nz - 1):
        a, b = j, (n - 1) * nz + j
        dortgen(a, m + a, m + a + 1, a + 1)
        dortgen(b, b + 1, m + b + 1, m + b)
    k = Manifold(Mesh(vert_properties=np.array(V, np.float32), tri_verts=np.array(F, np.uint32)))
    assert k.status().name == "NoError" and k.volume() > 0, (k.status(), k.volume())
    return k

k = kaporta()
solid += k + k.mirror([0, 1, 0])
stabs, slots = {}, Manifold()
for sd, (x0, x1, z0, z1, kx, uc) in TENON.items():
    profil = [[x0, z0], [x1, z0], [x1, z1], [x0 + kx, z1], [x0, z1 - KZ]]
    kl = math.hypot(kx, KZ)
    yuva = [[x0 - GAP, z0 - GAP], [x1 + GAP, z0 - GAP], [x1 + GAP, z1 + GAP],
            [x0 + kx - GAP * (kl - kx) / KZ, z1 + GAP],
            [x0 - GAP, z1 - KZ + GAP * (kl - KZ) / kx]]     # her yonde 0.13 mm bosluk
    slots += prism_xz(yuva, *sorted((-sd * (uc + GAP), sd * 0.45)))     # kor yuva, kendi yanina acik
    k = hull(prism_xz(grown(profil, -0.2 * MM), *sorted((-sd * uc, sd * 0.30))),
             prism_xz(profil, *sorted((-sd * (uc - PAH), sd * 0.30))))
    k -= k - solid - box([12.0, -0.5, Z_A], [13.0, 0.5, Z_B])     # govde disina plakadan tasmasin
    stabs[sd] = clean((stabilizer(sd) - solid) + k)

# inis takimi kamalari ve yuvalari, uclari pahli
def key(pts, z0, z1):
    return hull(prism_xy(pts, z0, z1 - PAH), prism_xy(grown(pts, -PAH), z0, z1))

sockets = prism_xy(NOSE_KEY, 0.30, 0.88, GAP)
# kamanin arka alti 45 derece: teker dik basilirken desteksiz cikar
nose_part = clean((nose_gear - solid) + key(NOSE_KEY, 0.40, 0.85)
                  - prism_xz([[1.85, 0.39], [2.02, 0.39], [2.02, 0.56]], -0.11, 0.11))
main_parts = {}
for sd in (1, -1):
    k = main_key(sd)
    sockets += prism_xy(k, 0.45, 0.76, GAP) \
             + hull(prism_xy(k, 0.53, 0.55, GAP + PAH), prism_xy(k, 0.57, 0.58, GAP))    # agiz pahi
    main_parts[sd] = clean((main_gears[sd] - solid) + key(k, 0.48, 0.745))

# yari govdeleri hizalayan iki basili pim: (x, z, en, yukseklik, kose pahi); ust on kose kesik
PINS = [(2.60, 1.35, 8 * MM, 5 * MM, 1.5 * MM), (8.60, 2.04, 4 * MM, 3 * MM, 1.0 * MM)]
PIN_D = 4.5 * MM        # her yarida yuva derinligi
def pin_profile(x, z, w, h, c):
    return [[x - w / 2, z - h / 2], [x + w / 2, z - h / 2], [x + w / 2, z + h / 2],
            [x - w / 2 + c, z + h / 2], [x - w / 2, z + h / 2 - c]]

holes, pins = Manifold(), []
for pn in PINS:
    pr = pin_profile(*pn); L = PIN_D - 0.2 * MM
    pins.append(hull(prism_xz(pr, -L + PAH, L - PAH), prism_xz(grown(pr, -PAH), -L, L)))
    holes += prism_xz(grown(pr, GAP), -PIN_D, PIN_D) \
           + hull(prism_xz(grown(pr, GAP + PAH), -0.001, 0.001), prism_xz(grown(pr, GAP), -PAH, PAH))
for r in RODS:
    r["solid"] = (r["solid"] - solid) + (r["tab"] ^ solid)   # govde icinde yalniz dil; yuzeyle ayni hizada biter
for r in RODS:
    holes += r["hole"]

core = solid - slots - sockets - holes
half_sag = clean((core ^ box([-2, 0, -1], [15, 3, 6])) + tr_pin)
half_sol = clean(core ^ box([-2, -3, -1], [15, 0, 6]))

# ------------------------------------------------------------ OLCEK + TABAN
ZMIN = min(c_[2] - r_ for c_, r_, w_ in TIRES) * S
FLAT = 0.5  # tekerlerin altindan 0.5 mm duzluk

def to_print(m):
    """metre -> mm, tabani duzle, burun +X'e baksin."""
    m = m.scale([S, S, S])
    m = (m ^ box([-1e3, -1e3, ZMIN + FLAT], [1e3, 1e3, 1e3])).translate([0, 0, -(ZMIN + FLAT)])
    return m.rotate([0, 0, 180])

# renk katmani kabartidan 0.08 mm buyuk (ayni yuzeyde titresmesin)
isik = {k: to_print(union(ell(c, [a + 0.008 for a in r]) for c, r in v) - fus - fin) for k, v in ISIK.items()}
glass, metal, black, tires = to_print(glass), to_print(metal), to_print(black), to_print(tires)
tel = to_print(tel)
Z0 = -(ZMIN + FLAT)                # gercek z (m) -> model z (mm): z*10 + Z0
MAST_TOP = np.array([-5.55 * S, 0.0, 3.80 * S - ZMIN - FLAT])   # ana rotorun oturdugu nokta (mm)

# ------------------------------------------------------------ ANA ROTOR (duz basilir)
R = 6.6 * S          # 66 mm
rotor = Manifold()
def blade_section(r, chord, th, sweep=0.0):
    # ince airfoil: on kenar kalin, arka kenar ince
    le = ell([r, sweep - chord * 0.25, th / 2], [0.6, chord * 0.25, th / 2], 20)
    te = box([r - 0.3, sweep + chord * 0.70, 0], [r + 0.3, sweep + chord * 0.75, th * 0.35])
    return [le, te]
NB = 5                                   # ana rotor 5 palali
for a in [360 / NB * k for k in range(NB)]:
    secs = []
    for r, ch, th, sw in ((7.0, 5.4, 2.0, 0.0), (20.0, 5.6, 1.7, 0.0), (52.0, 5.6, 1.4, 0.0),
                          (60.0, 5.2, 1.3, 0.4), (64.0, 4.0, 1.2, 1.4), (R - 0.6, 2.2, 1.1, 2.6)):
        secs.append(blade_section(r, ch, th, sw))
    bl = Manifold()
    for s0, s1 in zip(secs[:-1], secs[1:]):
        bl += hull(*(s0 + s1))
    # pala tutucu (grip) + damper
    bl += cyl([4.0, 0, 1.6], [9.5, 0, 1.6], 1.5, 1.2, 24)
    bl += cyl([5.0, 2.2, 1.6], [8.5, 2.6, 1.6], 0.6, 0.6, 16)
    # pala baglanti civatalari, damper uclari, hatve kolu ve cubugu
    for x in (6.0, 8.6):
        bl += cyl([x, 0, 1.6], [x, 0, 3.5], 0.55, 0.55, 14)
    for x, y in ((5.0, 2.2), (8.5, 2.6)):
        bl += cyl([x, y, 0], [x, y, 2.6], 0.75, 0.75, 16)
    bl += box([5.6, -3.0, 0], [6.6, 0, 1.2]) + cyl([6.1, -2.8, 0], [6.1, -2.8, 2.8], 0.55, 0.55, 14) \
          + ell([6.1, -2.8, 2.8], [0.75, 0.75, 0.6], 16)
    # pala kok ve uc isaret cizgileri
    for x in (11.0, 13.0, 59.0):
        bl -= box([x, -5, 1.05 if x > 50 else 1.45], [x + 0.45, 5, 5])
    rotor += bl.rotate([0, 0, a])
hub = cyl([0, 0, 0], [0, 0, 3.2], 5.0, 4.6, 48)
hub += cyl([0, 0, 0.3], [0, 0, 2.9], 8.6, 8.6, NB)            # besgen gobek plakasi: kollar arasi bosluk kalmasin
hub += cyl([0, 0, 3.0], [0, 0, 4.2], 3.4, 3.4, 40)              # gobek flansi
hub += cyl([0, 0, 4.1], [0, 0, 5.4], 2.5, 2.5, 6)                # mil somunu (pim deligi: ustte 0.7, yanda 0.6 mm)
for a in [360 / NB * k for k in range(NB)]:                      # flans civatalari ve kol baglanti kulaklari
    hub += cyl([2.95, 0, 4.1], [2.95, 0, 4.8], 0.45, 0.45, 12).rotate([0, 0, a])
    hub += box([3.0, -0.45, 2.9], [5.0, 0.45, 3.8]).rotate([0, 0, a])      # pala civatasindan (x=6) ayri dursun
for a in [360 / NB * (k + 0.5) for k in range(NB)]:            # elastomerik yatak kabartilari
    hub += cyl([0, 0, 1.6], [5.8, 0, 1.6], 1.1, 1.1, 20).rotate([0, 0, a])
for a in [360 / NB * (k + 0.5) for k in range(NB)]:            # kollar arasi centik: acik mekanizma gorunumu
    hub -= cyl([7.9, 0, -1], [7.9, 0, 5], 1.7, 1.7, 24).rotate([0, 0, a])
rotor = rotor + hub
rotor = rotor - cyl([0, 0, -1], [0, 0, 4.7], 1.55, 1.55, 48) - cyl([0, 0, -0.01], [0, 0, 0.4], 1.9, 1.5, 48)   # kor pim deligi, 4.7 mm (pim 4.2)
rotor = rotor ^ box([-100, -100, 0], [100, 100, 50])           # tabani duz

# ------------------------------------------------------------ STL
def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; t = np.asarray(mesh.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    d = np.zeros(len(t), dtype=[("n", "<f4", 3), ("a", "<f4", 3), ("b", "<f4", 3), ("c", "<f4", 3), ("x", "<u2")])
    d["n"], d["a"], d["b"], d["c"] = n, a, b, c
    with open(path, "wb") as f:
        f.write(b"TAI T625 Gokbey 1:100".ljust(80, b" ")); f.write(struct.pack("<I", len(t))); f.write(d.tobytes())

def merge(m):
    """Zincir birlesimlerde bazen ayri kalan ama ust uste binen kabuklari birlestir."""
    for _ in range(4):
        p = m.decompose()
        if len(p) <= 1:
            break
        m2 = Manifold.batch_boolean(p, OpType.Add)
        if len(m2.decompose()) == len(p):
            break
        m = m2
    p = m.decompose()
    if len(p) > 1:          # boolean kenarlarinda kalan hacimsiz kirintilari at
        m = Manifold.batch_boolean([q for q in p if q.volume() > 0.01], OpType.Add)
    return m

rotor = merge(rotor)

# ------------------------------------------------------------ PARCALAR (montaj konumu, mm)
NAMES = ["1_govde_sol", "2_govde_sag", "3_ana_rotor", "4_kuyruk_rotoru", "5_stabilizer_sol",
         "6_stabilizer_sag", "7_burun_teker", "8_ana_teker_sol", "9_ana_teker_sag", "10_kucuk_parcalar",
         "12_govde_pimleri"]
ASM = {n: to_print(m) for n, m in (
    ("1_govde_sol", half_sol), ("2_govde_sag", half_sag), ("4_kuyruk_rotoru", tail_rotor),
    ("5_stabilizer_sol", stabs[-1]), ("6_stabilizer_sag", stabs[1]), ("7_burun_teker", nose_part),
    ("8_ana_teker_sol", main_parts[-1]), ("9_ana_teker_sag", main_parts[1]))}
ASM["3_ana_rotor"] = rotor.translate(MAST_TOP.tolist())
ASM["10_kucuk_parcalar"] = to_print(Manifold.batch_boolean([r["solid"] for r in RODS], OpType.Add))
ASM["12_govde_pimleri"] = to_print(Manifold.batch_boolean(pins, OpType.Add))

# baski yonleri: yalniz donme (3x3), sonra parca z=0'a oturtulur
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
XM = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]     # X etrafinda -90: -Y yuzu yukari
XP = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]     # X etrafinda +90: +Y yuzu yukari
PRINT = {"1_govde_sol": XP, "2_govde_sag": XM, "3_ana_rotor": I3, "4_kuyruk_rotoru": XM,
         "5_stabilizer_sol": XM, "6_stabilizer_sag": XP, "7_burun_teker": I3,
         "8_ana_teker_sol": XP, "9_ana_teker_sag": XM}

# yazi: 3x5 blok harfler, 0.3 mm girinti
LETTERS = {
    "S": ["XXX", "X..", "XXX", "..X", "XXX"], "O": ["XXX", "X.X", "X.X", "X.X", "XXX"],
    "L": ["X..", "X..", "X..", "X..", "XXX"], "A": ["XXX", "X.X", "XXX", "X.X", "X.X"],
    "G": ["XXX", "X..", "X.X", "X.X", "XXX"],
}
def label(text, cx, cy, h):
    """Tablaya bakan yuze oyulur, alttan bakinca duz okunur (baski cercevesi, mm)."""
    p = h / 5.0
    w = len(text) * 4 * p - p
    bx = []
    for i, ch in enumerate(text):
        for r, row in enumerate(LETTERS[ch]):
            for c, v in enumerate(row):
                if v == "X":
                    u = i * 4 * p + c * p - w / 2
                    x0, y0 = cx - u - p, cy + (4 - r) * p - h / 2
                    bx.append(box([x0, y0, -0.1], [x0 + p, y0 + p, 0.3]))
    return Manifold.batch_boolean(bx, OpType.Add)

# etiket yeri: (yazi, montajdaki x, z, yukseklik)
ETIKET = {"1_govde_sol": ("SOL", -42.0, 18.0, 4.0), "2_govde_sag": ("SAG", -42.0, 18.0, 4.0),
          "8_ana_teker_sol": ("SOL", -72.0, 2.5, 2.0), "9_ana_teker_sag": ("SAG", -72.0, 2.5, 2.0)}

def affine(R, t=(0, 0, 0)):
    return np.hstack([np.array(R, float), np.array(t, float).reshape(3, 1)]).tolist()

def sprue():
    """Antenler yan yana yatik; ic uclarindan yolluga 0.6 mm'lik kesme noktasiyla bagli."""
    parts = [box([-2.5, -4.0, 0], [-1.0, 8.5, 1.0])]
    for i, r in enumerate(RODS):
        y = i * 4.5
        t, n, u = r["axes"]     # anteni yatir: boy +X, en Y, kalinlik Z
        R = np.array([u, n, -t])
        parts.append(r["solid"].transform(affine(R, -R @ r["p0"])).scale([S, S, S]).translate([0, y, 0.5]))
        parts.append(box([-1.1, y - 0.3, 0], [0.1, y + 0.3, 0.6]))
    for y in (-4.0, 7.0):
        parts.append(box([-2.5, y, 0], [8.0, y + 1.5, 1.0]))
    return Manifold.batch_boolean(parts, OpType.Add)

def kenar_kapat(m):
    """STL'de ikiden fazla yuzun bulustugu kenarlari mikron boyunda dolguyla kapat."""
    for tur in range(1, 6):
        me = m.to_mesh()
        # dilimleyici cok yakin koseleri birlestirir (en buyuk koordinatin milyonda biri)
        V = np.asarray(me.vert_properties, np.float32)[:, :3]
        _, ilk, inv = np.unique(np.round(V / (np.abs(V).max() * 1e-6)), axis=0, return_index=True, return_inverse=True)
        U = V[ilk]
        F = inv.ravel()[np.asarray(me.tri_verts)]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        e, c = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
        if not (c != 2).any():
            break
        uc = Manifold.sphere(0.012 * tur, 4)
        m = merge(Manifold.batch_boolean([m] + [hull(*(uc.translate(U[i].tolist()) for i in k)) for k in e[c != 2]], OpType.Add))
    return m

PRN = {}
for n in NAMES:
    if n == "10_kucuk_parcalar":
        m = merge(sprue())
    elif n == "12_govde_pimleri":      # iki pim genis yuzu tablada, yan yana
        a, b = (to_print(q) for q in pins)
        m = a.translate([-a.bounding_box()[0], 0, -a.bounding_box()[2]]) \
            + b.translate([12 - b.bounding_box()[0], 0, -b.bounding_box()[2]])
    else:
        R = PRINT[n]
        m = ASM[n].transform(affine(R))
        z0 = m.bounding_box()[2]
        m = m.translate([0, 0, -z0])
        if n in ETIKET:
            text, x, z, h = ETIKET[n]
            y = ASM[n].bounding_box()[1 if np.array(R)[2, 1] > 0 else 4]   # tablaya basan yuz
            cx, cy, _ = np.array(R) @ np.array([x, y, z])
            m -= label(text, cx, cy, h)
            back = np.array(R).T
            ASM[n] = m.translate([0, 0, z0]).transform(affine(back))
    bb = m.bounding_box()
    PRN[n] = kenar_kapat(clean(m.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])))

# patlatilmis gorunum (mm; model -Y sag taraf)
EXPLODE = {"1_govde_sol": [0, 30, 0], "2_govde_sag": [0, -30, 0], "3_ana_rotor": [0, 0, 62],
           "4_kuyruk_rotoru": [0, -62, 4], "5_stabilizer_sol": [0, 52, -2], "6_stabilizer_sag": [0, -52, -2],
           "7_burun_teker": [6, 0, -28], "8_ana_teker_sol": [0, 34, -24], "9_ana_teker_sag": [0, -34, -24],
           "10_kucuk_parcalar": [22, 0, 26],
           "12_govde_pimleri": [0, 0, -4]}
ESKI = ["1_govde", "2_ana_rotor"]

# montaj kesitleri: (ad, bakis ekseni, kesme duzlemi, bolge alt, bolge ust, parcalar) - gercek metre
_G = ["1_govde_sol", "2_govde_sag"]
MONTAJ = [
    ("Gövde pimi (kabin)", "z", 1.35, (2.0, -0.8, 0.8), (3.2, 0.8, 1.35), _G + ["12_govde_pimleri"]),
    ("Gövde pimi (kuyruk)", "z", 2.04, (8.2, -0.7, 1.6), (9.0, 0.7, 2.04), _G + ["12_govde_pimleri"]),
    ("Ana rotor", "x", 5.55, (5.0, -0.5, 3.3), (5.55, 0.5, 4.4), _G + ["3_ana_rotor"]),
    ("Kuyruk rotoru", "x", 12.95, (12.5, -0.1, 3.25), (12.95, 0.75, 3.99), ["2_govde_sag", "4_kuyruk_rotoru"]),
    ("Stabilizerler", "z", (Z_A + Z_B) / 2, (11.9, -0.6, 1.9), (13.1, 0.6, (Z_A + Z_B) / 2), _G + ["5_stabilizer_sol", "6_stabilizer_sag"]),
    ("Burun tekeri", "y", 0.04, (1.3, 0.04, -0.2), (2.25, 0.5, 1.15), ["2_govde_sag", "7_burun_teker"]),
    ("Ana teker", "y", 1.09, (6.6, 1.09, -0.2), (7.55, 1.5, 1.05), ["2_govde_sag", "9_ana_teker_sag"]),
    ("Anten", "y", 0.415, (2.3, 0.415, 2.05), (3.15, 0.8, 3.1), ["2_govde_sag", "10_kucuk_parcalar"]),
]
BAKIS = {"x": [[0, -1, 0], [0, 0, 1], [-1, 0, 0]], "y": [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], "z": I3}

if __name__ == "__main__":
    import os, sys, json
    OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    STL_DIR = os.path.join(OUT, "renksiz_STL"); LAY = os.path.join(OUT, "_katman")
    for d in (STL_DIR, LAY):
        os.makedirs(d, exist_ok=True)
    for name in NAMES + ESKI:
        f = os.path.join(STL_DIR, f"{name}.stl")
        if os.path.exists(f): os.remove(f)
    for name in NAMES:
        m = PRN[name]; bb = m.bounding_box()
        print(f"{name}: hacim={m.volume():.0f} mm3 parca={len(m.decompose())} "
              f"boyut={[round(bb[i+3]-bb[i],1) for i in range(3)]} zmin={bb[2]:.2f} ucgen={m.num_tri()}")
        write_stl(m, os.path.join(STL_DIR, f"{name}.stl"))
        write_stl(ASM[name], os.path.join(LAY, f"{name}.stl"))
    worst = 0.0
    for i, n1 in enumerate(NAMES):
        for n2 in NAMES[i + 1:]:
            v = (ASM[n1] ^ ASM[n2]).volume()
            worst = max(worst, v)
            if v > 1e-4:
                print(f"cakisma {n1} x {n2}: {v:.4f} mm3")
    print(f"en buyuk ikili cakisma: {worst:.5f} mm3")
    # renk katmanlari ait olduklari parcaya gore ayrilir
    sag = box([-1e3, -1e3, -1e3], [1e3, 0, 1e3]); sol = box([-1e3, 0, -1e3], [1e3, 1e3, 1e3])
    katman = {}
    for renk, m in (("cam", glass), ("metal", metal), ("siyah", black), ("tel", tel),
                    ("isik_kirmizi", isik["isik_kirmizi"]), ("isik_yesil", isik["isik_yesil"])):
        katman[f"1_govde_sol__{renk}"] = m ^ sol
        katman[f"2_govde_sag__{renk}"] = m ^ sag
    on = box([-40, -1e3, -1], [0, 1e3, 40]); arka = box([-1e3, -1e3, -1], [-40, 1e3, 40])
    katman["7_burun_teker__lastik"] = tires ^ on
    katman["8_ana_teker_sol__lastik"] = tires ^ arka ^ sol
    katman["9_ana_teker_sag__lastik"] = tires ^ arka ^ sag
    for name, m in katman.items():
        if not m.is_empty(): write_stl(m, os.path.join(LAY, f"{name}.stl"))
    kesit = []
    for i, (ad, eksen, _, lo, hi, parcalar) in enumerate(MONTAJ):
        kutu = to_print(box(lo, hi))
        R = np.array(BAKIS[eksen], float)
        b = kutu.transform(affine(R)).bounding_box()
        orta = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[5]])
        olcek = 26 / max(b[3] - b[0], b[4] - b[1])
        yer = np.array([(i % 3) * 34.0, -(i // 3) * 34.0, 0])
        for n in parcalar:
            q = ASM[n] ^ kutu
            if q.is_empty(): continue
            q = q.transform(affine(R, -orta)).scale([olcek] * 3).translate(yer.tolist())
            write_stl(q, os.path.join(LAY, f"montaj{i}__{n}.stl"))
        kesit.append([ad, yer.tolist()])
    json.dump({"z0": Z0, "names": NAMES, "explode": EXPLODE, "montaj": kesit,
               "pim": [[-10 * x, 10 * z - ZMIN - FLAT, 5 * w / MM * MM, 5 * h / MM * MM] for x, z, w, h, c in PINS]},
              open(os.path.join(LAY, "yerlesim.json"), "w"))
