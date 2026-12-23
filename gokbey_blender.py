# GOKBEY - renkli OBJ/GLB, renderlar ve .blend sahnesi
# Once:     python gokbey.py <klasor>        (renksiz_STL ve montaj konumunda _katman olusur)
# Sonra:    blender --background --factory-startup --python gokbey_blender.py -- <klasor>
# 1 Blender birimi = 1 mm.
import bpy, bmesh, math, sys, os, json, shutil
import numpy as np
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
OUT = os.path.abspath(OUT)
STL_DIR = os.path.join(OUT, "renksiz_STL"); LAY = os.path.join(OUT, "_katman")
RENK_DIR = os.path.join(OUT, "renkli_OBJ"); GLB_DIR = os.path.join(OUT, "renkli_GLB")
for _d in (RENK_DIR, GLB_DIR):
    os.makedirs(_d, exist_ok=True)
    for _f in os.listdir(_d):
        if _f.lower().endswith((".obj", ".mtl", ".glb")): os.remove(os.path.join(_d, _f))
PLACE = json.load(open(os.path.join(LAY, "yerlesim.json")))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
    return m
# Kara Kuvvetleri boyasi (30 Nisan 2026): mat koyu zeytin govde, koyu palalar, metal gri gobek
M_BODY = mat("Govde_zeytin", (0.060, 0.070, 0.045), 0.0, 0.7)
M_WHITE = mat("Beyaz", (0.92, 0.93, 0.94), 0.0, 0.35)
M_RED = mat("Kirmizi", (0.80, 0.03, 0.05), 0.0, 0.4)
M_EGZOZ = mat("Egzoz_metal", (0.23, 0.21, 0.18), 0.8, 0.4)
M_GLASS = mat("Cam", (0.012, 0.016, 0.022), 0.35, 0.16)   # parlak koyu cam
M_BLACK = mat("Siyah", (0.02, 0.02, 0.02), 0.2, 0.6)
M_TIRE = mat("Lastik", (0.025, 0.025, 0.025), 0.0, 0.8)
M_ROTOR = mat("Pala_siyah", (0.04, 0.04, 0.045), 0.3, 0.45)
M_GREY = mat("Metal_gri", (0.55, 0.56, 0.58), 0.6, 0.4)
Z0 = PLACE["z0"]
def MZ(z_m): return z_m * 10 + Z0          # gercek z (m) -> model z (mm)
def MX(x_m): return -x_m * 10               # burundan geri (m) -> model x (mm, burun +X)

def load(path, name, m, loc=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(m)
    o.location = loc
    for p in o.data.polygons: p.use_smooth = False
    return o

NAMES = PLACE["names"]
ROTOR, KUCUK, PIM = "3_ana_rotor", "10_kucuk_parcalar", "12_govde_pimleri"
M_NAV_K = mat("Isik_kirmizi", (0.7, 0.02, 0.02), 0.0, 0.15)
M_NAV_Y = mat("Isik_yesil", (0.02, 0.45, 0.12), 0.0, 0.15)
M_SARI = mat("Uyari_sari", (0.42, 0.30, 0.05), 0.0, 0.9)
MATS = {"cam": M_GLASS, "metal": M_EGZOZ, "siyah": M_BLACK, "lastik": M_TIRE,
        "isik_kirmizi": M_NAV_K, "isik_yesil": M_NAV_Y, "tel": mat("Kafes_gri", (0.11, 0.115, 0.12), 0.2, 0.7)}
PARTS = {}
for n in NAMES:
    PARTS[n] = [load(os.path.join(LAY, n + ".stl"), n, {ROTOR: M_ROTOR}.get(n, M_BODY))]
    for renk, m in MATS.items():
        f = os.path.join(LAY, f"{n}__{renk}.stl")
        if os.path.exists(f): PARTS[n].append(load(f, f"{n}_{renk}", m))

# yuz merkezine gore: kuyruk rotoru palalari siyah / gobegi gri
TR_C = Vector((MX(12.95), 0.0, MZ(3.62)))   # kuyruk rotoru merkezi (-Y tarafinda)
for n in NAMES:
    if n in (ROTOR, KUCUK, PIM): continue
    me = PARTS[n][0].data
    for m in (M_ROTOR, M_GREY): me.materials.append(m)
    for p in me.polygons:
        c = p.center
        rr = (Vector((c.x, 0, c.z)) - Vector((TR_C.x, 0, TR_C.z))).length
        if c.y < -2.6 and rr < 13.0 and c.z > MZ(2.65):
            p.material_index = 2 if rr < 2.3 else 1
        elif c.z < MZ(0.44):        # iniş takımı bacakları ve jantlar (gövde karnının altı; karın 0.47 m'de, gövde renginde kalır)
            p.material_index = 2
# pim yuvalarinin ici koyu (montajda gorunmez, parca gorunusunde secilsin)
M_YUVA = mat("Yuva_ici", (0.014, 0.017, 0.011), 0.0, 0.8)
for n in ("1_govde_sol", "2_govde_sag"):
    me = PARTS[n][0].data; me.materials.append(M_YUVA)
    for p in me.polygons:
        c = p.center
        if abs(c.y) < 4.7 and any(abs(c.x - x) < w + 0.6 and abs(c.z - z) < h + 0.6
                                  and (abs(c.y) > 0.35 or abs(p.normal.y) < 0.9) for x, z, w, h in PLACE["pim"]):
            p.material_index = len(me.materials) - 1
# ana rotor: gobek acik gumus, palalar koyu
rotor = PARTS[ROTOR][0]
for m in (mat("Gobek_gumus", (0.62, 0.63, 0.65), 0.6, 0.35), M_SARI): rotor.data.materials.append(m)
# boya sinirlari duzgun ciksin diye ucgenler yaricap cizgisinden bolunur
bm = bmesh.new(); bm.from_mesh(rotor.data)
_cx = MX(5.55)
for R_ in (5.2, 9.8, 63.75):
    d_ = {v: math.hypot(v.co.x - _cx, v.co.y) - R_ for v in bm.verts}
    yeni = []
    for e in [e for e in bm.edges if d_[e.verts[0]] * d_[e.verts[1]] < -1e-6]:
        a_, b_ = e.verts
        yeni.append(bmesh.utils.edge_split(e, a_, d_[a_] / (d_[a_] - d_[b_]))[1])
    bmesh.ops.connect_verts(bm, verts=yeni)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(rotor.data); bm.free()
bb = [Vector(v) for v in rotor.bound_box]
mil = Vector((MX(5.55), 0.0, min(v.z for v in bb)))      # gobek ekseni, rotorun alt yuzu
for p in rotor.data.polygons:
    r_ = math.hypot(p.center.x - mil.x, p.center.y)
    if r_ < 9.8: p.material_index = 1
    elif r_ > 63.75: p.material_index = 2       # pala ucu isareti

# ---------------- kokartlar ve bayrak (yuzeye oturtulan ince cikartmalar) ----------------
FONT = None
for f in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
    if os.path.exists(f): FONT = bpy.data.fonts.load(f); break
dg = bpy.context.evaluated_depsgraph_get()
def bvh(o): return BVHTree.FromObject(o, dg)
GOVDE_BVH = {1: bvh(PARTS["1_govde_sol"][0]), -1: bvh(PARTS["2_govde_sag"][0])}

def flat_solid(me, thick=0.12, remesh=0.04):
    """Duz (z=0) mesh'i 'thick' kalinlikta kati yapar, istenirse yogun voxel aga cevirir."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.z = thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("decal", me); sc.collection.objects.link(o)
    if remesh:
        md = o.modifiers.new("rm", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = remesh; md.adaptivity = 0
        d = bpy.context.evaluated_depsgraph_get()
        m2 = bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear()
        old = o.data; o.data = m2; bpy.data.meshes.remove(old)
    return o

def raw_text(txt):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = txt; cu.size = 1.0
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.05
    if FONT: cu.font = FONT
    t = bpy.data.objects.new("t", cu); sc.collection.objects.link(t)
    d = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(d)); bpy.data.objects.remove(t, do_unlink=True)
    return me

def poly_mesh(pts):
    me = bpy.data.meshes.new("p")
    me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))])
    return me

def circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def star(cx, cy, r, rot=math.pi):     # 5 koseli yildiz, bir ucu 'rot' yonune
    pts = []
    for i in range(10):
        a = rot + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def place(o, side, cx, cz, flip, lift, ray_from, name, m):
    """Yerel (a,b,h) -> govde yuzeyi. a: yazi yonu, b: yukari, h: kalinlik.
    side=+1 sol taraf (+Y), -1 sag taraf. flip: a eksenini -X yonune cevir."""
    me = o.data
    for v in me.vertices:
        a, b, h = v.co
        x = cx + (-a if flip else a); z = cz + b
        # cevredeki 5 noktadan en distaki yuzey: panel cizgisi kanallarina batmasin
        ys = None
        for dx, dz in ((0, 0), (0.45, 0), (-0.45, 0), (0, 0.45), (0, -0.45)):
            hit = GOVDE_BVH[side].ray_cast(Vector((x + dx, side * ray_from, z + dz)), Vector((0, -side, 0)))
            if hit[0] is not None and (ys is None or side * hit[0].y > side * ys):
                ys = hit[0].y
        ys = side * 1.0 if ys is None else ys
        v.co = (x, ys + side * (lift + h), z)
    o.name = name; me.name = name
    me.materials.clear(); me.materials.append(m)
    return o

KALIN_YOL = r"C:\Windows\Fonts\arialbd.ttf"
KALIN = bpy.data.fonts.load(KALIN_YOL) if os.path.exists(KALIN_YOL) else FONT or bpy.data.fonts.load("<builtin>")
def bom_yazisi(boy_mm):
    """Arial Bold satir, merkez (0,0), eni boy_mm; duz mesh."""
    cu = bpy.data.curves.new("y", 'FONT'); cu.body = "TÜRK KARA KUVVETLERİ"; cu.font = KALIN
    cu.size = 1.0; cu.space_character = 1.15; cu.space_word = 1.1
    t = bpy.data.objects.new("y", cu); sc.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t, do_unlink=True)
    xs = [v.co.x for v in me.vertices]; k = boy_mm / (max(xs) - min(xs)); x0 = (max(xs) + min(xs)) / 2
    for v in me.vertices: v.co = ((v.co.x - x0) * k, (v.co.y - 0.358) * k, 0)     # 0.358: buyuk harf ortasi
    return me

for side in (1, -1):
    DECALS = PARTS["1_govde_sol" if side > 0 else "2_govde_sag"]
    sd = "sol" if side > 0 else "sag"
    # kirmizi-beyaz kokart: her yanda bir tane, arka govde ile kuyruk kirisi birlesiminde
    for i, (k, m) in enumerate(((1.0, M_RED), (0.68, M_WHITE), (0.34, M_RED))):
        o = flat_solid(poly_mesh(circle(0, 0, 2.0 * k)), 0.03, 0.06)
        DECALS.append(place(o, side, MX(8.55), MZ(2.02), False, 0.05 + 0.04 * i, 40, f"Kokart_{i}_{sd}", m))
    # kuyruk bomunda yazi: bomun egimini izler, iki yanda da soldan saga okunur
    me = bom_yazisi(27.8)
    egim = 0.0558 * side                      # sol yanda saga dogru yukselir, sag yanda alcalir
    for v in me.vertices: v.co.y += egim * v.co.x
    o = flat_solid(me, 0.03, 0.04)
    DECALS.append(place(o, side, MX(10.51), MZ(2.175), side > 0, 0.05, 40, f"Yazi_{sd}", M_BLACK))
    # burundaki kucuk beyaz isaretler: (x, z) gercek metre, en/boy mm
    for i, (x_m, z_m, en, boy) in enumerate(((0.64, 1.12, 1.6, 0.45), (0.90, 0.98, 0.45, 1.8))):
        o = flat_solid(poly_mesh([(-en / 2, -boy / 2), (en / 2, -boy / 2), (en / 2, boy / 2), (-en / 2, boy / 2)]), 0.03, 0.12)
        DECALS.append(place(o, side, MX(x_m), MZ(z_m), False, 0.05, 40, f"Isaret_{i}_{sd}", M_WHITE))
    # Turk bayragi: dikey kuyrukta, kuyruk rotoru palalarinin arasinda, kenarliksiz (gonder tarafi buruna dogru), en/boy 1.5
    G = 2.6; W = 1.5 * G; fx = MX(12.80) + W / 2; fz = MZ(2.93)   # fx: gonder kenari (on)
    def fl(pts, lift, nm, m, remesh=None):
        o = flat_solid(poly_mesh([(-x, y) for x, y in pts]), 0.03, remesh)
        return place(o, side, fx, fz, False, lift, 2.6, f"Bayrak_{nm}_{sd}", m)
    DECALS.append(fl([(0, -G / 2), (W, -G / 2), (W, G / 2), (0, G / 2)], 0.05, "zemin", M_RED))
    DECALS.append(fl(circle(0.5 * G, 0, 0.25 * G), 0.13, "hilal_dis", M_WHITE))
    DECALS.append(fl(circle(0.5625 * G, 0, 0.20 * G), 0.17, "hilal_ic", M_RED))
    DECALS.append(fl(star(0.92 * G, 0, 0.125 * G), 0.21, "yildiz", M_WHITE))
print("YAZI_BAYRAK_OK")
ALL = [o for objs in PARTS.values() for o in objs]

def export(fname, objs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=os.path.join(RENK_DIR, fname + ".obj"), export_selected_objects=True, export_materials=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB_DIR, fname + ".glb"), export_format='GLB', use_selection=True)

export("0_gokbey_tamami", ALL)
for pn, objs in PARTS.items(): export(pn, objs)
print("OBJ_GLB_OK")

# ---------------- render ----------------
world = bpy.data.worlds.new("W"); sc.world = world; world.color = (0.75, 0.77, 0.80)
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
sh.show_specular_highlight = True; sh.show_shadows = True
sc.render.film_transparent = False
# EEVEE: camlarda ve boyada gercek yansima. Gokyuzu gradyani (yansiyan ufuk) + gunes + dolgu isigi.
try:
    sc.render.engine = 'BLENDER_EEVEE'
    world.use_nodes = True
    nt = world.node_tree; bg = nt.nodes.get("Background")
    grad = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)   # dikey gradyan
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    ramp.color_ramp.elements[0].color = (0.30, 0.32, 0.35, 1)   # alt: koyu zemin
    ramp.color_ramp.elements[1].color = (0.95, 0.97, 1.0, 1)    # ust: acik gok
    bg.inputs["Strength"].default_value = 1.0
    for nm, rot, en in (("Gunes", (math.radians(50), math.radians(10), math.radians(-35)), 3.5),
                        ("Dolgu", (math.radians(65), 0, math.radians(150)), 1.2)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); L.data.energy = en
        L.rotation_euler = rot; sc.collection.objects.link(L)
        L.data.use_shadow = nm == "Gunes"           # zeminde tek golge
    sc.view_settings.view_transform = 'Standard'
except Exception as e:
    print("EEVEE yok, Workbench:", e); sc.render.engine = 'BLENDER_WORKBENCH'
camo = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(camo); sc.camera = camo
camo.data.clip_start, camo.data.clip_end = 0.5, 20000

def shot(fname, loc, target, lens=85, ortho=None, res=(1600, 1000)):
    sc.render.resolution_x, sc.render.resolution_y = res
    camo.location = loc
    camo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: camo.data.type = 'ORTHO'; camo.data.ortho_scale = ortho
    else: camo.data.type = 'PERSP'; camo.data.lens = lens
    sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 100
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

PARTS[ROTOR][0].visible_shadow = False      # pala golgeleri boyayi lekeli gosteriyor
C = (-62.0, 0.0, 24.0)              # modelin ortasi (burun +X, sol taraf +Y)
mt = (mil.x, 0.0, mil.z)
# helikopterin tek basina gorundugu karelerde tekerlek altinda zemin, golgesi dussun
bpy.context.view_layer.update()
TABAN = min((o.matrix_world @ Vector(c)).z for objs in PARTS.values() for o in objs for c in o.bound_box)
bpy.ops.mesh.primitive_plane_add(size=3000, location=(C[0], 0, TABAN - 0.01))
zemin = bpy.context.active_object; zemin.name = "Zemin"
zemin.data.materials.append(mat("Zemin", (0.42, 0.42, 0.40), 0.0, 0.9))
def yakin(*a, **k):             # zeminsiz kare
    zemin.hide_render = True; shot(*a, **k); zemin.hide_render = False
shot("render_34.png", (110, -230, 110), C, lens=50)
shot("render_yan.png", (C[0], -400, C[2] + 46), (C[0], 0, C[2] + 6), ortho=165, res=(1800, 900))
shot("render_kokpit.png", (55, -60, 40), (-12, 0, 18), lens=60, res=(1400, 1000))
yakin("render_kuyruk.png", (-95, -70, 55), (-128, 0, 30), lens=60, res=(1400, 1000))
yakin("render_rotor.png", (mt[0] + 30, -35, mt[2] + 28), (mt[0], 0, mt[2] + 2), lens=60, res=(1400, 1000))
yakin("render_ust.png", (C[0], 0, 400), (C[0], 0, 0), ortho=150, res=(1400, 1400))
yakin("render_yazi.png", (MX(10.1), -108, MZ(2.3)), (MX(10.1), 0, MZ(2.3)), lens=85, res=(1400, 800))   # yazi ve kokart
shot("render_burun.png", (38, -48, 30), (-20, 0, 15), lens=80, res=(1400, 1000))
PARTS[ROTOR][0].hide_render = True
yakin("render_kaporta.png", (MX(4.6) + 20, -75, MZ(5.0)), (MX(5.8), 0, MZ(2.6)), lens=70, res=(1400, 900))
PARTS[ROTOR][0].hide_render = False
yakin("render_alt.png", (C[0], 0, -400), (C[0], 0, 0), ortho=150, res=(1400, 1400))   # alttan (karin)
yakin("render_pencere.png", (MX(4.3), -70, MZ(1.9)), (MX(4.3), 0, MZ(1.9)), lens=85, res=(1400, 900))
yakin("render_egzoz.png", (MX(9.6), -40, MZ(3.6)), (MX(8.0), 0, MZ(2.85)), lens=60, res=(1400, 1000))
def patlat(k):
    for pn, objs in PARTS.items():
        for o in objs:
            o.location = [k * v for v in PLACE["explode"][pn]]
patlat(1.0)
yakin("render_parcalar.png", (170, -330, 230), (-68, 0, 24), lens=50, res=(1800, 1200))
patlat(0.0)
for k in range(4):   # 4 yandan kontrol
    a = math.radians(90 * k)
    shot(f"kontrol_{90*k:03d}.png", (C[0] + 400 * math.cos(a), 400 * math.sin(a), C[2] + 46), (C[0], 0, C[2] + 10),
         ortho=165, res=(1100, 700))

# ---------------- stand (11_stand.stl, tekerler yuvalara oturur) ----------------
_sp, _so = os.path.join(OUT, "stand_pocket.json"), os.path.join(OUT, "stand_olcu.json")
if all(os.path.exists(f) for f in (_sp, _so, os.path.join(STL_DIR, "11_stand.stl"))):
    SP, SO = json.load(open(_sp)), json.load(open(_so))
    stand = load(os.path.join(STL_DIR, "11_stand.stl"), "Stand", mat("Stand_antrasit", (0.035, 0.037, 0.04), 0.0, 0.55))
    stand.data.materials.append(mat("Stand_yazi_beyaz", (0.9, 0.9, 0.88), 0.0, 0.5))
    for p in stand.data.polygons:        # on yuzden disari cikan kabartma
        if min(stand.data.vertices[i].co.y for i in p.vertices) < -(SO["W"] / 2 + 0.2): p.material_index = 1
    export("11_stand", [stand])
    SH = SO["H"] - SP["depth"]
    stand.location = (SP["xc"], 0, -SH)
    zemin.location.z = -SH - 0.01
    shot("render_stand.png", (C[0] + 130, -215, 100), (C[0] + 4, 0, 10), lens=55, res=(1600, 1000))
    shot("render_stand_on.png", (C[0], -300, 12), (C[0], 0, 12), lens=55, res=(1600, 800))
else:
    print("stand atlandi: 11_stand.stl, stand_pocket.json veya stand_olcu.json yok")

# ---------------- montaj kesitleri (her gecme takili, yarim kesit) ----------------
for o in sc.objects:
    if o.type == 'MESH': o.hide_render = True
gecici = []
RENK = {"1_govde_sol": (0.16, 0.22, 0.09), "2_govde_sag": (0.48, 0.56, 0.32), "3_ana_rotor": (0.12, 0.12, 0.13),
        "4_kuyruk_rotoru": (0.12, 0.12, 0.13), "5_stabilizer_sol": (0.55, 0.35, 0.12), "6_stabilizer_sag": (0.80, 0.68, 0.30),
        "7_burun_teker": (0.10, 0.45, 0.15), "8_ana_teker_sol": (0.10, 0.45, 0.15), "9_ana_teker_sag": (0.10, 0.45, 0.15),
        "10_kucuk_parcalar": (0.80, 0.05, 0.05), "12_govde_pimleri": (0.80, 0.68, 0.30)}
KM = {n: mat("Kesit_" + n, c) for n, c in RENK.items()}
for f in sorted(os.listdir(LAY)):
    if f.startswith("montaj"):
        n = f.split("__")[1][:-4]
        gecici.append(load(os.path.join(LAY, f), "kesit_" + f[:-4], KM[n]))
def etiket(txt, x, y, boy):
    o = bpy.data.objects.new("yazi", raw_text(txt)); sc.collection.objects.link(o)
    o.scale = (boy, boy, boy); o.location = (x, y, 1)
    o.data.materials.clear(); o.data.materials.append(M_BLACK); gecici.append(o)
for i, (ad, yer) in enumerate(PLACE["montaj"]):
    etiket(f"{i + 1}. {ad}", yer[0], yer[1] - 16, 2.3)
bpy.data.objects.remove(zemin)
eski_motor = sc.render.engine
sc.render.engine = 'BLENDER_WORKBENCH'
sh.light = 'FLAT'; sh.show_cavity = False; sh.show_shadows = False; sh.show_object_outline = True
sh.background_type = 'VIEWPORT'; sh.background_color = (0.92, 0.92, 0.92)
vt = sc.view_settings.view_transform; sc.view_settings.view_transform = 'Standard'
shot("render_montaj.png", (34, -35, 500), (34, -35, 0), ortho=108, res=(1600, 1600))
for o in gecici: bpy.data.objects.remove(o)
for o in sc.objects:
    if o.type == 'MESH': o.hide_render = False
sc.render.engine = eski_motor; sc.view_settings.view_transform = vt
sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_shadows = True; sh.show_object_outline = False

# ---------------- Blender penceresi ayarlari ----------------
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type != 'VIEW_3D': continue
        for sp in area.spaces:
            if sp.type != 'VIEW_3D': continue
            sp.clip_start, sp.clip_end = 0.5, 20000
            sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'
            sp.shading.show_cavity = True; sp.shading.cavity_type = 'BOTH'
            r3 = sp.region_3d
            r3.view_location = C; r3.view_distance = 300
            r3.view_rotation = Euler((math.radians(70), 0.0, math.radians(25)), 'XYZ').to_quaternion()
            r3.view_perspective = 'PERSP'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "gokbey.blend"), compress=True)
if os.path.exists(os.path.join(OUT, "gokbey.blend1")): os.remove(os.path.join(OUT, "gokbey.blend1"))
shutil.rmtree(LAY, ignore_errors=True)
print("BITTI")
