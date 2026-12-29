"""Conceito 2, versão realista: um cabo escreve "Servi" no chão e o projetor lança o convite na parede.  pip install bpy
Uso: python conceito2b/cena.py PASTA_SLIDES PASTA_MODELOS SAIDA.png projecao|whatsapp [amostras] [escala%]
Modelos e texturas: ver CREDITOS.md"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector, Matrix
tex, mod, saida, fmt = sys.argv[1:5]; amostras = int(sys.argv[5]) if len(sys.argv) > 5 else 64; escala = int(sys.argv[6]) if len(sys.argv) > 6 else 100
largo = fmt == 'projecao'
CM = 8.3 / 104  # escala real: 1 cm = CM unidades (violão 104, mesa 45, projetor 32, microfone 16,2)
C = dict(parede=7.6, slide=(3.2, 9.0, 4.7, 1.0), proj=(-2.9, 4.6, -63, 32 * CM), mesa=(9.7, 3.4, -14, 45 * CM), violao=(10.2, 6.4, 104 * CM, -7), mic=(9.0, -.95, 160, 16.2 * CM), fita=(3.3, -1.5, 6.2, 2), cam=(3.95, 3.0, 1.72, 24.6, 25, -14, 47)) if largo else \
    dict(parede=8.4, slide=(2.7, 7.6, 5.7, 1.35), proj=(-1.1, 5.2, -56, 32 * CM), mesa=(6.6, 4.1, -12, 45 * CM), violao=(7.9, 7.2, 104 * CM, -6), mic=(5.2, -2.95, 164, 16.2 * CM), fita=(3.1, -1.6, 6.2, 2), cam=(3.25, 3.2, 1.85, 22.6, 31, -11, 55))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(nome, cor, rug=.5, metal=0, coat=0, emi=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', (*cor, 1)), ('Roughness', rug), ('Metallic', metal), ('Coat Weight', coat), ('Emission Color', (*cor, 1)), ('Emission Strength', emi)): b.inputs[k].default_value = v
    return m
def pbr(nome, arq, tam, tinta=None, rug=1, nor=1, gira=0):
    m = mat(nome, (1, 1, 1)); nt = m.node_tree; L = nt.links.new; N = nt.nodes.new; b = nt.nodes['Principled BSDF']
    co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3; mp.inputs['Rotation'].default_value = (0, 0, gira); L(co.outputs['UV'], mp.inputs['Vector'])
    def im(k, cs):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{mod}/tex/{arq}_{k}_1k.jpg'); t.image.colorspace_settings.name = cs; t.interpolation = 'Cubic'; L(mp.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
    c = im('diff', 'sRGB')
    if tinta: x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(c, x.inputs['A']); x.inputs['B'].default_value = (*tinta, 1); c = x.outputs['Result']
    L(c, b.inputs['Base Color']); r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = rug; L(im('rough', 'Non-Color'), r.inputs[0]); L(r.outputs[0], b.inputs['Roughness'])
    n = N('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = nor; L(im('nor_gl', 'Non-Color'), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal']); return m
def quad(nome, P, m, uv=1):
    me = bpy.data.meshes.new(nome); me.from_pydata(P, [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); w = (Vector(P[1]) - Vector(P[0])).length; h = (Vector(P[3]) - Vector(P[0])).length
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): u.data[i].uv = (c[0] * w, c[1] * h) if uv == 'real' else c
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); me.materials.append(m); return o
Y = C['parede']
quad('chao', [(-30, -25, 0), (35, -25, 0), (35, Y, 0), (-30, Y, 0)], pbr('piso', 'laminate_floor_02', 8.5, (1.0, .86, .70), .75, .8), 'real')
quad('parede', [(-30, Y, 0), (35, Y, 0), (35, Y, 25), (-30, Y, 25)], pbr('reboco', 'painted_plaster_wall', 9, (.34, .46, .24), 1, 1.0), 'real')
def cx(x, y, z, w, h, d, m, b=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, h, d); bpy.ops.object.transform_apply(location=False, rotation=False); q = o.modifiers.new('b', 'BEVEL'); q.width = b; q.segments = 3; o.data.materials.append(m); return o
cx(2, Y - .06, .28, 70, .12, .56, mat('rodape', (.72, .68, .60), .4))

# ---- modelos escaneados/texturizados
def importa(u, tira=()):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{mod}/glb/{u}.glb'); novos = [o for o in bpy.data.objects if o not in antes]
    for o in list(novos):
        if any(o.name.startswith(t) for t in tira): novos.remove(o); bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return novos
def limpa(antes, cx):  # apaga as marcas dos equipamentos nas texturas
    for im in [i for i in bpy.data.images if i not in antes]:
        w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        for q in cx:
            x0, y0, x1, y1 = [int(v * w / 695) for v in q]; a[h - y1:h - y0, x0:x1] = a[h - y0 + 4, x0 - 4]
        im.pixels.foreach_set(a.ravel()); im.update()
def limites(ob):
    P = np.array([o.matrix_world @ Vector(v) for o in ob if o.type == 'MESH' for v in o.bound_box]); return P.min(0), P.max(0)
def aplica(ob, M):
    for o in ob:
        if o.parent is None: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
def poe(ob, x, y, rot, larg, eixo=0, z=0):
    a, b = limites(ob); s = larg / (b - a)[eixo]; aplica(ob, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))); return s
Rz = lambda g: Matrix.Rotation(math.radians(g), 4, 'Z')
k = set(bpy.data.images); mesa = importa('40cccd93ff904e2f9d5f2e02bbbbe92b'); limpa(k, [(425, 542, 552, 580)]); poe(mesa, *C['mesa'])
k = set(bpy.data.images); mic = importa('89d38b9c53f8496a922ce1199ca57afc'); limpa(k, [(8, 486, 350, 513)]); poe(mic, *C['mic'])
v = importa('044df4afd5bf442d8b0d71d80837557b'); ms = [o for o in v if o.type == 'MESH']
V = np.concatenate([np.array([o.matrix_world @ p.co for p in o.data.vertices]) for o in ms]); c = V.mean(0); _, E = np.linalg.eigh(np.cov((V - c).T)); R = Matrix([E[:, 2].tolist(), E[:, 1].tolist(), E[:, 0].tolist()])
if R.determinant() < 0: R[1] = -R[1]
aplica(v, Matrix.Rotation(math.radians(-9), 4, 'X') @ Rz(-90) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ R.to_4x4() @ Matrix.Translation(-Vector(c))); gx, gy, gh, gr = C['violao']; aplica(v, Matrix.Rotation(math.radians(gr), 4, 'Y')); poe(v, gx, gy, 0, gh, 2)
k = set(bpy.data.images); pj = importa('ed5e83bc3bf543f599db1ecb4c26cba0', ('Pole', 'Cable')); limpa(k, [(190, 438, 246, 514), (95, 626, 163, 668), (343, 342, 388, 397)])
for o in pj:
    if o.name.startswith('Lens'): o.matrix_world = Matrix.Translation((0, -.03, 0)) @ Matrix.Diagonal((1, 1.75, 1, 1)) @ Matrix.Translation((0, .03, 0)) @ o.matrix_world
aplica(pj, Matrix.Rotation(math.pi, 4, 'Y')); px, py, pr, pl = C['proj']; ps = poe(pj, px, py, pr + 180, pl)
lente = [o for o in pj if o.name.startswith('Lens')]; a, b = limites(lente); LC = Vector((a + b) / 2); D = Rz(pr) @ Vector((0, 1, 0)); LF = LC + D * (pl / .48 * .16)

# ---- cabo que escreve "Servi"
SERVI = [(1.75, 2.6), (1.3, 2.28), (.75, 2.3), (.32, 1.95), (.42, 1.5), (.85, 1.2), (1.18, .8), (1.05, .25), (.55, .02), (.05, .2), (-.4, .28), (-.62, .0), (-.35, -.36), (.4, -.42), (1.15, -.22), (1.7, .25), (2.2, .6), (2.42, .92), (2.2, 1.16), (1.9, 1.0), (1.78, .55), (1.98, .12), (2.4, .05), (2.75, .4),
 (3.0, 1.0), (3.14, 1.3), (3.27, 1.1), (3.5, 1.04), (3.72, 1.04), (3.8, .8), (3.76, .35), (3.92, .04), (4.2, .25), (4.42, .8), (4.56, 1.14), (4.72, .95), (4.93, .3), (5.1, -.02), (5.28, .3), (5.47, .85), (5.6, 1.2), (5.78, 1.14), (5.92, .84), (6.14, .8), (6.34, 1.02), (6.44, 1.16), (6.5, .9), (6.46, .4), (6.6, .06), (6.95, .08)]
W = 1 if largo else .93; LX = lambda x, y: ((x + .30 * y) * W, y * KY * W)  # leve itálico: compensa a câmera em diagonal
def catmull(P, n=16):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; t = [0]
        for u, w in ((a, b), (b, c), (c, d)): t.append(t[-1] + max(np.linalg.norm(w - u), 1e-3) ** .5)
        for s in np.linspace(t[1], t[2], n, endpoint=False):
            f = lambda p, q, i, j: (t[j] - s) / (t[j] - t[i]) * p + (s - t[i]) / (t[j] - t[i]) * q
            A1, A2, A3 = f(a, b, 0, 1), f(b, c, 1, 2), f(c, d, 2, 3); o.append(f(f(A1, A2, 0, 2), f(A2, A3, 1, 3), 1, 2))
    return np.array(o)
def cabo(P, r, m, zfim=None):
    p = catmull(P)[:, :2]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); z = np.full(len(p), r); j = np.exp(-.5 * (np.subtract.outer(L, L) / .055) ** 2); q0_, q1_ = p[0].copy(), p[-1].copy(); p = (j @ p) / j.sum(1)[:, None]; p[0], p[-1] = q0_, q1_
    for i in range(len(p)):
        d = np.linalg.norm(p[:i] - p[i], axis=1); k = np.where((d < r * 2.4) & (L[i] - L[:i] > 1.0))[0]
        if len(k): z[i] = r * 3.05
    g = lambda s: np.exp(-.5 * (np.subtract.outer(L, L) / s) ** 2); a = np.where(z > r * 1.5)[0]; j = g(.2); q = (j @ z) / j.sum(1); q[a] = np.maximum(q[a], r * 2.8); j = g(.1); q = (j @ q) / j.sum(1)
    if zfim: t = np.clip((L - L[-1] + .7) / .7, 0, 1); q = q + (zfim - r) * t * t * (3 - 2 * t)
    c = bpy.data.curves.new('cabo', 'CURVE'); c.dimensions = '3D'; sp = c.splines.new('POLY'); sp.points.add(len(p) - 1)
    for s, (x, y), h in zip(sp.points, p, q): s.co = (x, y, h, 1)
    c.bevel_depth = r; c.bevel_resolution = 8; o = bpy.data.objects.new('cabo', c); sc.collection.objects.link(o); sp.use_smooth = True; c.materials.append(m)
KY = 1.42; R0 = .058
verm = mat('capa', (.42, .006, .014), .5, coat=.05); preto = mat('borracha', (.012, .012, .013), .5); metal = mat('niquel', (.62, .61, .58), .28, 1)
mx, my, mr, ml = C['mic']; u = Vector((math.cos(math.radians(mr)), math.sin(math.radians(mr)))); cauda = Vector((mx, my)) - u * ml / 2; zr = ml / 25.9 * 4.0
def cil(p0, p1, r1, r2, m, bv=.015):
    d = p1 - p0; bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=d.length, location=(p0 + p1) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; q = o.modifiers.new('b', 'BEVEL'); q.width = bv; q.segments = 3; q.limit_method = 'ANGLE'; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=.6)
u3 = Vector((-u.x, -u.y, 0)); q0 = Vector((cauda.x, cauda.y, zr)); k = ml / 2.9; cil(q0 - u3 * .05 * k, q0 + u3 * .50 * k, .215 * k, .215 * k, metal, .03 * k); cil(q0 + u3 * .16 * k, q0 + u3 * .20 * k, .222 * k, .222 * k, preto, .005 * k); cil(q0 + u3 * .50 * k, q0 + u3 * .95 * k, .19 * k, .14 * k, preto, .02 * k)
fim = q0 + u3 * .9 * k; f1 = fim + u3 * .55
ax, ay = C['mesa'][:2]
P = [(ax - .2, ay + 1.7), (ax - 2.4, ay + 2.0), (ax - 4.6 if largo else 3.4, ay + 1.6 if largo else ay + .5), LX(2.4, 2.95)] + [LX(x, y) for x, y in SERVI]
P += [(7.5, .5), (8.6, .85), (9.9, .85), (11.0, .3), (11.35, -.7), (f1.x + .35, f1.y - .1)] if largo else [(6.95, .25), (7.3, -.3), (7.4, -1.4), (7.2, -2.55), (f1.x + .2, f1.y - .08)]
cabo(P + [(fim.x, fim.y)], R0, verm, zr)
cabo([(gx + 1.2, gy - .3), (gx + 1.9, gy - 1.4), (ax + 2.6, ay + 1.9), (ax + 1.2, ay + 2.0)], .045, preto)
tr = Vector((px, py)) - Vector((D.x, D.y)) * 1.1; cabo([(tr.x, tr.y), (tr.x - D.x * 1.2, tr.y - D.y * 1.2), (tr.x - 3, tr.y - .6), (tr.x - 7, tr.y - .1)], .045, preto)
# pingo do i: palheta
c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; sp = c.splines.new('NURBS'); q = [(-.24, .20), (0, .27), (.24, .20), (.23, .02), (.03, -.27), (-.03, -.27), (-.23, .02)]; sp.points.add(6)
for a, (x, y) in zip(sp.points, q): a.co = (x, y, 0, 1)
sp.use_cyclic_u = True; sp.order_u = 3; sp.resolution_u = 12; c.extrude = .015; c.bevel_depth = .012; o = bpy.data.objects.new('p', c); sc.collection.objects.link(o); o.location = (*LX(6.58, 1.56), .03); o.rotation_euler = (0, 0, -.35); o.scale = (.72, .9, 1); c.materials.append(mat('palheta', (.82, .74, .55), .22, coat=.6))
# fita de papel no chão
def imagem(arq, forca=0):
    m = mat(arq, (1, 1, 1), .75); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{os.path.abspath(tex)}/{arq}.png'); b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); return m, nt, t, b
fx, fy, fl, fr = C['fita']; h = fl * .13 * 1.0; m, *_ = imagem('fita'); o = quad('fita', [(-fl / 2, -h * .75, 0), (fl / 2, -h * .75, 0), (fl / 2, h * .75, 0), (-fl / 2, h * .75, 0)], m); o.location = (fx, fy, .012); o.rotation_euler = (0, 0, math.radians(fr))
# projeção na parede: luz do slide somada ao reboco
sx, sw, sh, sz = C['slide']; m = bpy.data.materials.new('projecao'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{os.path.abspath(tex)}/slide-{fmt}.png'); e = N('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.35
co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sw / 9, sh / 9, 1); g = N('ShaderNodeTexImage'); g.image = bpy.data.images.load(f'{mod}/tex/painted_plaster_wall_diff_1k.jpg'); L(co.outputs['UV'], mp.inputs['Vector']); L(mp.outputs['Vector'], g.inputs['Vector'])
bw = N('ShaderNodeRGBToBW'); L(g.outputs['Color'], bw.inputs[0]); mr_ = N('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = .25; mr_.inputs['From Max'].default_value = .5; mr_.inputs['To Min'].default_value = .82; mr_.inputs['To Max'].default_value = 1.04; L(bw.outputs[0], mr_.inputs['Value'])
x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(t.outputs['Color'], x.inputs['A']); L(mr_.outputs[0], x.inputs['B']); L(x.outputs['Result'], e.inputs['Color']); s = N('ShaderNodeOutputMaterial'); L(e.outputs[0], s.inputs[0])
S4 = [(sx - sw / 2, Y - .02, sz), (sx + sw / 2, Y - .02, sz), (sx + sw / 2, Y - .02, sz + sh), (sx - sw / 2, Y - .02, sz + sh)]; quad('slide', S4, m)
# feixe
m = bpy.data.materials.new('feixe'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; at = N('ShaderNodeVertexColor'); at.layer_name = 'c'; e = N('ShaderNodeEmission'); e.inputs[0].default_value = (1, .93, .78, 1); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .34; L(at.outputs['Color'], k.inputs[0]); L(k.outputs[0], e.inputs[1]); tr_ = N('ShaderNodeBsdfTransparent'); ad = N('ShaderNodeAddShader'); L(e.outputs[0], ad.inputs[0]); L(tr_.outputs[0], ad.inputs[1]); s = N('ShaderNodeOutputMaterial'); L(ad.outputs[0], s.inputs[0])
n = 24; vs = []; fs = []; lado = Vector((D.y, -D.x, 0)) * .16; cima = Vector((0, 0, .16)); q4 = [LF - lado - cima, LF + lado - cima, LF + lado + cima, LF - lado + cima]
for i in range(n + 1): vs += [q4[j].lerp(Vector(S4[j]), i / n) for j in range(4)]
for i in range(n): fs += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
me = bpy.data.meshes.new('f'); me.from_pydata(vs, [], fs); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
for i in range(len(vs)): f = (1 - (i // 4) / n) ** 5; ca.data[i].color = (f, f, f, 1)
o = bpy.data.objects.new('f', me); sc.collection.objects.link(o); me.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False
bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=LF - D * .06); o = bpy.context.object; o.data.materials.append(mat('luz', (1, .95, .85), emi=14))
# ---- luz: janela lateral (sol) + ambiente fotografado
def area(loc, alvo, w, cor, tam):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = w; d.color = cor; d.size = tam; o = bpy.data.objects.new('a', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-9, -9, 11), (4, 1.5, 0), 4600, (1, .80, .56), .9); area((14, -8, 10), (5, 2, 0), 260, (.80, .90, 1), 6)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/studiolights/world/interior.exr')); nt.links.new(t.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .30
# caixilho da janela: recorta o sol
O = Vector((-9, -9, 11)); A = (Vector((4, 1.5, 0)) - O).normalized(); e1 = A.cross(Vector((0, 0, 1))).normalized(); e2 = e1.cross(A)
for d, w_, h_ in ((-2.3, .7, 9), (0, .26, 9), (2.3, .5, 9)):
    ce = O + A * 5.5 + e1 * d; o = quad('g', [ce + e1 * (w_ / 2 * i) + e2 * (h_ / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], preto); o.visible_camera = False
ce = O + A * 5.5 + e2 * .5; o = quad('g', [ce + e1 * (4 * i) + e2 * (.12 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], preto); o.visible_camera = False
# ---- câmera em diagonal
tx, ty, tz, dist, el, az, lente_mm = C['cam']; el, az = math.radians(el), math.radians(az); cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; cam.lens = lente_mm; cam.sensor_fit = 'HORIZONTAL' if largo else 'VERTICAL'; cam.sensor_height = 36
T = Vector((tx, ty, tz)); c.location = T + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist; c.rotation_euler = (T - c.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = (c.location - Vector((3.2, 1.5, 0))).length; cam.dof.aperture_fstop = .5
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if largo else (1080, 1350); sc.render.resolution_percentage = escala; sc.render.engine = 'CYCLES'; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
sc.render.filepath = os.path.abspath(saida); bpy.ops.render.render(write_still=True)
