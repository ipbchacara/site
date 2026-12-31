# Maquete de papel: um sol com exatamente 365 raios nascendo atrás das montanhas. Requer: pip install bpy fonttools (Python 3.13).
# Uso: python cena.py saida.png LARGURA ALTURA AMOSTRAS
import bpy, math, os, random, sys
from mathutils import Vector, noise
out, W, H, S = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
random.seed(2027)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
def papel(nome, cor, transl=.5, grao=70):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o = n.new('ShaderNodeOutputMaterial'); mix = n.new('ShaderNodeMixShader')
    d = n.new('ShaderNodeBsdfDiffuse'); t = n.new('ShaderNodeBsdfTranslucent')
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = grao; nz.inputs['Detail'].default_value = 8
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .06; b.inputs['Distance'].default_value = .02
    mp = n.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = .3; mp.inputs['From Max'].default_value = .7; mp.inputs['To Min'].default_value = .97; mp.inputs['To Max'].default_value = 1.03
    hv = n.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = lin(cor)
    l.new(tc.outputs['Object'], nz.inputs['Vector']); l.new(nz.outputs[0], b.inputs['Height']); l.new(nz.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], hv.inputs['Value'])
    for x in (d, t): l.new(hv.outputs[0], x.inputs['Color']); l.new(b.outputs[0], x.inputs['Normal'])
    mix.inputs[0].default_value = transl
    l.new(d.outputs[0], mix.inputs[1]); l.new(t.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], o.inputs[0])
    return m
def objeto(nome, v, f, mat):
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); return o

# câmera
CAM = Vector((0, 0, 3.3)); LENTE = 36/(2*.43)   # meia largura = .43*d
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.sensor_fit = 'HORIZONTAL'; cam.lens = LENTE; co.location = CAM; co.rotation_euler = (math.radians(90), 0, 0)
cam.shift_y = .14 if H/W < 1.5 else .10
cam.dof.use_dof = True; cam.dof.focus_distance = 13; cam.dof.aperture_fstop = .9
meia_v = .43*H/W; base = meia_v - 2*.43*cam.shift_y    # tangente do limite inferior

hp = H/W/2 + cam.shift_y   # altura do horizonte, em larguras de quadro

# céu: folhas recortadas em volta do sol
SX, SZ = 0, 1.2
ceu = [('B81F45', 5.6), ('FFAE58', 7.5), ('FF8248', 9.6), ('EE5A50', 11.9), ('CB4470', 14.4), ('8F3D86', 17.1), ('5A3A8C', 20.0), ('39307A', 23.2)]
for i, (c, r) in enumerate(ceu):
    if i in (1, 2, 3): continue
    yy = 50 - i*1.5; N = 360; vv = []; ff = []; fase = random.random()*50
    for a in range(N):
        t = 2*math.pi*a/N
        rr = r + .16*noise.noise(Vector((math.cos(t)*2.2+fase, math.sin(t)*2.2, i)))*(1+i*.22)
        vv += [(SX+rr*math.cos(t), 0, SZ+rr*math.sin(t)), (SX+75*math.cos(t), 0, SZ+75*math.sin(t))]
    for a in range(N):
        b = (a+1) % N; ff.append((2*a, 2*a+1, 2*b+1, 2*b))
    o = objeto('ceu', vv, ff, papel('ceu%d' % i, c, .35, 5)); o.location.y = yy
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .1
    # luz entre as folhas
    ld = bpy.data.lights.new('l', 'POINT'); ld.energy = [1500, 1300, 1200, 1100, 1000, 800, 600, 400][i]; ld.color = (1, .62, .32); ld.shadow_soft_size = 1.2
    lo = bpy.data.objects.new('l', ld); lo.location = (SX, yy-3.2, SZ+1.0); sc.collection.objects.link(lo); lo.visible_camera = False
    lo.hide_render = i >= 4

# o sol de amanhã: a mesma peça, gigante
def brilho(m, cor, f):
    n, l = m.node_tree.nodes, m.node_tree.links
    out = [x for x in n if x.type == 'OUTPUT_MATERIAL'][0]; ant = out.inputs[0].links[0].from_socket
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = lin(cor); e.inputs[1].default_value = f
    ad = n.new('ShaderNodeAddShader'); l.new(ant, ad.inputs[0]); l.new(e.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], out.inputs[0]); return m
o = objeto('sol', [(6.9*math.cos(2*math.pi*a/180), 0, 6.9*math.sin(2*math.pi*a/180)) for a in range(180)], [tuple(range(180))], brilho(papel('sol', 'FFBE2E', .2), 'FFA51E', .42)); o.location = (SX, 43.6, SZ)
o.modifiers.new('s', 'SOLIDIFY').thickness = .12
# 365 raios = 365 manhãs
tons = [brilho(papel('r%d' % i, c, .2), c, .12) for i, c in enumerate(['FFD976', 'FFB62E', 'FF8A1F', 'FFF0C4'])]
for k in range(365):
    t = math.radians(4 + 172*(k+.5)/365); cam3 = k % 3
    R = [13.4, 11.7, 9.9][cam3] + random.uniform(-1.2, .5); w0 = [.095, .08, .07][cam3]
    ux, uz = math.cos(t), math.sin(t); px, pz = -uz, ux
    v4 = [(6.2*ux+px*w0*.55, 0, 6.2*uz+pz*w0*.55), (R*ux+px*w0, 0, R*uz+pz*w0), ((R+.12)*ux, 0, (R+.12)*uz), (R*ux-px*w0, 0, R*uz-pz*w0), (6.2*ux-px*w0*.55, 0, 6.2*uz-pz*w0*.55)]
    o = objeto('raio', v4, [(0, 1, 2, 3, 4)], tons[[2, 1, 0][cam3] if random.random() > .18 else 3]); o.location = (SX, 45.0-.4*cam3+random.uniform(-.1, .1), SZ)
print('RAIOS', len([o for o in bpy.data.objects if o.name.startswith('raio')]))

# montanhas: folhas recortadas, da mais distante à mais próxima
e = 1 if H/W < 1.5 else 1.35
for i, (cor, d, px, amp) in enumerate([('F2694A', 39, 24, 9), ('D8406A', 34, 80, 62), ('A33A86', 29, 150, 70), ('6E3A96', 24, 232, 62), ('43307E', 19, 318, 34)]):
    u = .86*d; N = 300; vv = []; fase = random.random()*90
    for a in range(N+1):
        X = -1.0+2*a/N
        alto = px*e + amp*2.0*noise.noise(Vector((X*2.1+fase, i*3.1, 0))) + amp*.5*noise.noise(Vector((X*6+fase, i, 4)))
        vv += [(X*u*.7, 0, CAM.z-(alto/1080)*u), (X*u*.7, 0, CAM.z-1.3*u)]
    o = objeto('monte', vv, [(2*a, 2*a+2, 2*a+3, 2*a+1) for a in range(N)], papel('mt%d' % i, cor, .25)); o.location.y = d
    o.modifiers.new('s', 'SOLIDIFY').thickness = .1

# letras recortadas
from fontTools.ttLib import TTFont
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fraunces-600.ttf"); ft = TTFont(FT); cm = ft.getBestCmap(); hm = ft['hmtx']; upm = ft['head'].unitsPerEm
fonte = bpy.data.fonts.load(FT)
def letra(ch, em, mat, loc, ang):
    c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.font = fonte; c.size = em; c.extrude = .05; c.materials.append(mat)
    o = bpy.data.objects.new('t', c); o.location = loc; o.rotation_euler = (math.pi/2, ang, 0); sc.collection.objects.link(o); return o
def escala():  # tamanho real do em no Blender
    o = letra('H', 1, None, (0, 0, 0), 0); bpy.context.view_layer.update(); w = o.dimensions.x
    g = ft['glyf'][cm[ord('H')]]; bpy.data.objects.remove(o); return w/((g.xMax-g.xMin)/upm)
K = escala()
def arco(txt, raio, em, y, mat):
    adv = [hm[cm[ord(c)]][0]/upm*em*K for c in txt]; tot = sum(adv); s0 = -tot/2
    print('ARCO', txt, 'graus', math.degrees(tot/raio))
    for c, a in zip(txt, adv):
        th = (s0+a/2)/raio; s0 += a
        if c == ' ': continue
        cx, cz = SX+raio*math.sin(th), SZ+raio*math.cos(th)
        letra(c, em, mat, (cx-a/2*math.cos(th), y, cz+a/2*math.sin(th)), th)
creme = brilho(papel('creme', 'FFF3DC', .1), 'FFEFD0', .28)
ouro = brilho(papel('ouro', 'FFD257', .1), 'FFC02E', .32)
arco('365 manhãs de misericórdia', 21.1, 3.0, 40.75, creme)
arco('e amanhã tem mais', 18.0, 2.9, 42.25, ouro)
t = letra('2027', 4.3, papel('ameixa', '6A1B4D', 0), (0, 43.35, SZ+1.9), 0); t.data.align_x = 'CENTER'

# contraluz rasante
def area(loc, alvo, tam, en, cor):
    d = bpy.data.lights.new('a', 'AREA'); d.size = tam; d.energy = en; d.color = cor
    o = bpy.data.objects.new('a', d); o.location = loc; o.rotation_euler = (Vector(alvo)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_camera = False
area((-16, 4, 22), (2, 28, 0), 3, 11000, (1, .8, .85))
area((-17, 25, 27), (3, 46, 9), 3, 17000, (1, .86, .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .10, .30, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8

sc.render.engine = 'CYCLES'; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.45
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
