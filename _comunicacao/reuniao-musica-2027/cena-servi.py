"""Cena 3D "SERVI ao Senhor com alegria" (Salmo 100.2), com luz da manhã entrando por uma janela.
Uso: python cena-servi.py FONTE.ttf SAIDA.png projecao|whatsapp [amostras] [escala%]   (pip install bpy; fonte Anton, do Google Fonts)"""
import bpy, sys, math
from mathutils import Vector
fonte, saida, fmt = sys.argv[1:4]
amostras = int(sys.argv[4]) if len(sys.argv) > 4 else 96
escala = int(sys.argv[5]) if len(sys.argv) > 5 else 100
largo = fmt == 'projecao'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(nome, cor, rug, coat=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    return m
uva = mat('uva', (.30, .006, .014), .36, .45)
verde = mat('verde', (.022, .060, .012), .5, .15)
creme = mat('creme', (.90, .80, .62), .45)
parede = mat('parede', (.80, .69, .50), .9)
piso = mat('piso', (.5, .3, .15), .32)
nt = piso.node_tree; L = nt.links.new; bs = nt.nodes['Principled BSDF']
co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, 9, 1)
no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 9
L(co.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], no.inputs['Vector'])
tb = nt.nodes.new('ShaderNodeTexBrick'); tb.offset = .37; tb.inputs['Scale'].default_value = 1; tb.inputs['Brick Width'].default_value = 4.2; tb.inputs['Row Height'].default_value = .42; tb.inputs['Mortar Size'].default_value = .006
tb.inputs['Color1'].default_value = (.46, .27, .13, 1); tb.inputs['Color2'].default_value = (.58, .37, .19, 1); tb.inputs['Mortar'].default_value = (.10, .05, .02, 1)
L(co.outputs['Object'], tb.inputs['Vector'])
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .45
L(tb.outputs['Color'], mx.inputs[6]); L(no.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color'])

f = bpy.data.fonts.load(fonte)
def texto(t, m, prof, chanfro, tam=3):
    c = bpy.data.curves.new(t, 'FONT'); c.body = t; c.font = f; c.size = tam; c.extrude = prof; c.bevel_depth = chanfro; c.bevel_resolution = 5; c.resolution_u = 24
    o = bpy.data.objects.new(t, c); sc.collection.objects.link(o); c.materials.append(m); o.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update(); bb = [Vector(v) for v in o.bound_box]
    return o, min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb)
BASE, ESTICA = .86, (1.25 if largo else 1.75)
x = 0
for l in 'SERVI':
    o, a, b, c, d = texto(l, uva, .36, .03)
    o.scale = (1, ESTICA, 1); o.location = (x - a, 0, BASE - c * ESTICA); x += b - a + .09
larg = x - .09; topo = BASE + (d - c) * ESTICA; meio = larg / 2
# base verde com o restante do versículo em relevo
bpy.ops.mesh.primitive_cube_add(size=1, location=(meio, .05, BASE / 2)); b0 = bpy.context.object
b0.scale = (larg + .36, 1.3, BASE); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bv = b0.modifiers.new('b', 'BEVEL'); bv.width = .025; bv.segments = 4; b0.data.materials.append(verde)
o, a, b, c, d = texto('ao Senhor com alegria', creme, .03, .006, 1)
k = min((larg - .1) / (b - a), .60 / (d - c)); o.scale = (k, k, 1)
o.location = (meio - (a + b) / 2 * k, .05 - .65 - .03, BASE / 2 - (c + d) / 2 * k)

def plano(loc, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=60, location=loc, rotation=rot); bpy.context.object.data.materials.append(m)
plano((meio, 0, 0), (0, 0, 0), piso); plano((meio, 1.9, 0), (math.pi / 2, 0, 0), parede)

# sol da manhã, recortado por uma janela com travessas
alvo = Vector((meio, 0, 1.9)); para = Vector((.62, 1, -.62)).normalized()
q = para.to_track_quat('-Z', 'Y')
sd = bpy.data.lights.new('sol', 'SUN'); sd.energy = 7.5; sd.angle = math.radians(1.3); sd.color = (1, .80, .54)
so = bpy.data.objects.new('sol', sd); sc.collection.objects.link(so); so.rotation_euler = q.to_euler()
W, H = (7.4, 4.6) if largo else (5.9, 6.2)
centro = alvo - para * 14
def barra(cx, cy, w, h):
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.scale = (w, h, 1); p.rotation_euler = q.to_euler()
    p.location = centro + q @ Vector((cx, cy, 0)); p.visible_camera = p.visible_glossy = p.visible_diffuse = False
barra(-W / 2 - 20, 0, 40, 80); barra(W / 2 + 20, 0, 40, 80); barra(0, H / 2 + 20, W, 40); barra(0, -H / 2 - 20, W, 40)
barra(W * .24, 0, .13, H); barra(0, H * .25, W, .13)

def area(loc, mira, w, cor, tam):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = w; d.color = cor; d.size = tam
    o = bpy.data.objects.new('a', d); sc.collection.objects.link(o); o.location = loc; o.visible_camera = False
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((meio + 5, -7, 5), (meio, 0, 1.2), 230, (1, .90, .76), 5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = (1, .86, .68, 1); bg.inputs[1].default_value = .30

cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c
if largo:
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; cam.lens = 47; cam.shift_x = -.185
    c.location = (meio + 1.2, -10.2, 2.3); mira = Vector((meio - .02, 0, 1.32))
else:
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; cam.lens = 60
    c.location = (meio + 1.1, -10.6, 2.6); mira = Vector((meio + .02, 0, 1.50))
c.rotation_euler = (mira - c.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = False
sc.render.resolution_percentage = escala
sc.render.engine = 'CYCLES'; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.1
sc.render.filepath = saida; bpy.ops.render.render(write_still=True)
