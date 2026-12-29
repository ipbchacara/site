"""Cena 3D "SERV R": o I que falta e um foco de luz no lugar dele.
Uso: python cena.py FONTE.ttf SAIDA.png projecao|whatsapp [amostras] [escala%]   (precisa de: pip install bpy; fonte Anton, do Google Fonts)"""
import bpy, sys, math
from mathutils import Vector
fonte, saida, fmt = sys.argv[1:4]
amostras = int(sys.argv[4]) if len(sys.argv) > 4 else 160
escala = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(nome, cor, rug, coat=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    return m
creme = mat('creme', (.80, .66, .46), .38, .35)
piso = mat('piso', (.050, .048, .034), .26)
fundo = mat('fundo', (.030, .058, .028), .85)
# leve irregularidade no piso, para o reflexo parecer real
nt = piso.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 8
r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .17; r.inputs['To Max'].default_value = .40
nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], nt.nodes['Principled BSDF'].inputs['Roughness'])

f = bpy.data.fonts.load(fonte)
x, espaco, vao, alvo = 0, .10, .98, None
objs = []
ESTICA = 1.2 if fmt == 'projecao' else 1.75
for l in 'SERV_R':
    if l == '_':
        alvo = x + vao / 2; x += vao + espaco; continue
    c = bpy.data.curves.new(l, 'FONT'); c.body = l; c.font = f; c.size = 3; c.extrude = .34; c.bevel_depth = .025; c.bevel_resolution = 4; c.resolution_u = 24
    o = bpy.data.objects.new(l, c); sc.collection.objects.link(o); o.data.materials.append(creme)
    bpy.context.view_layer.update()
    bb = [Vector(v) for v in o.bound_box]; x0 = min(v.x for v in bb); w = max(v.x for v in bb) - x0; y0 = min(v.y for v in bb)
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x - x0, 0, -y0 * ESTICA); o.scale = (1, ESTICA, 1); objs.append(o); x += w + espaco
larg = x - espaco; bpy.context.view_layer.update()
alt = max((o.matrix_world @ Vector(v)).z for o in objs for v in o.bound_box)
print('largura', larg, 'altura', alt, 'vao em', alvo)

def plano(loc, rot, tam, m):
    bpy.ops.mesh.primitive_plane_add(size=tam, location=loc, rotation=rot); bpy.context.object.data.materials.append(m)
plano((larg / 2, 0, 0), (0, 0, 0), 80, piso); plano((larg / 2, 7, 0), (math.pi / 2, 0, 0), 80, fundo)
bpy.ops.mesh.primitive_cube_add(size=1, location=(larg / 2, 0, 8)); v = bpy.context.object; v.scale = (40, 13.5, 16.2)
mv = bpy.data.materials.new('nevoa'); mv.use_nodes = True; t = mv.node_tree; t.nodes.clear()
s = t.nodes.new('ShaderNodeVolumeScatter'); s.inputs['Density'].default_value = .030; s.inputs['Anisotropy'].default_value = .35
t.links.new(s.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']); v.data.materials.append(mv)

def luz(tipo, loc, mira, w, cor, nevoa=False, **k):
    d = bpy.data.lights.new('l', tipo); d.energy = w; d.color = cor
    for a, b in k.items(): setattr(d, a, b)
    o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc
    o.visible_camera = False; o.visible_glossy = nevoa; o.visible_volume_scatter = nevoa
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
quente = (1, .66, .30)
luz('SPOT', (alvo, .1, 12), (alvo, 0, 0), 150000, quente, nevoa=True, spot_size=math.radians(8.6), spot_blend=.25, shadow_soft_size=.04)
luz('AREA', (-2.5, -6, 6.5), (larg * .45, 0, 1.2), 800, (1, .87, .68), size=2.2)
luz('AREA', (larg + 3, 3.5, 5), (larg * .5, 0, 1.4), 1100, (1, .62, .28), size=2.5)
luz('AREA', (-4, 3.5, 4), (larg * .3, 0, 1.2), 500, (.60, 1, .50), size=2.5)
luz('AREA', (larg * .5, 5, .3), (larg * .5, 7, 2.2), 42, (.72, 1, .52), shape='RECTANGLE', size=7, size_y=.6)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .02, .01, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .3

cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
if fmt == 'projecao':
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    co.location = (larg * .5 + 1.3, -9.0, 1.3); mira = Vector((larg * .5 + .02, 0, 1.30)); cam.lens = 42
else:
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
    co.location = (larg * .5 + 1.2, -9.6, 1.5); mira = Vector((larg * .5 + .02, 0, 1.55)); cam.lens = 44
co.rotation_euler = (mira - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_percentage = escala
sc.render.engine = 'CYCLES'; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.volume_bounces = 1; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print(e)
sc.render.filepath = saida; bpy.ops.render.render(write_still=True)
