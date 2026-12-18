"""Bölüm 3 mekânı (18.12.2026, backlog 3): Fıstık'ın yuvası (kapısı kayıp kovuklu ağaç) + göl kenarı.
arkaplan.py ile aynı ışık/kamera/çözünürlük (karakter sprite'larıyla uyum), farklı mekân.
Orta-alt alan (|x|<2.6, y<1.5) karakterler için boş bırakılır. Marka kilidi: neon/mor gradyan/parlama yok.
Kullanım: python arkaplan_yuva.py -- cikti.png   (pip install bpy veya blender -b -P)
"""
import bpy, math, random, sys
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "arkaplan_yuva.png"
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(n, rgb, rough=0.8):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

def add(o, m):
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def kure(loc, sc3, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.scale = sc3; return add(o, m)

G1, G2, G3 = mat("c1", (0.38, 0.72, 0.28)), mat("c2", (0.28, 0.6, 0.22)), mat("c3", (0.5, 0.8, 0.35))
TRUNK, TRUNK2, LEAF = mat("govde", (0.45, 0.28, 0.15)), mat("govde2", (0.38, 0.23, 0.12)), mat("yaprak", (0.2, 0.55, 0.2))
KOVUK = mat("kovuk", (0.12, 0.07, 0.04), 1.0)
SU = mat("su", (0.35, 0.62, 0.85), 0.15)
TAS = mat("tas", (0.62, 0.6, 0.56), 0.9)
SAZ = mat("saz", (0.33, 0.55, 0.2))
FL = [mat("p", (1, 0.45, 0.6)), mat("s", (1, 0.85, 0.2)), mat("w", (1, 1, 1))]
NILUFER = mat("nilufer", (0.3, 0.62, 0.25))

# Zemin ve uzak tepeler
bpy.ops.mesh.primitive_plane_add(size=80); add(bpy.context.object, G1)
for x, y, r, m in [(-12, 16, 8, G2), (4, 20, 10, G3), (18, 15, 7, G2)]:
    kure((x, y, -r * 0.55), (r, r * 0.6, r), m, 48)

# Fıstık'ın yuvası: solda büyük ağaç, gövdede yuvarlak kovuk (kapı yok)
YX, YY = -4.3, 4.6
bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=4.2, location=(YX, YY, 2.1)); add(bpy.context.object, TRUNK)
for a in (0, 120, 240):  # kökler
    ra = math.radians(a + 20)
    kure((YX + math.cos(ra) * 0.95, YY + math.sin(ra) * 0.95, 0.15), (0.55, 0.35, 0.3), TRUNK2, 24)
bpy.ops.mesh.primitive_cylinder_add(radius=0.48, depth=0.3, location=(YX + 0.2, YY - 0.86, 1.25)); o = bpy.context.object
o.rotation_euler = (math.radians(90), 0, math.radians(12)); add(o, KOVUK)
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.07, location=(YX + 0.2, YY - 0.92, 1.25)); o = bpy.context.object
o.rotation_euler = (math.radians(90), 0, math.radians(12)); add(o, TRUNK2)
for dx, dy, dz, r in [(0, 0, 4.6, 2.0), (-1.4, 0.3, 4.0, 1.4), (1.3, 0.2, 4.1, 1.5), (0.2, 0.6, 5.6, 1.3)]:
    kure((YX + dx, YY + dy, dz), (r, r, r * 0.8), LEAF)

# Göl kenarı: sağda yassı göl, kenar taşları, sazlar, nilüfer yaprakları
GX, GY = 4.6, 2.6
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.2, depth=0.02, location=(GX, GY, 0.012)); o = bpy.context.object
o.scale = (1.0, 0.55, 1); add(o, SU)
for i in range(22):
    t = 2 * math.pi * i / 22
    if random.random() < 0.35:
        continue
    kure((GX + math.cos(t) * 3.25, GY + math.sin(t) * 1.8, 0.05), (0.22, 0.17, 0.1) if random.random() < .5 else (0.16, 0.13, 0.08), TAS, 16)
for _ in range(16):
    t = random.uniform(math.radians(20), math.radians(160))
    x, y = GX + math.cos(t) * 3.1 + random.uniform(-0.2, 0.2), GY + math.sin(t) * 1.7
    h = random.uniform(0.35, 0.65)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=h, location=(x, y, h / 2)); add(bpy.context.object, SAZ)
    kure((x, y, h + 0.06), (0.05, 0.05, 0.11), TRUNK, 12)  # saz başı
for x, y in [(GX - 1.0, GY - 0.1), (GX + 0.8, GY + 0.3), (GX - 0.1, GY - 0.5)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.28, depth=0.02, location=(x, y, 0.03)); add(bpy.context.object, NILUFER)

# Uzak ağaçlar
for x, y in [(1.2, 10), (-9, 9), (9.5, 9)]:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=1.6, location=(x, y, 0.8)); add(bpy.context.object, TRUNK)
    for dz, r in [(1.9, 1.0), (2.6, 0.8), (3.2, 0.55)]:
        kure((x, y, dz), (r, r, r * 0.85), LEAF)

# Çiçekler (orta-alt boş)
for _ in range(45):
    x, y = random.uniform(-7, 7), random.uniform(-1.5, 6)
    if (abs(x) < 2.6 and y < 1.5) or ((x - GX) / 3.4) ** 2 + ((y - GY) / 1.9) ** 2 < 1 or math.hypot(x - YX, y - YY) < 1.3:
        continue
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.25, location=(x, y, 0.12)); add(bpy.context.object, LEAF)
    kure((x, y, 0.26), (0.07, 0.07, 0.05), random.choice(FL), 16)

# Gökyüzü (arkaplan.py ile aynı açık mavi geçiş)
w = bpy.data.worlds.new("gok"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
grad = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord"); ramp = nt.nodes.new("ShaderNodeValToRGB")
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
ramp.color_ramp.elements[0].color = (0.75, 0.88, 1.0, 1); ramp.color_ramp.elements[1].color = (0.35, 0.62, 1.0, 1)
bg.inputs["Strength"].default_value = 1.0

bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.data.energy = 2.4; s.data.angle = 0.3
s.rotation_euler = (math.radians(50), 0, math.radians(25))
bpy.ops.object.camera_add(location=(0, -7.5, 1.4)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (math.radians(86), 0, 0); cam.data.lens = 40

r = sc.render; c = sc.cycles
r.engine = "CYCLES"; c.samples = 32; c.use_denoising = True
r.resolution_x, r.resolution_y = 1280, 720; sc.view_settings.view_transform = "Standard"
r.filepath = OUT; bpy.ops.render.render(write_still=True)
