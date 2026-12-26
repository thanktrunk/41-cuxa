"""Phối cảnh khu thay đồ.  uv run --python 3.13 --with bpy python -B noi-that/render_thay_do.py <thư mục bep-3d> [scale] [samples]
Dùng lại core.py, materials.py và texture của bep-3d."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(sys.argv[1], 'src')
import importlib.util
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
D = load('design', os.path.join(HERE, 'spec.py')); sys.path.insert(0, LIB)
import bpy, core, materials
from core import box, cyl, prism, P, MM
SC = float(sys.argv[2]) if len(sys.argv) > 2 else .5; SA = int(sys.argv[3]) if len(sys.argv) > 3 else 64
core.reset(); materials.setup(); core.set_collection('ThayDo'); rnd = random.Random(4)
def flat(r, c, ro=.8):
    b = materials._p(core.mat(r)); b.inputs['Base Color'].default_value = materials.srgb(c); b.inputs['Roughness'].default_value = ro
CL = dict(c1='#E9E3D8', c2='#97A096', c3='#39434B', c4='#C9B9A2', c5='#A38473', c6='#7F8A93', c7='#F4F2ED', c8='#54483F')
for k, v in CL.items(): flat(k, v, .9)
flat('bronze', '#8F7350', .35); materials._p(core.mat('bronze')).inputs['Metallic'].default_value = .85
flat('linen', '#E6DFD2', .95); flat('basket', '#A8967C', .9)
m = materials._p(core.mat('mirror')); m.inputs['Metallic'].default_value = 1; m.inputs['Roughness'].default_value = .01; m.inputs['Base Color'].default_value = (.93, .94, .94, 1)
W, O, WH = 'wall', 'oak', 'white_matte'; T, K, H, C = D.T, D.KICK, D.TOP, D.CEIL
ceil = []
def panel(n, x, y, z, r=O, g='y'): return box(n, x, y, z, r, 1, grain=g)
# ---- vỏ phòng
box('san', (-100, 5000), (-50, 0), (-100, 3400), 'floor', 0)
ceil.append(box('tran', (-100, 5000), (C, C+60), (-100, 3400), 'ceiling', 0))
box('t_trong', (-100, 5000), (0, C), (-100, 0), W, 0); box('t_trai', (-100, 0), (0, C), (0, 1500), W, 0)
front = [box('t_guong', (-100, 970), (0, C), D.WALL_Z, W, 0)]
front.append(box('t_cua', (870, 970), (0, C), (1600, 1900), W, 0)); box('cot', D.COLUMN['x'], (0, C), D.COLUMN['z'], W, 0)
# ---- khung tủ: thân, chân, nóc, tủ kho trên
def case(n, x, z, face):
    box(n+'_chan', (x[0]+(0 if face != '-x' else 40), x[1]-(40 if face == '+x' else 0)), (0, K), (z[0], z[1]-(40 if face == '+z' else 0)), O, 0, grain='x')
    panel(n+'_day', x, (K, K+T), z, g='x'); panel(n+'_noc', x, (H-T, H), z, g='x')
def loft(n, x, z, face, parts):
    a = z if face != '+z' else x; s = (a[1]-a[0])/parts
    for i in range(parts):
        q = (a[0]+i*s+1.5, a[0]+(i+1)*s-1.5); y = (H+2, D.LOFT)
        if face == '+z': box(f'{n}_c{i}', q, y, (z[1]-20, z[1]), WH, 1)
        elif face == '+x': box(f'{n}_c{i}', (x[1]-20, x[1]), y, q, WH, 1)
        else: box(f'{n}_c{i}', (x[0], x[0]+20), y, q, WH, 1)
    box(n+'_nep', (x[0]+(5 if face == '-x' else 0), x[1]-(5 if face == '+x' else 0)), (D.LOFT, C), (z[0], z[1]-(5 if face == '+z' else 0)), WH, 0)
def led(x, y, z): box(f'led{x[0]}{y}{z[0]}', x, (y-6, y), z, 'led_warm', 0, bake='none')
def hang(x0, x1, y, z, axis, long=False, dens=.62):
    p = x0+45
    while p < x1-45:
        t = rnd.uniform(16, 34); h = rnd.uniform(1000, 1400) if long else rnd.uniform(600, 780); w = rnd.uniform(200, 235); r = rnd.choice(list(CL)); top = y-55
        prof = [(-w, top-h), (w, top-h), (w*.96, top-70), (45, top), (-45, top), (-w*.96, top-70)]
        if axis == 'x': prism(f'ao{p:.0f}{y}{z}', [(z+a, b) for a, b in prof], 'x', p, p+t, r, 4)
        else: prism(f'ao{p:.0f}{y}{z}', [(z+a, b) for a, b in prof], 'z', p, p+t, r, 4)
        c = (p+t/2, y-55, z) if axis == 'x' else (z, y-55, p+t/2); cyl(f'moc{p:.0f}{y}{z}', c, 2.5, 60, 'steel_dark', seg=8)
        p += t+rnd.uniform(14, 40)/dens*.62
def stack(x, y, z, n, depth='x'):
    for i in range(n):
        h = rnd.uniform(26, 38); j = rnd.uniform(-6, 6); box(f'gap{x}{y}{z}{i}', (x-120+j, x+120+j), (y, y+h), (z-150+j, z+150+j), rnd.choice(list(CL)), 12, seg=3); y += h+1
def bask(x, y, z, w, d, h): box(f'gio{x}{y}{z}', (x-w/2, x+w/2), (y, y+h), (z-d/2, z+d/2), 'basket', 14, seg=3)
# ---- T2 treo 2 tầng suốt tường
x, zf = D.T2['x'], D.T2['z']; z = (0, zf[1]-D.TRACK); case('T2', (0, 1960), z, '+z'); loft('T2L', x, zf, '+z', 4)
DO = {}      # phần chuyển động: tên -> (các khối, hướng, quãng trượt)
flat('voan', '#F0EADF', .95); materials._p(core.mat('voan')).inputs['Alpha'].default_value = .86
def rem(n, a, b, folds, amp):
    """Một tấm rèm T2 từ x = a đến b."""
    N = folds*10; pts = [(a+(b-a)*i/N, D.CURTAIN_Z+amp*(1+.25*math.sin(i*.13))*math.sin(i*2*math.pi/10)) for i in range(N+1)]
    return prism(n, pts+[(p, q+2.5) for p, q in reversed(pts)], 'y', *D.CURTAIN_Y, 'voan', auto_angle=80)
S = D.CURTAIN_STACK; REM = {'dong': [rem('rd1', 4, 933, 15, 17), rem('rd2', 937, 1864, 15, 17)], 'mo': [rem('rm1', 4, S, 8, 30), rem('rm2', 1866-S, 1864, 8, 30)]}
MT = {'rem': [], 'kinh': [box('ray2k', (0, 1870), (80, 86), (605, 680), 'bronze', 0)], 'go': [box('ray2g', (0, 1870), (80, 86), (605, 680), 'bronze', 0)]}      # khối riêng của từng phương án
for n, (a, b), dz, sl in (('2a', D.T2_DOORS[0], (652, 677), 1), ('2b', D.T2_DOORS[1], (610, 635), -1)):
    F, (y0, y1), g = D.FRAME, D.DOOR_Y, sum(dz)/2; sl *= D.T2_DOORS[1][0]-D.T2_DOORS[0][0]; hx = a+45 if n == '2a' else b-45
    k = [box(f'k{n}l', (a, a+F), (y0, y1), dz, 'bronze', 1.5), box(f'k{n}r', (b-F, b), (y0, y1), dz, 'bronze', 1.5), box(f'k{n}d', (a+F, b-F), (y0, y0+F), dz, 'bronze', 1.5), box(f'k{n}t', (a+F, b-F), (y1-F, y1), dz, 'bronze', 1.5), box(f'k{n}g', (a+F, b-F), (y0+F, y1-F), (g-D.GLASS/2, g+D.GLASS/2), 'glass_clear', 0)]
    w = [box(f'g{n}', (a, b), (y0, y1), dz, O, 1.5, grain='y'), box(f'g{n}n', (hx-14, hx+14), (1000, 1240), (dz[1]-2, dz[1]+1.5), 'brass', 1)]
    DO['kinh'+n], DO['go'+n] = (k, 'x', sl), (w, 'x', sl); MT['kinh'] += k; MT['go'] += w
for n, (a, b), xx in (('1b', D.T1_DOORS[1], (1873, 1898)), ('1a', D.T1_DOORS[0], (1915, 1940))):
    hz = b-45 if n == '1b' else a+45; DO[n] = ([box('c'+n, xx, D.T1_DOOR_Y, (a, b), O, 1.5, grain='y'), box('tn'+n, (xx[0]-1.5, xx[0]+2), (1050, 1290), (hz-14, hz+14), 'brass', 1)], 'z', (-1 if n == '1b' else 1)*(D.T1_DOORS[1][0]-D.T1_DOORS[0][0]))
for n, xx, zz in (('2', (0, 1870), (590, 680)), ('1', (1870, 1960), (680, 1600))):
    box('de'+n, xx, (0, 80), zz, O, 0, grain='x'); box('ray_t'+n, xx, (2165, 2200), zz, WH, 0)
box('tru_goc', (1870.5, 1960), (0, H), (590, 679.5), O, .5); box('T1dau', (1870, 1960), (0, D.LOFT), (1600-T, 1600), O, .5)
box('nap', (1870, 2470), (D.LOFT, C), (0, 680), WH, 0)
box('ocot', (390, 610), (K, H), (0, 108), O, 0); box('T2lung', (0, 2470), (K, H), (0, 8), O, 0); mv = D.T2_MID
panel('T2p0', (0, T), (K, H), z); panel('T2v', (mv-T/2, mv+T/2), (K, H), z)
for n, (p, q) in enumerate(((T, mv-T/2), (mv+T/2, 2470-T))):
    e = min(q, 1870); panel(f'T2m{n}', (p, q), (D.MID_SHELF, D.MID_SHELF+T), z, g='x')
    for y in (D.RAIL_LOW, D.RAIL_HIGH): cyl(f'thanh{n}{y}', (p, y, D.RAIL_Z), 12, q-p, 'brass', axis='x'); hang(p, q-20, y, D.RAIL_Z, 'x', dens=.8)
    for y in (H-T, D.MID_SHELF): led((p+20, e-20), y, (z[1]-60, z[1]-50))
# ---- T1 tủ vách
xf, z = D.T1['x'], D.T1['z']; x = (xf[0]+D.TRACK, xf[1]); case('T1', x, (0, z[1]), '-x'); loft('T1L', xf, z, '-x', 2); box('T1lung', (x[1]-T, x[1]), (0, D.LOFT), (0, z[1]), O, 0)
m1 = D.T1_Z[1]; X1 = (1892, x[1]); YT = D.T1_TOP
panel('T1v1', x, (0, D.LOFT), (z[1]-T, z[1])); panel('T1v0', X1, (K, H), (z[0], z[0]+T)); panel('T1vg', X1, (K, YT-T), (m1-T/2, m1+T/2))
panel('T1km', (1870, x[1]), (YT-T, YT), (z[0], z[1]-T), g='z'); [box(f'ray_d{q}', (q-3, q+3), (YT, YT+5), (z[0], z[1]-T), 'bronze', 0) for q in (1885, 1927)]
core.tube('tz', [(D.RAIL_X, D.RAIL_HIGH, z[0]+T), (D.RAIL_X, D.RAIL_HIGH, z[1]-T-1)], 12, 'brass'); hang(z[0]+30, z[1]-30, D.RAIL_HIGH, D.RAIL_X, 'z', True)
led((1966, 1976), H-T, (z[0]+30, z[1]-30))
for c, (p, q) in enumerate(((z[0], m1), (m1, z[1]-T))):
    for r, (y0, y1) in enumerate(zip(D.T1_DRAWER, D.T1_DRAWER[1:])):
        i0, i1 = p+(T if c == 0 else T/2)+13, q-(T/2 if c == 0 else 0)-13; bx = lambda k, xx, yy, zz: box(f'nk{c}{r}{k}', xx, yy, zz, O, 0)
        DO[f'k{c}{r}'] = ([box(f'nk{c}{r}', (1870, 1890), (y0+3, y1-22), (p+1.5, q-1.5), O, 1.5, grain='z'), bx('d', (1890, 2390), (y0+14, y0+24), (i0, i1)), bx('l', (1890, 2390), (y0+24, y1-45), (i0, i0+12)), bx('r', (1890, 2390), (y0+24, y1-45), (i1-12, i1)), bx('s', (2378, 2390), (y0+24, y1-45), (i0, i1)),
            box(f'nk{c}{r}o', (1910, 2370), (y0+24, y1-70), (i0+20, i1-20), rnd.choice(list(CL)), 14, seg=3)], 'x', -300)
# ---- gương, rèm, đèn
M = D.MIRROR; box('guong', (6, 10), M['y'], M['z'], 'mirror', 0)
for n, y, zz in (('d', (M['y'][0]-12, M['y'][0]), (M['z'][0]-12, M['z'][1]+12)), ('t', (M['y'][1], M['y'][1]+12), (M['z'][0]-12, M['z'][1]+12)), ('l', M['y'], (M['z'][0]-12, M['z'][0])), ('r', M['y'], (M['z'][1], M['z'][1]+12))): box('vien'+n, (0, 16), y, zz, 'brass', 1)
Hk = D.HOOKS; front.append(box('movan', Hk['x'], (Hk['y']-40, Hk['y']+40), (1482, 1500), O, 2, grain='x'))
for i in range(Hk['n']): front.append(cyl(f'mk{i}', (Hk['x'][0]+60+i*(Hk['x'][1]-Hk['x'][0]-120)/(Hk['n']-1), Hk['y'], 1430), 9, 55, 'brass', axis='z'))
nn = 60; cw = [(1885+i*2.8, 1650+20*math.sin(i*.75)) for i in range(nn+1)]
cur = prism('rem', cw+[(p, q+3) for p, q in reversed(cw)], 'y', 15, C-20, 'linen', auto_angle=80); front.append(cur)
def area(n, at, look, sx, sy, w, col=(1, .94, .86)):
    l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx*MM, sy*MM, w, col
    o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = P(*at); o.rotation_euler = (P(*look)-P(*at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False
w = bpy.data.worlds.new('w'); s = bpy.context.scene; s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.95, .97, 1, 1); bg.inputs[1].default_value = .7
area('tran', (1135, 2880, 1050), (1135, 0, 1050), 1200, 600, 28); area('ngoai', (1500, 2300, 3300), (1300, 1100, 300), 1800, 1500, 34, (1, .97, .93)); area('tu1', (1420, D.TOP-30, 500), (1420, 0, 250), 800, 30, 5); area('tu2', (1420, D.MID_SHELF-10, 500), (1420, 0, 250), 800, 30, 4); area('t1', (1990, D.TOP-30, 1140), (2200, 0, 1100), 30, 900, 5); area('tu3', (450, D.TOP-30, 500), (450, 0, 250), 800, 30, 5); area('tu4', (450, D.MID_SHELF-10, 500), (450, 0, 250), 800, 30, 4); area('guong', (500, 2700, 1050), (0, 1200, 1050), 500, 500, 8)
materials.tune_for_render(); core.use_gpu(s); s.cycles.samples = SA; s.cycles.max_bounces = 8; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .05
def shot(name, pos, look, lens, size, cut=False):
    for o in ceil+front: o.hide_render = cut
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); s.collection.objects.link(o); s.camera = o; c.lens = lens; c.clip_start = .02
    o.location = P(*pos); d = P(*look)-P(*pos)
    if not cut:
        q = d.copy(); q.z = 0; o.rotation_euler = q.to_track_quat('-Z', 'Y').to_euler(); c.shift_y = d.z/q.length*lens/36*(1 if size[0] >= size[1] else size[0]/size[1])
    else: o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = int(SC*100); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
    s.render.filepath = os.path.join(HERE, name+'.jpg'); bpy.ops.render.render(write_still=True)
def state(mo, mt, rem_mo=False):
    for k, obs in MT.items():
        for o in obs: o.hide_render = k != mt
    for k, obs in REM.items():
        for o in obs: o.hide_render = mt != 'rem' or (k == 'mo') != rem_mo
    for n, (obs, ax, d) in DO.items():
        for o in obs:
            v = d*MM if n in mo else 0
            if ax == 'x': o.location.x = v
            else: o.location.y = -v
E = ((1640, 1400, 2250), (980, 1290, 0), 19, (1700, 1300)); F = ((130, 1400, 1240), (1870, 1130, 1060), 17, (1700, 1300))
ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else None
for name, st, a in (('thay-do-1-kinh-dong', ((), 'kinh'), E), ('thay-do-1-kinh-mo', (('kinh2b',), 'kinh'), E), ('thay-do-2-rem-dong', ((), 'rem'), E), ('thay-do-2-rem-mo', ((), 'rem', True), E),
    ('thay-do-3-go-dong', ((), 'go'), E), ('thay-do-3-go-mo', (('go2b',), 'go'), E), ('thay-do-t1', (('1b', 'k02'), 'rem'), F), ('thay-do-tu-tren', (('1a', 'k12'), 'rem', True), ((1500, 5600, 4000), (1230, 900, 720), 40, (1700, 1300), True))):
    if not ONLY or name in ONLY: state(*st); shot(name, *a)
