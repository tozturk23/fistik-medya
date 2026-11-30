"""Fıstık ve Bulut 3D karakterleri + sprite kütüphanesi üretici (bulutta, Cycles CPU).
Kullanım: python karakter.py <fistik|bulut|onizleme> [cikti_klasoru]
Her poz: saydam PNG. Durumlar: nefes (12 kare döngü) x ağız (kapali/yari/acik) x göz (acik/kapali),
artı Fıstık için zıplama (12 kare)."""
import bpy, math, sys, os

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
KIM = ARGS[0] if ARGS else "onizleme"
OUT = ARGS[1] if len(ARGS) > 1 else "/home/claude/blender/sprite"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, rgb, rough=0.55, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    return m

ORANGE = mat("turuncu", (0.95, 0.45, 0.1), sss=0.15)
DARKOR = mat("koyu_turuncu", (0.75, 0.3, 0.05))
CREAM  = mat("krem", (1.0, 0.88, 0.7), sss=0.15)
GREEN  = mat("yesil", (0.12, 0.62, 0.25))
WHITE  = mat("beyaz", (1, 1, 1), 0.25)
BLACK  = mat("siyah", (0.02, 0.02, 0.03), 0.15)
PINK   = mat("pembe", (0.95, 0.45, 0.55))
MOUTH  = mat("agiz", (0.35, 0.05, 0.08))
CLOUD  = mat("bulut", (0.96, 0.98, 1.0), 0.85, sss=0.3)

def attach(o, parent):
    bpy.context.view_layer.update()
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()

def obj_sph(name, loc, scale, m, parent, seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); attach(o, parent)
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    bpy.ops.object.empty_add(location=loc); e = bpy.context.object; e.name = name
    if parent: attach(e, parent)
    return e

def eye(prefix, x, y, z, s, parent):
    """göz: beyaz + bebek + parıltı + göz kapağı (kapali için ölçeklenir)."""
    obj_sph(prefix + "_ak", (x, y, z), (0.11 * s, 0.07 * s, 0.13 * s), WHITE, parent)
    obj_sph(prefix + "_bebek", (x, y - 0.05 * s, z - 0.01 * s), (0.065 * s, 0.035 * s, 0.08 * s), BLACK, parent)
    obj_sph(prefix + "_parilti", (x + 0.025 * s, y - 0.085 * s, z + 0.035 * s), (0.018 * s,) * 3, WHITE, parent)
    lid = obj_sph(prefix + "_kapak", (x, y - 0.01 * s, z), (0.118 * s, 0.078 * s, 0.138 * s), parent.get("kapak_mat") and bpy.data.materials[parent["kapak_mat"]] or ORANGE, parent)
    lid.hide_render = True
    return lid

def mouth(prefix, x, y, z, s, parent):
    """ağız: koyu iç (açıklık ölçekle) + gülümseme çizgisi."""
    ic = obj_sph(prefix + "_agiz", (x, y, z), (0.09 * s, 0.03 * s, 0.015 * s), MOUTH, parent)
    dil = obj_sph(prefix + "_dil", (x, y - 0.005 * s, z - 0.02 * s), (0.05 * s, 0.02 * s, 0.01 * s), PINK, parent)
    return ic, dil

def build_fistik():
    root = empty("Fistik"); root["kapak_mat"] = "turuncu"
    govde = empty("govde_kok", (0, 0, 0), root)
    obj_sph("govde", (0, 0, 0.55), (0.42, 0.37, 0.5), ORANGE, govde)
    obj_sph("karin", (0, -0.24, 0.5), (0.27, 0.16, 0.35), CREAM, govde)
    for s in (-1, 1):  # ayaklar
        obj_sph("ayak", (0.2 * s, -0.12, 0.07), (0.15, 0.22, 0.08), DARKOR, root)
    kol = {}
    for s in (-1, 1):  # kollar (omuzdan döner)
        k = empty(f"kol_{s}", (0.36 * s, -0.05, 0.82), govde)
        obj_sph("kol", (0.36 * s + 0.08 * s, -0.08, 0.6), (0.08, 0.08, 0.2), ORANGE, k)
        obj_sph("el", (0.36 * s + 0.12 * s, -0.12, 0.42), (0.08, 0.08, 0.07), CREAM, k)
        kol[s] = k
    bas = empty("bas_kok", (0, 0, 1.0), govde)
    obj_sph("bas", (0, 0, 1.28), (0.4, 0.37, 0.36), ORANGE, bas)
    obj_sph("yanak", (0, -0.25, 1.16), (0.26, 0.14, 0.16), CREAM, bas)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.12, depth=0.3, location=(0.22 * s, 0, 1.64))
        k = bpy.context.object; k.rotation_euler = (0, 0.35 * s, 0); k.data.materials.append(ORANGE); attach(k, bas)
        bpy.ops.object.shade_smooth()
        obj_sph("ic_kulak", (0.21 * s, -0.04, 1.62), (0.05, 0.02, 0.09), PINK, bas)
        obj_sph("allik", (0.25 * s, -0.3, 1.18), (0.06, 0.02, 0.035), PINK, bas)
    lids = [eye(f"goz{s}", 0.15 * s, -0.3, 1.33, 1.0, bas) for s in (-1, 1)]
    obj_sph("burun", (0, -0.37, 1.22), (0.055, 0.04, 0.04), BLACK, bas)
    ag = mouth("f", 0, -0.355, 1.12, 1.0, bas)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.075, location=(0, 0, 0.98))
    a = bpy.context.object; a.data.materials.append(GREEN); attach(a, govde); bpy.ops.object.shade_smooth()
    obj_sph("atki_uc", (0.18, -0.26, 0.85), (0.08, 0.04, 0.16), GREEN, govde)
    kuyruk = empty("kuyruk", (0, 0.35, 0.3), root)
    for i, (y, z, r) in enumerate([(0.45, 0.35, 0.22), (0.66, 0.75, 0.27), (0.6, 1.18, 0.26), (0.42, 1.48, 0.2), (0.25, 1.62, 0.13)]):
        obj_sph(f"kuyruk{i}", (0, y, z), (r, r * 0.9, r), ORANGE, kuyruk)
    root.rotation_euler.z = -0.45
    return dict(root=root, govde=govde, bas=bas, lids=lids, agiz=ag, kol=kol, kuyruk=kuyruk)

def build_bulut():
    root = empty("Bulut", (0, 0, 0.9)); root["kapak_mat"] = "bulut"
    govde = empty("govde_kok", (0, 0, 0), root)
    for (x, y, z, r) in [(0, 0, 0, 0.55), (-0.5, 0.02, -0.12, 0.42), (0.5, 0.02, -0.12, 0.42),
                         (-0.22, 0.06, 0.34, 0.38), (0.26, 0.06, 0.31, 0.36), (-0.78, 0.05, -0.2, 0.26), (0.78, 0.05, -0.2, 0.26)]:
        obj_sph("puf", (x, y, z), (r, r * 0.85, r * 0.9), CLOUD, govde)
    lids = [eye(f"bgoz{s}", 0.17 * s, -0.47, 0.08, 0.95, govde) for s in (-1, 1)]
    for s in (-1, 1):
        obj_sph("ballik", (0.33 * s, -0.43, -0.06), (0.07, 0.02, 0.04), PINK, govde)
    ag = mouth("b", 0, -0.5, -0.14, 1.4, govde)
    return dict(root=root, govde=govde, bas=govde, lids=lids, agiz=ag, kol={}, kuyruk=None)

def setup_render(w, h, transparent=True):
    r = sc.render; c = sc.cycles
    r.engine = "CYCLES"; c.device = "CPU"; c.samples = 6; c.use_denoising = True
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 0
    r.use_persistent_data = True; r.film_transparent = transparent
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    w_ = bpy.data.worlds.new("gok"); sc.world = w_; w_.use_nodes = True
    bg = w_.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.75, 0.85, 1.0, 1); bg.inputs["Strength"].default_value = 0.6
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 6)); s = bpy.context.object
    s.data.energy = 2.2; s.data.angle = 0.3; s.rotation_euler = (math.radians(50), 0, math.radians(25))
    bpy.ops.object.light_add(type="AREA", location=(-3, -3, 2.5)); f = bpy.context.object
    f.data.energy = 80; f.data.size = 4; f.rotation_euler = (math.radians(65), 0, math.radians(-45))

def camera(z, dist, lens=50):
    bpy.ops.object.camera_add(location=(0, -dist, z)); cam = bpy.context.object; sc.camera = cam
    cam.rotation_euler = (math.radians(88), 0, 0); cam.data.lens = lens
    return cam

def set_state(ch, t, agiz, goz, ziplama=None, salla=None):
    """t: döngü ilerlemesi 0..1. agiz: 0 kapali, 1 yari, 2 acik. goz: 0 acik, 1 kapali."""
    nefes = math.sin(t * 2 * math.pi)
    ch["govde"].scale = (1 + 0.015 * nefes, 1 + 0.015 * nefes, 1 + 0.025 * nefes)
    ch["bas"].rotation_euler = (0.03 * nefes, 0, 0.04 * math.sin(t * 2 * math.pi + 1))
    for s, k in ch["kol"].items():
        k.rotation_euler = (0, 0.12 * s * nefes, 0)
    if ch["kuyruk"] is not None:
        ch["kuyruk"].rotation_euler = (0.08 * math.sin(t * 2 * math.pi + 0.5), 0, 0)
    if ziplama is not None:
        h = math.sin(ziplama * math.pi)
        ch["root"].location.z = 0.45 * h
        ch["govde"].scale = (1 - 0.06 * h + (0.08 if ziplama in (0, 1) else 0), 1, 1 + 0.08 * h)
        for s, k in ch["kol"].items():
            k.rotation_euler = (0, -1.2 * s * h, 0)
    if salla is not None and ch["kol"]:
        k = ch["kol"][1]
        k.rotation_euler = (0, -2.6 + 0.35 * math.sin(salla * 2 * math.pi * 2), 0)
    ic, dil = ch["agiz"]
    acik = [0.015, 0.05, 0.09][agiz]
    ic.scale.z = acik * (1.1 if ch["root"].name == "Bulut" else 1.0)
    dil.hide_render = agiz == 0
    for lid in ch["lids"]:
        lid.hide_render = goz == 0

def render_lib(ch, out, prefix):
    os.makedirs(out, exist_ok=True)
    n = 12
    for i in range(n):
        for agiz in range(3):
            for goz in range(2):
                set_state(ch, i / n, agiz, goz)
                sc.render.filepath = f"{out}/{prefix}_nefes{i:02d}_a{agiz}_g{goz}.png"
                bpy.ops.render.render(write_still=True)
    if ch["kol"]:
        for i in range(n):
            set_state(ch, 0, 0, 0, ziplama=i / (n - 1))
            sc.render.filepath = f"{out}/{prefix}_zipla{i:02d}.png"
            bpy.ops.render.render(write_still=True)

if KIM == "fistik_salla":
    ch = build_fistik(); setup_render(540, 720); camera(1.05, 6.5, 55)
    os.makedirs(OUT, exist_ok=True)
    for i in range(12):
        for agiz in range(3):
            set_state(ch, i / 12, agiz, 0, salla=i / 12)
            sc.render.filepath = f"{OUT}/fistik_salla{i:02d}_a{agiz}.png"; bpy.ops.render.render(write_still=True)
elif KIM == "fistik":
    ch = build_fistik(); setup_render(540, 720); camera(1.05, 6.5, 55)
    render_lib(ch, OUT, "fistik")
elif KIM == "bulut":
    ch = build_bulut(); setup_render(720, 540); camera(0.95, 6.5, 55)
    render_lib(ch, OUT, "bulut")
else:  # önizleme: ikisi bir arada, gökyüzü arka planlı
    f = build_fistik(); b = build_bulut()
    f["root"].location.x = -1.2; b["root"].location = (1.3, 0.3, 1.9)
    setup_render(1280, 720, transparent=False); camera(1.4, 7.5, 45)
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat("cimen", (0.4, 0.75, 0.3), 0.9))
    set_state(f, 0.25, 2, 0); set_state(b, 0.25, 1, 0)
    sc.render.filepath = "/home/claude/blender/onizleme2.png"; bpy.ops.render.render(write_still=True)
