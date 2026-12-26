"""Tủ dưới, phương án 2: ngăn kéo ray âm mở hết theo công năng, góc L hai cánh mở từ góc ra. Kích thước ở spec.py.

Nướng sáng theo lượt (bake.py): 'open' = cánh mở, ngăn kéo đóng; 'keo' = mọi ngăn kéo mở so le; 'd1'/'d2'/'d3' = chỉ kéo tầng đó."""
import math
import spec as S
from core import box, prism, pivot, cyl, arc, tube
from cabinets import slab, carcass, FRONT, G, T

D, DT = S.BASE_D, S.DOOR_T
IN = D-DT                                    # mép trước thùng tủ
BY = (S.KICK_H, 789)                       # vách thùng lên sát đáy đá để đỡ đá, khoét mép trước cho nẹp tay nắm
WALL = 13; BOT = 16; UNDER = 12; FLOOR = 39  # thành hộp, đáy hộp; từ đáy khoang tới mép dưới thành / tới mặt đáy hộp (chỗ cho ray âm)
ALL = {1: 1.0, 2: .62, 3: .3}                # "mở tất cả": tầng dưới kéo xa nhất để nhìn được cả ba

class Frame:
    """Hệ toạ độ của một nhánh: u chạy ngang mặt tủ, w chạy ra phòng. Dùng chung một mã cho cả hai nhánh."""
    def __init__(s, run): s.main = run == 'chinh'
    def box(s, n, u, y, w, role, *a, **k):
        g = k.pop('grain', 'u'); k['grain'] = {'u': 'x', 'w': 'z', 'y': 'y'}[g] if s.main else {'u': 'z', 'w': 'x', 'y': 'y'}[g]
        return box(n, u, y, w, role, *a, **k) if s.main else box(n, w, y, u, role, *a, **k)
    def at(s, u, y, w): return (u, y, w) if s.main else (w, y, u)
    def poly(s, pts): return pts if s.main else [(w, u) for u, w in pts]

def sill(y):
    """Cao độ thấp nhất khoang của một ngăn: đáy thùng tủ, mép trên nẹp chữ C, hoặc khe giữa hai mặt ngăn."""
    return {S.Y_LOW[0]: S.KICK_H+T, S.Y_UP[0]: S.Y_UP[0]+S.GOLA_C[1]}.get(y, y)

def inner(id):
    """Khoang lọt lòng hộp ngăn kéo: (u0, u1), y mặt đáy, (w0, w1) khi đang đóng, bề cao thành."""
    d = next(d for d in S.DRAWERS if d[0] == id); u = d[2]
    return (u[0]+T+5+WALL, u[1]-T-5-WALL), sill(d[3][0])+FLOOR, (IN-S.RUNNER+WALL, IN), S.BOX_SIDE[d[4]]

def drawer(id, run, span, y, side, level, label, use):
    f = Frame(run); p = f'KEO_{id}'; h = S.BOX_SIDE[side]; bk = f'd{level}'
    mid = sum(span)/2; mv = {'dz' if f.main else 'dx': S.RUNNER}
    pivot(p, f.at(mid, 0, D), 'drawer', label=label, use=use, all=ALL[level], level=level, **({'near': S.CORNER_NEAR[id.split('_')[0]]} if id.split('_')[0] in S.CORNER_NEAR else {}), **mv)
    a, b = (span[0]+G, span[1]-G), (y[0]+G, y[1]-G)
    slab(f'F_{id}', a if f.main else (IN, D), b, (IN, D) if f.main else a, 'base', '+z' if f.main else '+x', p, back=bk, seed=run+id.split('_')[0])
    (u0, u1), yb, (w0, w1), _ = inner(id); ys = sill(y[0]); y0 = ys+UNDER; k = dict(parent=p, bake=bk, bevel=.8)
    cut = S.SINK_CUT if id == 'chau_2' else None
    for n, u in (('L', (u0-WALL, u0)), ('R', (u1, u1+WALL))): f.box(f'KH_{id}_{n}', u, (y0, y0+h), (w0-WALL, w1), 'white_matte', grain='w', **k)
    if not cut:
        f.box(f'KH_{id}_day', (u0, u1), (yb-BOT, yb), (w0, w1), 'white_carcass', **k)
        f.box(f'KH_{id}_sau', (u0, u1), (y0, y0+h), (w0-WALL, w0), 'white_matte', **k)
    else:                                    # hộp chữ U ôm xi phông
        c0, c1 = cut['z']; cw = cut['x'][1]
        prism(f'KH_{id}_day', f.poly([(u0, w0), (c0, w0), (c0, cw), (c1, cw), (c1, w0), (u1, w0), (u1, w1), (u0, w1)]), 'y', yb-BOT, yb, 'white_carcass', **k)
        for n, u, w in (('s1', (u0, c0), (w0-WALL, w0)), ('s2', (c1, u1), (w0-WALL, w0)), ('c1', (c0-WALL, c0), (w0, cw)), ('c2', (c1, c1+WALL), (w0, cw)), ('c3', (c0-WALL, c1+WALL), (cw, cw+WALL))):
            f.box(f'KH_{id}_{n}', u, (yb-BOT, y0+h), w, 'white_matte', grain='u' if n in ('s1', 's2', 'c3') else 'w', **k)
    # ray âm dưới đáy: nửa cố định ở thùng tủ, nửa đi theo hộp
    for n, u in (('L', (u0-WALL, u0+24)), ('R', (u1-24, u1+WALL))):
        f.box(f'RAY_{id}_{n}', u, (ys+1, ys+6), (IN-S.RUNNER-8, IN-14), 'inox', .3, bake='keo', grain='w')
        f.box(f'RAY_{id}_{n}_di', (u[0]+3, u[1]-3), (ys+6.5, ys+11.5), (IN-S.RUNNER, IN-10), 'inox', .3, parent=p, bake=bk, grain='w')

def corner():
    """Tủ góc chữ L: không có trụ giữa, hai cánh gặp nhau ở góc trong, bản lề nằm ở hai đầu xa góc."""
    c = S.CORNER; x1, z1 = c['right'][1], c['left'][1]; C = S.COL5; k = dict(bake='open', bevel=.5); y0 = BY[0]; q = 10   # q: hở quanh cột
    cx, cz = (C['x'][0]-q, C['x'][1]+q), C['z'][1]+q; b = 8
    L = lambda e: [(20, 0), (cx[0], 0), (cx[0], cz), (cx[1], cz), (cx[1], 0), (x1, 0), (x1, e), (e, e), (e, z1), (20, z1)]
    prism('C_goc_day', L(IN), 'y', y0, y0+T, 'white_carcass', grain='x', **k); prism('C_goc_noc', L(IN-26), 'y', 771, 789, 'white_carcass', grain='x', **k)   # nóc liền chữ L đỡ đá ở góc không trụ
    cyl('C_goc_chan', (IN-40, 0, IN-40), 16, S.KICK_H, 'steel_dark', seg=20)
    for n, x, z in (('K1', (20, cx[0]), (0, b)), ('K2', (cx[0]-b, cx[0]), (b, cz)), ('K3', (cx[0]-b, cx[1]+b), (cz, cz+b)), ('K4', (cx[1], cx[1]+b), (b, cz)), ('K5', (cx[1]+b, x1-T), (0, b)),
                    ('K6', (20, 20+b), (b, z1-T)), ('R', (x1-T, x1), (0, IN-27)), ('L', (20, IN-27), (z1-T, z1))):
        box(f'C_goc_{n}', x, (y0+T, 771), z, 'white_carcass', **k)
    for n, x, z in (('R2', (x1-T, x1), (IN-27, IN)), ('L2', (IN-27, IN), (z1-T, z1))): box(f'C_goc_{n}', x, (y0+T, S.GOLA_L), z, 'white_carcass', **k)   # chừa chỗ nẹp tay nắm chữ L
    s = S.TRAY_SLOT
    box('C_goc_vach', (s, s+T), (y0+T, 640), (b, IN-30), 'oak', grain='y', **k)
    # hai cánh, cao hết 700. 'ajar' là góc khi mở chung với ngăn kéo hai bên
    ya = (S.BASE_DOOR[0]+G, S.BASE_DOOR[1]-G); a, l = c['right'], c['left']; e = c['open']; f = c['ajar']/e
    pivot('GOC_phai', (a[1]-G, 0, D), 'door', open=e, all=f, corner='R', label='Cánh góc phải 550', use='nồi lớn, khay, thớt')
    slab('F_goc_phai', (a[0]+G, a[1]-G), ya, (IN, D), 'base', '+z', 'GOC_phai')
    pivot('GOC_trai', (D, 0, l[1]-G), 'door', open=-e, all=f, corner='L', label='Cánh góc trái 400', use='nồi lớn, khay, thớt')
    slab('F_goc_trai', (IN, D), ya, (l[0]+G, l[1]-G), 'base', '+x', 'GOC_trai')
    # bản lề góc rộng: chén bản lề trong cánh + đế trên hồi tủ
    for i, y in enumerate((130, 400, 670)):
        cyl(f'BL_p{i}', (x1-24, y, IN+.6), 17, 1.2, 'inox', axis='z', seg=28, parent='GOC_phai', bake='open')
        if i == 1: box(f'BL_dp{i}', (x1-T-13, x1-T), (y-9, y+9), (IN-72, IN-14), 'inox', 1.5, bake='open'); continue        # cánh 550 nặng gần 6 kg: 3 bản lề; cánh 400: 2
        cyl(f'BL_t{i}', (IN+.6, y, z1-24), 17, 1.2, 'inox', axis='x', seg=28, parent='GOC_trai', bake='open')
        box(f'BL_dp{i}', (x1-T-13, x1-T), (y-9, y+9), (IN-72, IN-14), 'inox', 1.5, bake='open'); box(f'BL_dt{i}', (IN-72, IN-14), (y-9, y+9), (z1-T-13, z1-T), 'inox', 1.5, bake='open')

def carousel():
    """Mâm xoay 3/4 hai tầng: phần khuyết quay ra góc trong nên khi mở hai cánh tay với được cả vòng."""
    m = S.CAROUSEL; (cx, cz), r = m['c'], m['r']; p = 'MAM'
    pivot(p, (cx, 0, cz), 'door', open=-180, all=0, corner='M', label='Mâm xoay 3/4', use='nồi lớn, đồ ít dùng')
    cyl('MAM_truc', (cx, BY[0]+T, cz), 13, 771-BY[0]-T, 'inox', bake='open')
    k = dict(parent=p, bake='open'); q = 14     # mâm chờm q qua trục để đỡ ổ quay
    def shape(i):
        a = math.degrees(math.asin((q-i)/(r-i))); return [(cx+q-i, cz+q-i)] + arc(cx, cz, r-i, 90-a, 360+a, 60)
    for i, h in enumerate(m['tiers']):
        prism(f'MAM_{i}', shape(3), 'y', h, h+16, 'oak', grain='x', **k)
        prism(f'MAM_nep_{i}', shape(0), 'y', h, h+24, 'inox', holes=[shape(3)], **k)
        tube(f'MAM_ray_{i}', [(x, h+54, z) for x, z in shape(2)], 2.6, 'inox', seg=8, closed=True, **k)
        for j, (x, z) in enumerate(shape(2)[1::12]): cyl(f'MAM_cot_{i}{j}', (x, h+24, z), 2.2, 30, 'inox', seg=8, **k)
        cyl(f'MAM_bac_{i}', (cx, h-10, cz), 21, 42, 'inox', seg=28, **k)

def siphon():
    """Xi phông gọn: hai ống xả gom về giữa rồi chạy sát tường, nằm trong phần khoét của ngăn kéo."""
    from appliances import SINK_BOT, BOWL_X, BOWL_GAP
    Z, dv = S.SINK['z'], S.SINK['divider']; x = sum(BOWL_X)/2; z = [(Z[0]+26+dv-BOWL_GAP)/2, (dv+BOWL_GAP+Z[1]-26)/2]; y = 455; m = sum(z)/2; k = dict(bake='open', seg=16)
    b = 22
    for i, c in enumerate(z):
        s = 1 if c < m else -1
        tube(f'XP_ong{i}', [(x, SINK_BOT-108, c), (x, y+b, c), (x, y+b*.35, c+s*b*.35), (x, y, c+s*b), (x, y, m-s*20)], 20, 'white_matte', **k)
        cyl(f'XP_dai{i}', (x, SINK_BOT-122, c), 26, 24, 'white_matte', bake='open', seg=28)
    tube('XP_thoat', [(x, y, m-20), (x, y, m+20)], 27, 'white_matte', **k); tube('XP_tuong', [(x, y, m), (x-60, y-3, m), (x-160, y-8, m), (28, y-10, m)], 20, 'white_matte', **k)

def build():
    cz = (0, IN); xr = (20, IN); X, Z = S.BASE_X, S.SINK_Z; k = dict(top=False, bake='keo'); g = (S.Y_LOW[1]-S.GOLA_C[0], S.Y_UP[0]+S.GOLA_C[1])
    top = (S.GOLA_L, BY[1], 26.5); n3 = dict(k, notch=[(*g, 26.5), top])
    corner(); carousel(); siphon()
    for n, a, b in (('soan', X[1], X[2]), ('bep', X[2], X[3]), ('giavi', X[3], X[4])): carcass(n, (a, b), BY, cz, **n3)
    carcass('chau', xr, BY, (Z[1], Z[3]), face='+x', **n3); carcass('rac', xr, BY, (Z[3], Z[4]), face='+x', sides=(1, 0), notch=[top], **k)      # tấm hồi gỗ làm luôn vách tủ rác
    for d in S.DRAWERS: drawer(*d)
    box('F_hoi_chau', (0, IN), (S.KICK_H, 770), (Z[4]-T, Z[4]), FRONT['base'], .8, extras={'front': 'base'})
    # tấm cách nhiệt dưới bếp gas: ngăn trên không chạm đáy bếp
    box('NGAN_nhiet', (X[2]+T, X[3]-T), (S.HOB_SHIELD, S.HOB_SHIELD+6), (30, IN-30), 'inox', .5, bake='keo')
    # khe tay nắm âm: chữ L dưới đá, chữ C giữa hai tầng ngăn kéo
    a = dict(grain='x'); b = dict(grain='z'); e = S.TALL_X[0]; w = (IN-26, IN-2); hide = S.BASE_DOOR[1]-5
    # nẹp chữ L: phần khuất sau mặt cánh (dưới 745) nướng lúc mở, phần thấy qua khe nướng lúc đóng
    for n, y, bk in (('tren', (hide, 789), None), ('duoi', (S.GOLA_L, hide), 1)):
        for m, x, z, q in (('goc', (IN-2, X[1]), w, 'open'), ('bep', (X[1], e), w, 'keo')): box(f'GOLA_{m}_{n}', x, y, z, 'gola', .3, bake=q if bk else 'closed', **a)
        for m, x, z, q in (('goc2', w, (IN-2, Z[1]), 'open'), ('chau', w, (Z[1], Z[4]-T), 'keo')): box(f'GOLA_{m}_{n}', x, y, z, 'gola', .3, bake=q if bk else 'closed', **b)
    for n, y, w in (('lung', g, (IN-26, IN-24)), ('duoi', (g[0], g[0]+1.6), (IN-24, IN-1)), ('tren', (g[1]-1.6, g[1]), (IN-24, IN-1))):
        box(f'GOLA_giua_{n}', (X[1], X[4]), y, w, 'gola', .3, **a); box(f'GOLA_giua_chau_{n}', w, y, (Z[1], Z[3]), 'gola', .3, **b)
    # len chân
    box('LEN_chinh', (IN-18, 3430), (0, S.KICK_H), (IN-18, IN), 'white_matte', .5, **a); box('LEN_chau', (IN-18, IN), (0, S.KICK_H), (IN, Z[4]-20), 'white_matte', .5)
    box('LEN_hoi', (0, IN), (0, S.KICK_H), (Z[4]-38, Z[4]-20), 'white_matte', .5)
