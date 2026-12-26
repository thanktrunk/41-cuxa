"""Thiết bị: tủ lạnh, bếp gas âm, máy hút mùi kính cong, chậu rửa đôi, vòi. Toạ độ mm theo spec.py."""
import bpy, bmesh, math
from mathutils import Vector
import core, spec as S
from core import P, MM, mat, pivot, set_collection

# ---------------------------------------------------------------- vật liệu riêng
def split_front(src, dst):
    """Tách các mặt trước (hướng ra phòng, nằm ngoài cùng) thành vật riêng bake='open'."""
    o = bpy.data.objects[src]; q = o.copy(); q.data = o.data.copy(); q.name = dst; o.users_collection[0].objects.link(q); q['bake'] = 'open'
    y = min(v.co.y for v in o.data.vertices)
    for ob, front in ((o, False), (q, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.normal.y < -.99 and f.calc_center_median().y < y+.002) != front], context='FACES'); bm.to_mesh(ob.data); bm.free()

def setup_extra():
    """Vai trò vật liệu chỉ dùng trong file này (gọi nhiều lần không sao)."""
    from materials import srgb
    def p(role, col, rough, **kw):
        b = next(n for n in mat(role).node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = srgb(col); b.inputs['Roughness'].default_value = rough
        for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    p('fridge_liner', '#F4F5F5', .30)
    p('fridge_gasket', '#B4B3AF', .65)
    p('fridge_crisper', '#F7FAFB', .30, Transmission_Weight=.35, IOR=1.2)
    p('fridge_led', '#000000', .5, Emission_Color=srgb('#FFF4E4'), Emission_Strength=10.0)

# ---------------------------------------------------------------- dựng hình
def outline(u0, u1, v0, v1, r, n=6, m=1):
    """Chữ nhật bo góc, số điểm cố định 4*(n+m) để nối các vòng. r: 1 số hoặc (u1v0, u1v1, u0v1, u0v0)."""
    r = [max(q, .02) for q in (r if isinstance(r, (tuple, list)) else (r,)*4)]
    cs = ((u1-r[0], v0+r[0], -90), (u1-r[1], v1-r[1], 0), (u0+r[2], v1-r[2], 90), (u0+r[3], v0+r[3], 180))
    out = []
    for i, (cu, cv, a) in enumerate(cs):
        a1 = core.arc(cu, cv, r[i], a, a+90, n); out += a1
        nu, nv, na = cs[(i+1) % 4]; q = core.arc(nu, nv, r[(i+1) % 4], na, na+90, n)[0]
        out += [(a1[-1][0]+(q[0]-a1[-1][0])*k/m, a1[-1][1]+(q[1]-a1[-1][1])*k/m) for k in range(1, m)]
    return out

METAL = ('steel', 'steel_dark', 'chrome', 'brass')
AX = {'y': lambda u, v, t: (u, t, v), 'z': lambda u, v, t: (u, v, t), 'x': lambda u, v, t: (t, v, u)}

class Part:
    """Gom nhiều khối cùng vật liệu vào 1 mesh. Mọi khối đều kín nên pháp tuyến luôn hướng ra ngoài."""
    def __init__(self): self.bm = bmesh.new()

    def loft(self, rings, caps=True, loop=False):
        """Nối các vòng điểm (x,y,z) mm cùng số đỉnh."""
        bm = self.bm; R = [[bm.verts.new(P(*p)) for p in r] for r in rings]; n = len(R[0])
        for a, b in list(zip(R, R[1:])) + ([(R[-1], R[0])] if loop else []):
            for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
        if caps and not loop: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
        return self

    def soft(self, u, v, t, r=1, b=1, axis='y', k=2, n=5):
        """Khối bo tròn: tiết diện chữ nhật bo góc r trong mặt (u,v), đùn theo axis, mép 2 đầu bo b (hoặc (b0,b1))."""
        b0, b1 = b if isinstance(b, tuple) else (b, b); f = AX[axis]; t0, t1 = t; pr = []
        rr = r if isinstance(r, (tuple, list)) else (r,)*4
        q = lambda b, i: (b*(1-math.sin(math.pi/2*i/k)), b*(1-math.cos(math.pi/2*i/k)))
        pr += [(t0+q(b0, i)[1], q(b0, i)[0]) for i in range(k+1)] if b0 else [(t0, 0)]
        pr += [(t1-q(b1, i)[1], q(b1, i)[0]) for i in range(k, -1, -1)] if b1 else [(t1, 0)]
        return self.loft([[f(a, c, h) for a, c in outline(u[0]+i, u[1]-i, v[0]+i, v[1]-i, [x-i for x in rr], n)] for h, i in pr])

    def plate(self, poly, t, axis='y', holes=(), depth=None):
        """Tấm đùn có lỗ. depth: lỗ mù sâu tới toạ độ này (tính từ mặt t[1]); None = lỗ suốt."""
        bm = self.bm; f = AX[axis]; new = lambda pts, h: [bm.verts.new(P(*f(*p, h))) for p in pts]
        ring = lambda vs: [bm.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
        def wall(a, b):
            for i in range(len(a)): bm.faces.new((a[i], a[(i+1) % len(a)], b[(i+1) % len(a)], b[i]))
        top = new(poly, t[1]); bot = new(poly, t[0]); ht = [new(h, t[1]) for h in holes]
        hb = [new(h, t[0] if depth is None else depth) for h in holes]
        def fill(loops):
            if len(loops) == 1: bm.faces.new(loops[0]); return
            bmesh.ops.triangle_fill(bm, edges=[e for l in loops for e in ring(l)], use_beauty=True, use_dissolve=False)
        fill([top]+ht); fill([bot]+(hb if depth is None else []))
        if depth is not None:
            for h in hb: bm.faces.new(h)
        wall(top, bot)
        for a, b in zip(ht, hb): wall(a, b)
        return self

    def spin(self, c, prof, seg=40, axis=(0, 1, 0), wob=None):
        """Tròn xoay quanh trục bất kỳ (hướng theo spec). prof=[(r,h)]; r=0 ở 2 đầu, hoặc biên dạng khép kín (điểm đầu = cuối)."""
        bm = self.bm; a = (P(*axis)/MM).normalized(); s = a.orthogonal().normalized(); w = a.cross(s); o = P(*c)
        loop = prof[0] == prof[-1] and prof[0][0] > 0; R = []
        for r, h in (prof[:-1] if loop else prof):
            q = o + a*h*MM
            if r <= 1e-6: R.append([bm.verts.new(q)]); continue
            R.append([bm.verts.new(q + (s*math.cos(2*math.pi*i/seg) + w*math.sin(2*math.pi*i/seg))*(r - (wob if wob and i % 2 else 0))*MM) for i in range(seg)])
        for A, B in list(zip(R, R[1:])) + ([(R[-1], R[0])] if loop else []):
            for i in range(seg):
                j = (i+1) % seg; q = list(dict.fromkeys([A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]))
                if len(q) > 2: bm.faces.new(q)
        return self

    def tray(self, x, y, z, r, t, taper=0, b=6):
        """Hộp hở nắp (ngăn rau, khay cửa) thành dày t."""
        o = lambda i, h, q: [(a, h, c) for a, c in outline(x[0]+i, x[1]-i, z[0]+i, z[1]-i, q, 3)]
        k = taper
        return self.loft([o(k+b, y[0], r-b), o(k+b*.3, y[0]+b*.3, r-b*.3), o(k, y[0]+b, r), o(0, y[1]-t*.4, r), o(t*.4, y[1], r-t*.4), o(t*.7, y[1], r-t*.7),
                          o(t, y[1]-t*.4, r-t), o(k+t, y[0]+b+t*.5, r-t), o(k+t+b*.3, y[0]+t+b*.3, r-t-b*.3), o(k+t+b, y[0]+t, r-t-b)])

    def out(self, name, role, ang=38, **kw):
        kw.setdefault('smooth', True)
        if role in METAL: kw['bake'] = 'none'       # kim loại 100% không có thành phần khuếch tán -> khỏi tốn chỗ lightmap
        return harden(_outward(core.add_mesh(name, self.bm, role, **kw)), ang)

def _outward(ob):
    """recalc_face_normals đôi khi lật nhầm khối rất mỏng: kiểm tra thể tích từng khối rời, âm thì lật lại."""
    bm = bmesh.new(); bm.from_mesh(ob.data); left = set(bm.faces); bad = []
    while left:
        st = [left.pop()]; isl = []
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left: left.discard(g); st.append(g)
        o = isl[0].verts[0].co; vol = 0
        for f in isl:
            v = [q.co-o for q in f.verts]
            vol += sum(v[0].dot(v[i].cross(v[i+1])) for i in range(1, len(v)-1))
        if vol < 0: bad += isl
    if bad: bmesh.ops.reverse_faces(bm, faces=bad); bm.to_mesh(ob.data)
    bm.free(); return ob

def harden(ob, ang=38):
    """Pháp tuyến theo diện tích mặt: mặt phẳng lớn vẫn phẳng, chỉ mép bo mới chuyển sáng."""
    me = ob.data; lim = math.cos(math.radians(ang)); F = [(p.normal.copy(), p.area) for p in me.polygons]
    at = [[] for _ in me.vertices]
    for p in me.polygons:
        for v in p.vertices: at[v].append(p.index)
    ns = [None]*len(me.loops)
    for p in me.polygons:
        n0 = F[p.index][0]
        for li in p.loop_indices:
            s = Vector((0, 0, 0))
            for q in at[me.loops[li].vertex_index]:
                n, a = F[q]
                if n.dot(n0) > lim: s += n*a
            ns[li] = s.normalized() if s.length > 0 else n0
    me.normals_split_custom_set(ns)
    return ob

# ================================================================ TỦ LẠNH
FR_BACK, FR_FRONT = 170, 800        # thân
FR_DOOR = (814, 870)                # cánh dày 56, gioăng 12
FR_CAP = (1682, 1776)               # dải nắp trên như nét vẽ
FR_PIV = (4165, 835)                # bản lề phải: mở 90 độ chỉ lấn 10 mm, không quệt thân tủ

def build_fridge():
    F = S.FRIDGE; X0, X1 = F['x']; H = F['y'][1]; sp = F['split']; D0, D1 = FR_DOOR
    main_y, frz_y = (F['plinth']+4, sp-2.5), (sp+2.5, FR_CAP[0]-4)
    cav = {'main': (X0+42, X1-42, 122, 1256, 232), 'freezer': (X0+42, X1-42, 1308, 1670, 250)}

    # --- vỏ: 1 khối, 2 khoang rỗng thật
    Part().plate(outline(X0, X1, 24, H, 4, 3), (FR_BACK, FR_FRONT), 'z',
                 [outline(a-4, b+4, c-4, d+4, 22) for a, b, c, d, _ in cav.values()], depth=FR_BACK+46).out('FRIDGE_body', 'fridge')
    split_front('FRIDGE_body', 'FRIDGE_rim')   # viền thân sau cánh: đóng cánh thì tối, nên nướng lúc mở
    feet = Part()
    for x in (X0+60, X1-60):
        for z in (FR_BACK+60, FR_FRONT-60): feet.spin((x, 0, z), [(0, 0), (19, 0), (20, 2), (20, 10), (9, 12), (9, 23.5), (0, 23.5)], 14)
    feet.out('FRIDGE_feet', 'rubber')
    # chân đế có khe thoáng
    k = Part().soft((X0+8, X1-8), (8, 75), (801, 824), 2, 1, 'z')
    k.plate(outline(X0+8, X1-8, 8, 75, 3), (824.5, 834), 'z', [outline(X0+70, X1-70, y, y+5, 2.4, 3) for y in (24, 35, 46, 57)])
    k.out('FRIDGE_plinth', 'fridge_dark')
    # dải nắp trên + màn hình nhỏ
    cr = (3, 10, 10, 3)
    Part().soft((X0, X1), (FR_BACK+631.2, D1), FR_CAP, cr, (2, 7), 'y', 4, 8).out('FRIDGE_topcap', 'fridge')
    xm = (X0+X1)/2; ym = sum(FR_CAP)/2 - 2
    Part().soft((xm-52, xm+52), (ym-8, ym+8), (D1-1, D1+.7), 7.8, .5, 'z', 2, 6).out('FRIDGE_display', 'black_glass')
    # bản lề giữa + dưới
    h = Part().soft((X1-62, X1-9), (FR_FRONT+.5, 850), (sp-1.4, sp+1.4), (2, 10, 4, 2), .4)
    h.soft((X1-62, X1-9), (FR_FRONT+.5, 850), (76.5, 80.5), (2, 10, 4, 2), .6); h.out('FRIDGE_hinges', 'steel')

    # --- lòng tủ
    for n, (a, b, c, d, zb) in cav.items():
        R = lambda i, z, r: [(u, v, z) for u, v in outline(a+i, b-i, c+i, d-i, r, 6)]
        zf = FR_FRONT
        Part().loft([R(-2, zb-4, 20), R(-2, zf+.3, 20), R(-9, zf+.3, 27), R(-9, zf+1.2, 27), R(-3, zf+1.5, 21), R(-1, zf+.6, 19), R(0, zf-3, 18),
                     R(0, zb+16, 18), R(1.5, zb+8, 16.5), R(5, zb+3, 13), R(11, zb+.6, 7), R(16, zb, 2)]).out(f'FRIDGE_liner_{n}', 'fridge_liner', bake='open')
    a, b, c, d, zb = cav['main']; op = dict(bake='open')
    trim, glass, rails, vents = Part(), Part(), Part(), Part()
    def shelf(a, b, y, z):
        glass.soft((a+7, b-7), (z[0], z[1]), (y, y+5), 4, .8, 'y', 1, 3)
        trim.soft((a+6, b-6), (y-4, y+9), (z[1]+.4, z[1]+9), 3, 1.5, 'z', 1, 3)
        trim.soft((a+6, b-6), (y-2, y+12), (z[0]-7, z[0]-.4), 2, 1, 'z', 1, 2)
        for u in ((a-.5, a+13), (b-13, b+.5)): rails.soft(u, (y-8, y-.4), (z[0]+4, z[1]-6), 3, 2, 'z', 1, 2)
    for y in (352, 585, 800, 1012): shelf(a, b, y, (262, 690))
    # cột gió lạnh phía sau
    rails.soft((xm-85, xm+85), (400, 1215), (zb-1, zb+16), 10, 5, 'z', 3, 4)
    for y in (470, 690, 905, 1120):
        for q in (-9, 0, 9): vents.soft((xm-48, xm+48), (y+q-1.6, y+q+1.6), (zb+15, zb+16.5), 1.5, 0, 'z', 1, 2)
    crisp = Part()
    for x in ((a+10, xm-4), (xm+4, b-10)):
        crisp.tray(x, (131, 332), (300, 694), 16, 3, 10)
        trim.soft((x[0]+22, x[1]-22), (296, 322), (694.8, 703), 8, 2.5, 'z', 2, 4)
    crisp.out('FRIDGE_crisper', 'fridge_crisper', bake='open')
    # ngăn đá: 1 kệ, hộp đá
    fa, fb, fc, fd, fz = cav['freezer']; shelf(fa, fb, 1492, (278, 690))
    for q in (-18, -9, 0, 9, 18): vents.soft((xm-70, xm+70), (1580+q-1.6, 1580+q+1.6), (fz-.6, fz+.9), 1.5, 0, 'z', 1, 2)
    Part().tray((fa+26, fa+286), (1316, 1424), (330, 676), 14, 3, 6).out('FRIDGE_icebox', 'fridge_liner', **op)
    trim.out('FRIDGE_trims', 'fridge_liner', **op); rails.out('FRIDGE_rails', 'fridge_liner', **op)
    vents.out('FRIDGE_vents', 'fridge_dark', **op); glass.out('FRIDGE_shelves', 'glass_clear', bake='none')
    led = Part().soft((xm-130, xm+130), (560, 590), (d-3, d+.8), 5, 1, 'y', 1, 3); led.soft((xm-90, xm+90), (560, 584), (fd-3, fd+.8), 5, 1, 'y', 1, 3)
    led.out('FRIDGE_led', 'fridge_led', bake='none')

    # --- cánh
    hx0, hx1 = F['handle']['x']; hy0, hy1 = F['handle']['y']; mir = (2*sp-hy1, 2*sp-hy0)   # tay nắm ngăn đá đối xứng qua khe
    for key, lab, y, hy, bins in (('main', 'Cánh ngăn mát tủ lạnh', main_y, (hy0, hy1), (150, 400, 680, 960)),
                                  ('freezer', 'Cánh ngăn đá tủ lạnh', frz_y, mir, (1326, 1506))):
        pv = f'DOOR_fridge_{key}'; pivot(pv, (FR_PIV[0], y[0], FR_PIV[1]), 'door', axis='y', open=90, label=lab)
        kw = dict(parent=pv); ko = dict(parent=pv, bake='open'); a, b, c, d, _ = cav[key]
        Part().soft((X0, X1), (D0, D1), y, cr, 2.2, 'y', 3, 8).out(f'FRIDGE_{key}_door', 'fridge', **kw)
        # tay nắm: thanh dẹt bo tròn trên 2 chân
        Part().soft((hx0, hx1), hy, (D1+15, D1+25), 6, 3, 'z', 3, 6).out(f'FRIDGE_{key}_handle', 'steel', **kw)
        hc = (hx0+hx1)/2; po = Part()
        for yy in (hy[0]+22, hy[1]-22): po.soft((hc-6, hc+6), (yy-12, yy+12), (D1+.2, D1+15.4), 5, 0, 'z', 1, 5)
        po.out(f'FRIDGE_{key}_handle_posts', 'steel_dark', **kw)
        # gioăng từ + mặt trong cánh
        g = Part().plate(outline(X0+17, X1-17, c-26, d+22, 14), (FR_FRONT+2, D0-.3), 'z', [outline(X0+31, X1-31, c-12, d+8, 10)])
        g.out(f'FRIDGE_{key}_gasket', 'fridge_gasket', **ko)
        inn = Part().soft((X0+34, X1-34), (c-9, d+5), (796, D0-.2), 14, (6, 0), 'z', 3, 5)
        x0, x1 = a+16, b-16; top = d-26
        for u in ((x0, x0+17), (x1-17, x1)): inn.soft(u, (c+14, top), (722, 797), 5, (5, 0), 'z', 3, 4)
        fl = Part(); clr = Part()
        for by in bins:
            z = (716, 795.4); w = (x0+17.4, x1-17.4)
            fl.tray(w, (by, by+34), z, 12, 3, 0, 5)
            clr.soft((w[0]+10, w[1]-10), (by+30, by+92), (z[0]+3.6, z[0]+6.6), 8, 1, 'z', 1, 5)
            fl.soft((w[0]+9, w[1]-9), (by+92.2, by+99), (z[0]+2.4, z[0]+7.8), 2, 1.2, 'z', 1, 3)
        inn.out(f'FRIDGE_{key}_door_liner', 'fridge_liner', **ko); fl.out(f'FRIDGE_{key}_bins', 'fridge_liner', **ko)
        clr.out(f'FRIDGE_{key}_bin_guards', 'glass_clear', parent=pv, bake='none')

# ================================================================ BẾP GAS
def build_hob():
    B = S.HOB; X, Z = B['x'], B['z']; y0 = S.STONE[1]; g0, g1 = y0+.8, y0+8.8; xm = (X[0]+X[1])/2+3.5
    Part().soft((X[0]+5, X[1]-5), (Z[0]+5, Z[1]-5), (y0+.03, g0+.1), 6, 0).out('HOB_seal', 'rubber')
    Part().soft(X, Z, (g0, g1), 9, (.6, 1.8), 'y', 3, 8).out('HOB_glass', 'black_glass')
    ring, body, cap, iron, pins, foot = (Part() for _ in range(6)); g = g1 + .1
    for bx, bz in B['burners']:
        c = (bx, g, bz)
        ring.spin(c, [(30, 0), (45, 0), (46.5, .8), (45.5, 2.2), (39, 3.4), (30, 3.6), (30, 0)], 40)
        body.spin(c, [(0, 3.7), (25, 3.7), (25, 6), (0, 6)], 24)
        body.spin(c, [(0, 6.1), (29, 6.1), (30, 7), (30, 13.4), (29, 14.2), (0, 14.2)], 80, wob=1.6)      # vành chia lửa có khe
        cap.spin(c, [(0, 14.4), (27.6, 14.4), (28.6, 15.2), (28.6, 17), (27.2, 18.6), (22, 19.8), (13, 20.3), (11.6, 19.2), (0, 19)], 40)
        for a, h, r in ((62, 15, 1.7), (118, 17, 2.1)):
            p = (bx+34.5*math.cos(math.radians(a)), g+3, bz-34.5*math.sin(math.radians(a)))
            pins.spin(p, [(0, 0), (r+1.2, 0), (r+1.2, 6), (r, 7), (r, h-1), (r-.7, h), (0, h)], 10)
        # kiềng: vòng gang + 4 ngón dài, 4 ngón ngắn (8 vạch như bản vẽ)
        rr = B['r'] - 3.5; lo, hi, w = 9, 16.5, 3.4
        iron.spin(c, [(rr-w+1, lo), (rr+w-1, lo), (rr+w, lo+1), (rr+w, hi-1.2), (rr+w-1.2, hi), (rr-w+1.2, hi), (rr-w, hi-1.2), (rr-w, lo+1), (rr-w+1, lo)], 40)
        for i in range(8):
            t = math.radians(45*i); u = Vector((math.cos(t), math.sin(t))); n = Vector((-u.y, u.x)); q = 34 if i % 2 == 0 else 50; top = 34
            pr = [(rr+5.5, lo+1), (rr+5.5, top-4), (rr+2.5, top), (q+2, top), (q, top-2), (q, top-6), (q+2, top-8), (rr-7, top-10.5), (rr-4.6, top-14), (rr-4.6, lo+1)]
            def sec(s, k):
                cu = sum(p[0] for p in pr)/len(pr); ch = top-8
                pts = [(p[0]+(cu-p[0])/max(abs(cu-p[0]), 1e-6)*k*min(1, abs(cu-p[0])/6), p[1]+(ch-p[1])/max(abs(ch-p[1]), 1e-6)*k*min(1, abs(ch-p[1])/4)) for p in pr]
                return [(bx+u.x*r+n.x*s, g+h, bz+u.y*r+n.y*s) for r, h in pts]
            iron.loft([sec(-2.7, .9), sec(-1.9, 0), sec(1.9, 0), sec(2.7, .9)])
            if i % 2 == 0: foot.spin((bx+u.x*rr, g, bz+u.y*rr), [(0, 0), (3.6, 0), (4.2, .6), (4.2, lo+.6), (0, lo+.6)], 10)
    ring.out('HOB_burner_ring', 'steel'); body.out('HOB_burner', 'brass', ang=20); cap.out('HOB_burner_cap', 'brass')
    iron.out('HOB_pan_support', 'cast_iron'); pins.out('HOB_ignition', 'ceramic'); foot.out('HOB_support_feet', 'rubber')
    # núm vặn ở mép trước + ô hẹn giờ giữa như bản vẽ
    kn, sk, mk = Part(), Part(), Part(); kz = 516
    for dx in (-145, -85, 85, 145):
        c = (xm+dx, g, kz)
        sk.spin(c, [(0, 0), (18, 0), (18.4, .5), (17.6, 1.6), (0, 1.8)], 32)
        kn.spin(c, [(0, 2.4), (14.6, 2.4), (15.2, 3), (14.6, 17.6), (13.8, 18.8), (12.6, 19.2), (11.8, 18.5), (0, 18.5)], 40)
        mk.soft((c[0]-.7, c[0]+.7), (kz-11, kz-3.5), (g+18.45, g+18.8), .5, 0, 'y', 1, 2)
        for a in (90, 150, 210): mk.spin((c[0]+22.5*math.cos(math.radians(a)), g-.05, kz-22.5*math.sin(math.radians(a))), [(0, 0), (.9, 0), (.9, .12), (0, .12)], 8)
    sk.out('HOB_knob_skirt', 'steel_dark'); kn.out('HOB_knob', 'steel')
    Part().soft((xm-41, xm+41), (503, 529), (g-.05, g+.7), 5, .4, 'y', 2, 5).out('HOB_timer', 'black_glass')
    for dx in (-24, 0, 24): mk.spin((xm+dx, g+.7, kz), [(0, 0), (1.5, 0), (1.5, .12), (0, .12)], 12)
    mk.out('HOB_marks', 'white_matte')

# ================================================================ MÁY HÚT MÙI
def _hood_arc():
    """Tâm + bán kính mặt trên của kính: đỉnh y=1633, mép dưới 2 đầu y=1527, dày 10."""
    h = S.HOOD; xc = sum(h['x'])/2; a = (h['x'][1]-h['x'][0])/2; t = 10; s = 90.0
    for _ in range(40):                        # lặp tìm độ võng để mép dưới đúng 1527
        R = (a*a+s*s)/(2*s); lowest = h['arc_top']-R+(R-t)*math.sqrt(1-(a/R)**2); s += lowest-h['arc_end']
    return xc, h['arc_top']-R, R, a, t

def build_hood():
    h = S.HOOD; xc, yc, R, half, t = _hood_arc(); top = lambda x, r=R: yc+math.sqrt(r*r-(x-xc)**2)
    Z0, Z1 = 7, 480; Am = math.asin(half/R); rc = 32       # rc: bo góc trước của kính
    # --- kính cong: quét tiết diện (z, bán kính) dọc cung
    L = R*Am; ss = [L]+[L-e for e in (.5, 1.5)]+[L-rc*(1-math.sin(math.radians(q))) for q in (66, 56, 46, 36, 27, 18, 9, 0)]
    k = 24; ss += [(L-rc)*(1-i/k) for i in range(1, k+1)]; ss += [-s for s in ss[:-1][::-1]]
    rings = []
    for s in ss:
        d = L-abs(s); zf = Z1 if d >= rc else Z1-rc+math.sqrt(max(rc*rc-(rc-d)**2, 0)); e = {0: 1.5, .5: .45}.get(round(d, 3), 0)
        w = Z0+1.5+e; zf = max(zf, Z1-rc+.5) - e; ro, ri = R-e, R-t+e; an = s/R; b = 1.5
        sec = [(Z0+e, ri+b), (Z0+e, ro-b), (Z0+e+b*.3, ro-b*.3), (Z0+e+b, ro), (zf-b, ro), (zf-b*.3, ro-b*.3), (zf, ro-b), (zf, ri+b), (zf-b*.3, ri+b*.3), (zf-b, ri), (Z0+e+b, ri), (Z0+e+b*.3, ri+b*.3)]
        rings.append([(xc+r*math.sin(an), yc+r*math.cos(an), z) for z, r in sec])
    Part().loft(rings).out('HOOD_glass', 'hood_glass', bake='none')

    # --- thân thép mỏng ôm theo kính, đáy phẳng y=1574, hốc lọc mỡ thật
    yb = h['body_y']; bx = (h['body_x'][1]-h['body_x'][0])/2 - 3; F = 452; ri = R-t-1.2; n = 40
    p = Part(); bm = p.bm; arcp = [(xc+bx-2*bx*i/n, top(xc+bx-2*bx*i/n, ri)) for i in range(n+1)]
    sec = [(xc-bx, yb), (xc+bx, yb)]+arcp; fr = [bm.verts.new(P(x, y, F)) for x, y in sec]; bk = [bm.verts.new(P(x, y, Z0+1)) for x, y in sec]
    bm.faces.new(fr); bm.faces.new(bk[::-1])
    for i in range(1, len(sec)): j = (i+1) % len(sec); bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    hx, hz = (xc-232, xc+232), (56, 366); o = outline(*hx, *hz, 5, 3); lo = [bm.verts.new(P(x, yb, z)) for x, z in o]; up = [bm.verts.new(P(x, yb+13, z)) for x, z in o]
    ed = [bm.edges.get((fr[0], fr[1])) or bm.edges.new((fr[0], fr[1])), bm.edges.get((bk[0], bk[1])) or bm.edges.new((bk[0], bk[1])), bm.edges.get((fr[0], bk[0])) or bm.edges.new((fr[0], bk[0])), bm.edges.get((fr[1], bk[1])) or bm.edges.new((fr[1], bk[1]))]
    ed += [bm.edges.new((lo[i], lo[(i+1) % len(lo)])) for i in range(len(lo))]
    bmesh.ops.triangle_fill(bm, edges=ed, use_beauty=True, use_dissolve=False)
    for i in range(len(lo)): j = (i+1) % len(lo); bm.faces.new((lo[i], lo[j], up[j], up[i]))
    bm.faces.new(up); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fe = [e for e in bm.edges if len(e.link_faces) == 2 and all(abs(v.co.y+F*MM) < 1e-6 for v in e.verts) and e.calc_face_angle(0) > .6]
    bmesh.ops.bevel(bm, geom=fe, offset=1.0*MM, segments=2, profile=.5, affect='EDGES', clamp_overlap=True)
    p.out('HOOD_body', 'steel', ang=30)
    # lưới lọc: 2 tấm khung + nan
    fl = Part(); dk = Part().soft((hx[0]+1, hx[1]-1), (hz[0]+1, hz[1]-1), (yb+11.5, yb+12.8), 4, 0); lt = Part()
    for s in (0, 1):
        a = hx[0]+2+s*230.5; b = a+229; z = (hz[0]+2, hz[1]-2)
        fl.plate(outline(a, b, *z, 4, 3), (yb+1.4, yb+9), 'y', [outline(a+13, b-13, z[0]+13, z[1]-13, 2, 2)])
        for i in range(13):
            x = a+20.5+i*15.67; q = [(x-5.6, yb+3), (x-3, yb+2.2), (x+3, yb+2.2), (x+5.6, yb+3), (x+5.6, yb+6.5), (x-5.6, yb+6.5)]
            fl.loft([[(u, v, zz) for u, v in q] for zz in (z[0]+12, z[1]-12)])
        lt.soft(((a+b)/2-24, (a+b)/2+24), (z[1]-11.5, z[1]-1.5), (yb-.2, yb+2), 4.5, .6, 'y', 2, 5)
    fl.out('HOOD_filter', 'steel'); dk.out('HOOD_filter_back', 'steel_dark'); lt.out('HOOD_filter_latch', 'chrome')
    # đèn LED + dải điều khiển mặt trước
    rg, ld = Part(), Part()
    for dx in (-165, 165):
        c = (xc+dx, yb+.4, 410); rg.spin(c, [(23.5, .5), (29, .5), (29, -1), (28, -1.8), (24.5, -1.6), (23.5, -.4), (23.5, .5)], 32)
        ld.spin(c, [(0, .3), (23.3, .3), (23.3, -.6), (0, -.6)], 32)
    rg.out('HOOD_led_ring', 'chrome'); ld.out('HOOD_led', 'led_warm', bake='none')
    ys = yb+20; Part().soft((xc-92, xc+92), (ys-9, ys+9), (F-1, F+1), 3, .6, 'z', 2, 4).out('HOOD_control', 'black_glass')
    bt = Part()
    for i in range(5): bt.spin((xc-60+30*i, ys, F+.8), [(0, 0), (5, 0), (5, 1.6), (4.4, 2.3), (0, 2.1)], 16, (0, 0, 1))
    bt.out('HOOD_buttons', 'steel')
    # --- hộp che ống + 4 ốc giữ kính
    dx = h['neck_x']; ol = outline(dx[0], dx[1], Z0+1, 262, 4, 4, 14); yt = h['top']-.6
    Part().loft([[(x, top(x)+.8, z) for x, z in ol], [(x, yt-8, z) for x, z in ol], [(x, yt, z) for x, z in ol]]).out('HOOD_duct', 'steel')
    bo = Part()
    for sx in (-222, 222):
        for z in (70, 405):
            a = math.asin(sx/R); u = (math.sin(a), math.cos(a), 0)
            bo.spin((xc+(R+.2)*u[0], yc+(R+.2)*u[1], z), [(0, 0), (10, 0), (10, 2.6), (9, 3.8), (0, 4.2)], 20, u)
    bo.out('HOOD_bolts', 'chrome')

# ================================================================ CHẬU RỬA
BOWL_X = (120, 508); BOWL_GAP = 12      # nửa vách ngăn
SINK_BOT = 612                          # cao độ miệng xả -> sâu ~198

def build_sink():
    K = S.SINK; X, Z = K['x'], K['z']; y0 = S.STONE[1]; yt = y0+1.7; dv = K['divider']
    bowls = [(Z[0]+26, dv-BOWL_GAP), (dv+BOWL_GAP, Z[1]-26)]
    p = Part(); bm = p.bm; V = lambda pts, y: [bm.verts.new(P(a, y, c)) for a, c in pts]
    def skin(a, b):
        for i in range(len(a)): bm.faces.new((a[i], a[(i+1) % len(a)], b[(i+1) % len(a)], b[i]))
    def loop(vs): return [bm.edges.get((vs[i], vs[(i+1) % len(vs)])) or bm.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
    ou = lambda i: outline(X[0]+i, X[1]-i, Z[0]+i, Z[1]-i, 14-i, 6)
    rim = [V(ou(0), y0+.05), V(ou(0), yt-.8), V(ou(.25), yt-.25), V(ou(.8), yt)]
    for a, b in zip(rim, rim[1:]): skin(a, b)
    edges = loop(rim[-1]); n, m = 5, 4; drains = []; rb = 18; tp = 2
    for z in bowls:
        o = lambda i, r: outline(BOWL_X[0]+i, BOWL_X[1]-i, z[0]+i, z[1]-i, r, n, m)
        R = [V(o(-3+3*(1-math.cos(a)) if a else -3, 23), yt) if a == 0 else V(o(-3*(1-math.sin(a)), 20+3*(1-math.sin(a))), yt-3*(1-math.cos(a))) for a in (0, .5, 1.05, math.pi/2)]
        floor = SINK_BOT+5
        for j in range(7):
            a = math.pi/2*j/6; i = tp+rb*(1-math.cos(a)); R.append(V(o(i, 20-tp-(rb-.6)*(1-math.cos(a))), floor+rb*(1-math.sin(a))))
        # đáy dốc về miệng xả, gân chéo như nét vẽ
        cx, cz = sum(BOWL_X)/2, sum(z)/2; drains.append((cx, SINK_BOT, cz)); N = n+m; ang = []
        for q in range(4):
            mid = -45+90*q; ang += [mid-4+8*i/n for i in range(n+1)]+[mid+4+82*i/m for i in range(1, m)]
        for rad, y in ((60, SINK_BOT+.9), (44, SINK_BOT)):
            R.append(V([(cx+rad*math.cos(math.radians(a)), cz+rad*math.sin(math.radians(a))) for a in ang], y))
        for a, b in zip(R, R[1:]): skin(a, b)
        edges += loop(R[0])
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = max(bm.faces, key=lambda f: f.calc_center_median().z)
    if up.normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update(); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=1.0*MM)      # inox dày 1 mm
    p.out('SINK_bowls', 'steel', ang=24)
    # --- miệng xả + rọ lọc rác
    fl, cup, bas = Part(), Part(), Part()
    for c in drains:
        fl.spin(c, [(37, -9), (41.5, -9), (42.5, -.6), (48, -.2), (48.6, .5), (47.6, 1.5), (44, 1.9), (39.5, 1.5), (37.4, .2), (37, -9)], 40)
        cup.spin(c, [(0, -48), (30, -48), (36.5, -40), (36.5, -9.4), (41, -9.4), (41, -42), (33, -53), (21, -56), (21, -110), (0, -110)], 32)
        ho = [[(c[0]+r*math.cos(2*math.pi*i/k)+1.9*math.cos(math.pi/3*j), c[2]+r*math.sin(2*math.pi*i/k)+1.9*math.sin(math.pi/3*j)) for j in range(6)] for r, k in ((11, 6), (18.5, 12), (26, 18)) for i in range(k)]
        bas.plate([(c[0]+31*math.cos(2*math.pi*i/40), c[2]+31*math.sin(2*math.pi*i/40)) for i in range(40)], (c[1]-8, c[1]-7), 'y', ho)
        bas.spin(c, [(30.6, -8.4), (31.6, -8.4), (36, -1), (36.4, .6), (35.6, 1.2), (34.6, .4), (30.6, -6.6), (30.6, -8.4)], 40)
        bas.spin(c, [(0, -6.95), (4.6, -6.95), (4, -5), (2.6, -1), (3.2, 1.5), (6, 3.2), (6.4, 4.6), (5, 6), (0, 6.6)], 24)
    fl.out('SINK_drain', 'chrome'); cup.out('SINK_drain_cup', 'steel_dark'); bas.out('SINK_strainer', 'steel')

# ================================================================ VÒI
def build_faucet():
    fx, fz = S.SINK['faucet']; y0 = S.STONE[1]+.1; q = Part()
    # chân + cổ ngỗng: vươn 130 mm qua vách ngăn như mặt bằng
    q.spin((fx, y0, fz), [(0, 0), (28.6, 0), (29, .6), (29, 3), (27.5, 4.6), (19, 6), (16.4, 9), (15.6, 14), (15.6, 40), (14.8, 42), (12.4, 43.4), (11.6, 45), (11.6, 50), (10.6, 51.4), (0, 51.4)], 40)
    r, Rg, yb, yd = 7.6, 65, y0+262, y0+205
    pts = [(fx, y0+48, fz), (fx, y0+120, fz)]+[(fx+Rg-Rg*math.cos(math.pi*i/24), yb+Rg*math.sin(math.pi*i/24), fz) for i in range(25)]+[(fx+2*Rg, yd, fz)]
    circ = [(math.cos(2*math.pi*i/24), math.sin(2*math.pi*i/24)) for i in range(24)]; rings = []
    for i, (x, y, z) in enumerate(pts):
        a = pts[max(i-1, 0)]; b = pts[min(i+1, len(pts)-1)]; tx, ty = b[0]-a[0], b[1]-a[1]; l = math.hypot(tx, ty); nx, ny = -ty/l, tx/l
        rings.append([(x+nx*c*r, y+ny*c*r, z+s*r) for c, s in circ])
    q.loft(rings)
    q.spin((fx+2*Rg, yd-15, fz), [(0, 2), (6.4, 2), (6.6, .4), (7.4, 0), (9.2, 0), (9.8, .8), (9.8, 17), (9, 18.4), (7.7, 19), (0, 19)], 32)
    # 2 van: cánh gạt thon hướng ra ngoài, đuôi ngắn phía trong
    for hx, hz in S.SINK['handles']:
        d = 1 if hz > fz else -1; hy = 44
        q.spin((hx, y0, hz), [(0, 0), (29.6, 0), (30, .6), (30, 3), (28.4, 4.6), (18.5, 6.4), (14, 11), (12, 18), (12, 31), (13.4, 33), (13.4, 36), (12.4, 38), (12.4, 49), (11, 52.4), (7, 54.8), (0, 55.6)], 32)
        q.spin((hx, y0+hy, hz), [(0, -21.5), (4.6, -21.5), (5.6, -20.5), (5.6, -18.5), (4.4, -16.5), (4, -11), (0, -11)], 20, (0, 0, d))
        q.spin((hx, y0+hy, hz), [(0, 11), (6.4, 11), (5.8, 24), (4.2, 54), (5.6, 55.4), (5.6, 58.4), (4, 60), (3.7, 71), (3, 73.4), (0, 74)], 20, (0, 0.05, d))
    q.out('FAUCET_mixer', 'chrome', ang=42)
    Part().spin((fx+2*Rg, yd-15, fz), [(0, .8), (6.2, .8), (6.2, 1.8), (0, 1.8)], 20).out('FAUCET_aerator', 'rubber')

def build_all():
    set_collection('ThietBi'); setup_extra()
    build_fridge(); build_hob(); build_hood(); build_sink(); build_faucet()
