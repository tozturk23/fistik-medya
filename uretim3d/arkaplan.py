"""Bir kere render edilen sahne arka planı (çimen, tepeler, ağaçlar, çiçekler, gökyüzü)."""
import bpy, math, random, sys
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "/home/claude/blender/arkaplan_cayir.png"
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(n, rgb, rough=0.8):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

def add(o, m):
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

G1, G2, G3 = mat("c1", (0.38, 0.72, 0.28)), mat("c2", (0.28, 0.6, 0.22)), mat("c3", (0.5, 0.8, 0.35))
TRUNK, LEAF = mat("govde", (0.45, 0.28, 0.15)), mat("yaprak", (0.2, 0.55, 0.2))
FL = [mat("p", (1, 0.45, 0.6)), mat("s", (1, 0.85, 0.2)), mat("b", (0.4, 0.55, 1)), mat("w", (1, 1, 1))]

bpy.ops.mesh.primitive_plane_add(size=80); add(bpy.context.object, G1)
for x, y, r, m in [(-9, 14, 7, G2), (6, 18, 9, G3), (16, 12, 6, G2), (-18, 20, 9, G3)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(x, y, -r * 0.55)); o = bpy.context.object; o.scale = (r, r * 0.6, r); add(o, m)
for x, y in [(-5.5, 5), (5, 7), (-3, 9), (8.5, 4)]:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=1.6, location=(x, y, 0.8)); add(bpy.context.object, TRUNK)
    for dz, r in [(1.9, 1.0), (2.6, 0.8), (3.2, 0.55)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(x, y, dz)); o = bpy.context.object; o.scale = (r, r, r * 0.85); add(o, LEAF)
for _ in range(60):
    x, y = random.uniform(-7, 7), random.uniform(-1.5, 6)
    if abs(x) < 2.6 and y < 1.5:
        continue
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.25, location=(x, y, 0.12)); add(bpy.context.object, LEAF)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=(x, y, 0.26)); o = bpy.context.object; o.scale = (0.07, 0.07, 0.05); add(o, random.choice(FL))

w = bpy.data.worlds.new("gok"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "HOSEK_WILKIE"
except Exception:
    pass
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
