"""Conceito 2, "Um só cabo": um cabo escreve "Servi" e liga mesa, microfone, violão e projetor, vistos de cima.  pip install bpy
Uso: python conceito2/cena.py SAIDA.png projecao|whatsapp [amostras] [escala%]"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
saida, fmt = sys.argv[1:3]
amostras = int(sys.argv[3]) if len(sys.argv) > 3 else 64
escala = int(sys.argv[4]) if len(sys.argv) > 4 else 100
largo = fmt == 'projecao'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
M = {}
def mat(nome, cor=(0, 0, 0), rug=.5, metal=0, coat=0):
    if nome in M: return M[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    M[nome] = m; return m
def madeira(nome, c1=None, c2=None, esc=(1, 14, 1), rug=.35):
    if nome in M: return M[nome]
    m = mat(nome, c1, rug, coat=.4); nt = m.node_tree; L = nt.links.new
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = esc; L(co.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.5; n.inputs['Detail'].default_value = 9; L(mp.outputs['Vector'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
    L(n.outputs['Fac'], r.inputs['Fac']); L(r.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
grupo = []
def fim(o, m, bev=0, seg=4, liso=False):
    o.data.materials.append(m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    if liso: bpy.ops.object.shade_smooth()
    grupo.append(o); return o
def caixa(x, y, z, w, h, d, m, bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + d / 2)); o = bpy.context.object; o.scale = (w, h, d); bpy.ops.object.transform_apply(location=False, rotation=False); return fim(o, m, bev)
def cil(x, y, z, r, d, m, r2=None, bev=.01, eixo='z', v=40):
    rot = {'z': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0)}[eixo]
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r if r2 is None else r2, depth=d, location=(x, y, z + d / 2) if eixo == 'z' else (x, y, z), rotation=rot); return fim(bpy.context.object, m, bev, 3)
def fecha(x, y, rot, s=1, z=0):
    e = bpy.data.objects.new('g', None); sc.collection.objects.link(e)
    for o in grupo: o.parent = e
    grupo.clear(); e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(rot)); e.scale = (s, s, s)

def mesa_som(x, y, rot, s):
    caixa(0, 0, 0, 3.3, 3.0, .30, mat('corpo', (.030, .032, .036), .42), .07)
    caixa(0, 0, .28, 3.1, 2.8, .05, mat('painel', (.060, .064, .070), .5), .02)
    cores = [(.60, .02, .03), (.75, .42, .05), (.04, .22, .50), (.75, .70, .60)]
    for i in range(7):
        cx = -1.29 + i * .43
        for j in range(4):
            cy = 1.12 - j * .33; c = cores[j]
            cil(cx, cy, .33, .125, .05, mat('basek', (.012, .012, .013), .4)); cil(cx, cy, .37, .092, .15, mat(f'k{j}', c, .35), .078, .02)
            a = math.radians(40 + (i * 53 + j * 37) % 100); caixa(cx + .045 * math.cos(a), cy + .045 * math.sin(a), .515, .02, .02, .012, mat('branco', (.9, .9, .88), .5), 0)
        cil(cx, -.12, .33, .04, .04, mat('led', (.05, .60, .10), .3))
        caixa(cx, -.78, .325, .045, 1.02, .012, mat('trilho', (.004, .004, .004), .6), 0)
        fy = -.78 + [-.05, .22, .05, .30, -.18, .14, .0][i]; caixa(cx, fy, .34, .20, .30, .13, mat('fader', (.80, .78, .72) if i < 6 else (.6, .02, .03), .4), .03); caixa(cx, fy, .47, .19, .02, .006, mat('trilho'), 0)
    fecha(x, y, rot, s)

def microfone(x, y, rot, s):  # cabeça em -x, cauda em +x
    z = .34
    cil(.75, 0, z, .235, 1.75, mat('micc', (.022, .023, .025), .38), .165, .02, 'x'); cil(-.18, 0, z, .315, .14, mat('anel', (.55, .55, .56), .25, 1), eixo='x', bev=.03)
    cil(-.05, 0, z, .30, .16, mat('micc'), .235, .01, 'x'); cil(1.72, 0, z, .150, .24, mat('anel'), eixo='x')
    cil(1.98, 0, z, .125, .34, mat('micc'), .09, .02, 'x')
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=.40, location=(-.50, 0, z), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.scale = (1, 1, 1.08); fim(o, mat('dentro', (.02, .02, .02), .8), liso=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=26, radius=.415, location=(-.50, 0, z), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.scale = (1, 1, 1.08); w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = .020; fim(o, mat('grade', (.50, .50, .52), .28, 1), liso=True)
    fecha(x, y, rot, s, .1)

def projetor(x, y, rot, s):  # lente em +y
    b = mat('pbranco', (.78, .77, .74), .35, coat=.2); caixa(0, 0, 0, 2.7, 2.0, .62, b, .16); caixa(0, -.05, .60, 2.35, 1.6, .03, mat('pcinza', (.60, .60, .58), .4), .01)
    cil(.62, 1.05, .36, .33, .34, mat('micc'), eixo='y', bev=.03); cil(.62, 1.22, .36, .27, .06, mat('lente', (.03, .05, .12), .05, coat=1), eixo='y')
    cil(.62, .50, .60, .30, .07, mat('micc')); cil(.62, .50, .66, .22, .04, mat('pcinza'))
    for i in range(9): caixa(-1.0 + i * .085, .45, .625, .035, .62, .012, mat('trilho', (.004, .004, .004), .6), 0)
    for i in range(3): cil(-.95 + i * .27, -.50, .62, .085, .03, mat('micc'))
    cil(.0, -.5, .62, .04, .03, mat('led', (.05, .60, .10), .3)); fecha(x, y, rot, s)

def violao(x, y, rot, s):  # base em +x, braço para -x
    pts = [(2.05, 0), (2.02, .45), (1.80, .90), (1.35, 1.17), (.85, 1.15), (.38, .90), (.02, .72), (-.35, .74), (-.75, .86), (-1.12, .82), (-1.38, .55), (-1.45, .22), (-1.45, 0)]
    def corpo(z, h, k, m, bev):
        c = bpy.data.curves.new('v', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; sp = c.splines.new('NURBS'); q = pts + [(a, -b) for a, b in pts[-2:0:-1]]
        sp.points.add(len(q) - 1)
        for p, (a, bb) in zip(sp.points, q): p.co = ((a - .3) * k + .3, bb * k, 0, 1)
        sp.use_cyclic_u = True; sp.order_u = 3; sp.resolution_u = 16; c.extrude = h / 2; c.bevel_depth = bev; c.bevel_resolution = 3
        o = bpy.data.objects.new('v', c); sc.collection.objects.link(o); o.location = (0, 0, z + h / 2); c.materials.append(m); grupo.append(o)
    corpo(0, .48, 1.0, madeira('lado', (.14, .045, .018), (.24, .085, .03)), .02); corpo(.44, .10, .975, mat('filete', (.75, .62, .42), .4), .005); corpo(.47, .09, .95, madeira('tampo', (.50, .21, .05), (.66, .33, .10), (1, 20, 1)), .005)
    t = .565; esc = madeira('escala', (.030, .014, .008), (.065, .030, .016))
    cil(-.28, 0, t, .47, .008, esc, bev=0, v=64); cil(-.28, 0, t + .004, .43, .008, mat('filete'), bev=0, v=64); cil(-.28, 0, t + .008, .385, .006, mat('furo', (.006, .004, .003), .9), bev=0, v=64)
    caixa(1.12, 0, t, .26, .95, .08, esc, .03); caixa(1.05, 0, t + .08, .04, .62, .03, mat('osso', (.85, .80, .68), .4), .005)
    caixa(-2.28, 0, t, 3.3, .40, .07, esc, .01)
    for i in range(17): px = -3.88 + 3.45 * (1 - 2 ** (-(i + 1) / 12)) * 1.42; caixa(px, 0, t + .068, .018, .40, .014, mat('anel', (.55, .55, .56), .25, 1), 0)
    for i in (3, 5, 7, 9, 12): px = -3.88 + 3.45 * (1 - 2 ** (-(i - .5) / 12)) * 1.42; cil(px, 0, t + .068, .035, .004, mat('osso'), bev=0)
    caixa(-3.94, 0, t, .05, .42, .10, mat('osso'), .005); caixa(-4.42, 0, t - .10, .92, .56, .12, madeira('lado'), .05)
    for i in range(3):
        for l in (1, -1): cil(-4.15 - i * .27, l * .17, t + .0, .035, .10, mat('anel')); caixa(-4.15 - i * .27, l * .36, t - .06, .11, .16, .06, mat('anel'), .025)
    for i in range(6): cil((-3.94 + 1.05) / 2, -.15 + i * .06 if False else (-.17 + i * .068), t + .115, .0075 + .0012 * (5 - i), 4.99, mat('corda', (.72, .62, .42), .3, 1), eixo='x', bev=0, v=8)
    fecha(x, y, rot, s)

# "Servi" num traço só
SERVI = [(-.6, -.1), (.35, .25), (1.0, 1.0), (1.25, 1.75), (.95, 2.2), (.45, 2.1), (.25, 1.65), (.55, 1.25), (.95, .85), (1.0, .35), (.6, .0), (.1, .12), (.05, .45), (.45, .5), (1.1, .25),
 (1.6, .35), (2.0, .7), (1.95, 1.02), (1.68, 1.0), (1.55, .6), (1.7, .15), (2.1, .05), (2.5, .35), (2.85, .85), (2.98, 1.12), (3.08, .92), (3.35, .86), (3.48, .7), (3.42, .3), (3.6, .05), (3.9, .3),
 (4.1, .8), (4.28, .92), (4.4, .6), (4.52, .1), (4.7, .08), (4.95, .55), (5.05, .95), (5.2, .8), (5.5, .78), (5.78, .92), (5.74, .5), (5.8, .1), (6.05, .05), (6.5, .3)]
def catmull(P, n=14):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; t = [0]
        for u, v in ((a, b), (b, c), (c, d)): t.append(t[-1] + np.linalg.norm(v - u) ** .5)
        for s in np.linspace(t[1], t[2], n, endpoint=False):
            f = lambda p, q, i, j: (t[j] - s) / (t[j] - t[i]) * p + (s - t[i]) / (t[j] - t[i]) * q
            A1, A2, A3 = f(a, b, 0, 1), f(b, c, 1, 2), f(c, d, 2, 3); o.append(f(f(A1, A2, 0, 2), f(A2, A3, 1, 3), 1, 2))
    return np.array(o)
R = .092
def cabo(antes, depois, dy):
    p = catmull(antes + [(a, b + dy) for a, b in SERVI] + depois); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); z = np.full(len(p), R)
    # nos cruzamentos, o trecho que passa depois sobe por cima
    for i in range(len(p)):
        d = np.linalg.norm(p[:i] - p[i], axis=1) if i else np.array([]); k = np.where((d < R * 2.3) & (L[i] - L[:i] > 1.0))[0]
        if len(k): z[i] = R * 3.05
    j = np.exp(-.5 * (np.subtract.outer(L, L) / .13) ** 2); zz = np.maximum(z, 0); z = (j @ zz) / j.sum(1); alto = np.where(zz > R * 1.5)[0]; z[alto] = np.maximum(z[alto], R * 2.6); j = np.exp(-.5 * (np.subtract.outer(L, L) / .07) ** 2); z = (j @ z) / j.sum(1)
    c = bpy.data.curves.new('cabo', 'CURVE'); c.dimensions = '3D'; sp = c.splines.new('POLY'); sp.points.add(len(p) - 1)
    for q, (a, b), h in zip(sp.points, p, z): q.co = (a, b, h, 1)
    c.bevel_depth = R; c.bevel_resolution = 8; o = bpy.data.objects.new('cabo', c); sc.collection.objects.link(o); sp.use_smooth = True; c.materials.append(mat('borrachacabo', (.86, .72, .48), .38, coat=.25))
def palheta(x, y):  # pingo do i
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; sp = c.splines.new('NURBS'); q = [(-.24, .20), (0, .27), (.24, .20), (.23, .02), (.03, -.27), (-.03, -.27), (-.23, .02)]; sp.points.add(6)
    for a, (u, v) in zip(sp.points, q): a.co = (u, v, 0, 1)
    sp.use_cyclic_u = True; sp.order_u = 3; sp.resolution_u = 12; c.extrude = .02; c.bevel_depth = .015; o = bpy.data.objects.new('p', c); sc.collection.objects.link(o); o.location = (x, y, .06); o.rotation_euler = (.12, .05, -.25); o.scale = (1.15, 1.15, 1); c.materials.append(mat('uva', (.60, .012, .022), .25, coat=.6))

if largo:
    dy = .75; mesa_som(9.35, 2.75, -7, 1.12); microfone(-3.9, 2.55, -24, 1.35); violao(8.1, -3.05, 6, 1.12); projetor(-3.35, -2.75, -14, 1.12)
    cabo([(9.0, 3.0), (7.0, 3.6), (4.4, 3.75), (1.6, 3.55), (-.3, 3.1), (-1.3, 2.0), (-1.25, 1.0)], [(7.2, 1.5), (7.5, .4), (7.35, -1.0), (7.3, -2.4), (6.2, -3.7), (4.0, -4.0), (1.5, -3.85), (-1.0, -3.4), (-3.2, -3.0)], dy); palheta(5.92, 1.62 + dy)
    cx, cy, lw = 2.95, 0, 16.4; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
else:
    dy = .75; mesa_som(6.15, 4.55, -8, .98); microfone(.45, 4.35, -28, 1.12); violao(5.72, -4.30, 7, .90); projetor(-.12, -4.35, -12, .82)
    cabo([(5.9, 4.4), (4.3, 3.7), (2.9, 3.45), (1.3, 3.35), (-.2, 3.0), (-1.0, 2.0), (-1.0, .9)], [(6.95, .9), (7.05, .0), (6.85, -1.4), (6.75, -2.8), (5.8, -4.6), (4.0, -5.05), (2.4, -4.95), (.8, -4.7), (-.1, -4.5)], dy); palheta(5.92, 1.62 + dy)
    cx, cy, lw = 3.02, 0, 9.0; sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
# fundo verde fosco
bpy.ops.mesh.primitive_plane_add(size=80, location=(cx, cy, 0)); f = bpy.context.object; m = mat('fundo', (.040, .105, .022), .75); nt = m.node_tree
n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 160; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = .02; co = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(co.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal']); f.data.materials.append(m)
def area(loc, w, cor, tam):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = w; d.color = cor; d.size = tam; o = bpy.data.objects.new('a', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((cx, cy, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((cx - 8, cy + 8, 11), 3300 if largo else 2700, (1, .87, .70), 2.6); area((cx + 8, cy - 5, 10), 420, (.80, .90, 1), 7)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .88, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; cam.lens = 85; cam.sensor_fit = 'HORIZONTAL'; c.location = (cx, cy, lw * 85 / 36)
sc.render.resolution_percentage = escala; sc.render.engine = 'CYCLES'; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
sc.render.filepath = os.path.abspath(saida); bpy.ops.render.render(write_still=True)
