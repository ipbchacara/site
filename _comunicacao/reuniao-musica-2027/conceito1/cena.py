"""Conceito 1: folha de ensaio sobre mesa de madeira, com faixa e lápis.  pip install bpy
Uso: python conceito1/cena.py PASTA_DAS_TEXTURAS SAIDA.png projecao|whatsapp [amostras] [escala%]"""
import bpy, sys, math, os
from mathutils import Vector, noise
tex, saida, fmt = sys.argv[1:4]
amostras = int(sys.argv[4]) if len(sys.argv) > 4 else 64
escala = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
W, H = (10, 10 * 1462 / 2600) if fmt == 'projecao' else (8, 10)

def mat(nome, cor, rug, img=None, metal=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(os.path.join(tex, img))); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 90; n.inputs['Detail'].default_value = 6
        c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .02
        nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def folha(nome, w, h, z, rot, loc, m, alt, div=240):
    """malha de papel: dobras de quem já usou a folha e cantos levantados"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=div, y_subdivisions=div, size=1); o = bpy.context.object; o.name = nome
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y; X, Y = x * w, y * h
        d = noise.noise(Vector((X * .32, Y * .32, 3))) * .10 + noise.noise(Vector((X * .9, Y * .9, 9))) * .022
        if nome == 'folha':
            d += .075 * math.exp(-abs(y - .015) * h * 2.6) + .06 * math.exp(-abs(x + .01) * w * 2.6)
            d -= .05 * math.exp(-abs((X * .8 + Y * .6) - 2.6) * 7)
        canto = max(0, (x - .5) + (-y - .5) + .30); canto2 = max(0, (-x - .5) + (y - .5) + .22)
        d += alt * (canto * w * .55) ** 2 + alt * .8 * (canto2 * w * .55) ** 2
        v.co = (X, Y, max(0, d + .06))
    o.location = (*loc, z); o.rotation_euler = (0, 0, math.radians(rot)); o.data.materials.append(m); bpy.ops.object.shade_smooth()
    return o
# mesa
bpy.ops.mesh.primitive_plane_add(size=60); mesa = bpy.context.object; m = mat('mesa', (.2, .1, .05), .42); nt = m.node_tree; L = nt.links.new
co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.22, 3.2, 1); L(co.outputs['Object'], mp.inputs['Vector'])
n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 12; n.inputs['Distortion'].default_value = .6; L(mp.outputs['Vector'], n.inputs['Vector'])
r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.055, .022, .010, 1); r.color_ramp.elements[1].color = (.24, .105, .042, 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
L(n.outputs['Fac'], r.inputs['Fac']); L(r.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); mesa.data.materials.append(m)

folha('folha2', W, H, .004, -4.2, (.12, -.05), mat('papel2', (.80, .73, .60), .8), .05, 120)
folha('folha', W, H, .09, -1.6, (0, 0), mat('papel', (.9, .85, .75), .82, f'folha-{fmt}.png'), .16)
fw = W * (.86 if fmt == 'whatsapp' else .56); fh = fw * 330 / 1500
fx, fy = (.05, -H * .395) if fmt == 'whatsapp' else (-W * .165, -H * .378)
folha('faixa', fw, fh, .26, 1.6, (fx, fy), mat('faixa', (.1, .2, .1), .7, 'faixa.png'), .03, 100)

def lapis(x, y, rot, comp, cor):
    grupo = []
    def cil(r1, r2, c, em, m, lados=6):
        bpy.ops.mesh.primitive_cone_add(vertices=lados, radius1=r1, radius2=r2, depth=c, location=(em + c / 2, 0, 0), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(m)
        if lados > 8: bpy.ops.object.shade_smooth()
        grupo.append(o)
    R = .125
    cil(R, R, comp, 0, mat('tinta', cor, .28)); cil(R, .032, .42, comp, mat('madeira', (.72, .47, .25), .7), 24); cil(.032, .004, .11, comp + .42, mat('grafite', (.03, .03, .03), .4), 16)
    cil(R * 1.04, R * 1.04, .3, -.3, mat('metal', (.75, .62, .35), .28, metal=1), 32); cil(R, R * .93, .28, -.58, mat('borracha', (.62, .16, .13), .8), 32)
    e = bpy.data.objects.new('lapis', None); sc.collection.objects.link(e)
    for o in grupo: o.parent = e
    e.location = (x, y, .46); e.rotation_euler = (0, math.radians(1.2), math.radians(rot))
if fmt == 'whatsapp': lapis(3.72, -7.75, 97, 3.0, (.36, .012, .02))
else: lapis(4.35, -2.35, 168, 2.9, (.36, .012, .02))

# luz da janela, com sombra suave de folhagem
sd = bpy.data.lights.new('sol', 'SUN'); sd.energy = 4.6; sd.angle = math.radians(3.2); sd.color = (1, .86, .66)
so = bpy.data.objects.new('sol', sd); sc.collection.objects.link(so); para = Vector((.75, -.55, -.72)).normalized(); so.rotation_euler = para.to_track_quat('-Z', 'Y').to_euler()
import random; random.seed(11)
ms = mat('folhagem', (0, 0, 0), 1)
for i in range(46):
    a = random.random(); px = -W * .62 + a * W * .72 + random.gauss(0, .35); py = H * .60 - a * H * .10 + random.gauss(0, .55)
    alvo = Vector((px, py, 0)) - para * 7
    bpy.ops.mesh.primitive_circle_add(vertices=20, radius=.5, fill_type='NGON', location=alvo, rotation=(random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 6.28)))
    o = bpy.context.object; o.scale = (random.uniform(.35, .6), random.uniform(1.0, 1.7), 1); o.data.materials.append(ms); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.86, .90, 1, 1); bg.inputs[1].default_value = .62

cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; cam.lens = 70
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if fmt == 'projecao' else (1080, 1350)
c.location = (0, -2.2, 21.8 if fmt == 'projecao' else 22.0); mira = Vector((0, -.03, 0)); c.rotation_euler = (mira - c.location).to_track_quat('-Z', 'Y').to_euler()
if fmt == 'whatsapp': cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 76
sc.render.resolution_percentage = escala; sc.render.engine = 'CYCLES'; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.35
sc.render.filepath = os.path.abspath(saida); bpy.ops.render.render(write_still=True)
