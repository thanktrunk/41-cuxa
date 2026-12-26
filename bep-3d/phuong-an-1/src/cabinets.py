"""Hệ tủ bếp, mặt đá, kính ốp, kệ 750. Kích thước lấy từ spec.py."""
import math
import spec as S
from core import box, prism, pivot, cyl, arc, set_collection

G = 1.5                      # nửa khe hở giữa 2 cánh (khe 3 mm)
FRONT = {'upper': 'white_matte', 'base': 'oak', 'tall': 'oak'}   # hoàn thiện mặc định
T = 18                       # ván thùng tủ

def slab(name, x, y, z, front, face, parent=None, **kw):
    """Mặt cánh dày 20: lớp mặt + lớp lưng 1 mm (lưng nướng sáng ở trạng thái mở)."""
    r = FRONT[front]; ex = {'front': front}
    if face == '+z':
        a = box(name, x, y, (z[0]+1, z[1]), r, .8, parent=parent, extras=ex, **kw)
        box(name+'_back', (x[0]+.8, x[1]-.8), (y[0]+.8, y[1]-.8), (z[0], z[0]+1), r, 0, parent=parent, bake='open', extras=ex)
    else:
        a = box(name, (x[0]+1, x[1]), y, z, r, .8, parent=parent, extras=ex, **kw)
        box(name+'_back', (x[0], x[0]+1), (y[0]+.8, y[1]-.8), (z[0]+.8, z[1]-.8), r, 0, parent=parent, bake='open', extras=ex)
    return a

def door(id, x, y, depth, hinge, front, label, deg=90, **extra):
    """Cánh mở quay ở mặt phẳng Z=depth, bản lề L (X nhỏ) / R (X lớn)."""
    p = f'DOOR_{id}'
    pivot(p, ((x[0]+G) if hinge == 'L' else (x[1]-G), 0, depth), 'door', open=(-deg if hinge == 'L' else deg), label=label, **extra)
    slab(f'F_{id}', (x[0]+G, x[1]-G), (y[0]+G, y[1]-G), (depth-S.DOOR_T, depth), front, '+z', p)

def door_x(id, z, y, xf, hinge, front, label, deg=90):
    """Cánh ở nhánh chậu rửa, quay mặt về +X; bản lề 'lo' (Z nhỏ) / 'hi' (Z lớn)."""
    p = f'DOOR_{id}'
    pivot(p, (xf, 0, (z[0]+G) if hinge == 'lo' else (z[1]-G)), 'door', open=(deg if hinge == 'lo' else -deg), label=label)
    slab(f'F_{id}', (xf-S.DOOR_T, xf), (y[0]+G, y[1]-G), (z[0]+G, z[1]-G), front, '+x', p)

def carcass(id, x, y, z, shelves=(), face='+z', role='white_carcass', top=True, sides=(1, 1)):
    k = dict(bake='open', bevel=.5)
    if face == '+z':
        if sides[0]: box(f'C_{id}_L', (x[0], x[0]+T), y, z, role, **k)
        if sides[1]: box(f'C_{id}_R', (x[1]-T, x[1]), y, z, role, **k)
        ix, iz = (x[0]+T, x[1]-T), (z[0]+8, z[1])
        box(f'C_{id}_K', ix, y, (z[0], z[0]+8), role, **k)
    else:
        if sides[0]: box(f'C_{id}_L', x, y, (z[0], z[0]+T), role, **k)
        if sides[1]: box(f'C_{id}_R', x, y, (z[1]-T, z[1]), role, **k)
        ix, iz = (x[0]+8, x[1]), (z[0]+T, z[1]-T)
        box(f'C_{id}_K', (x[0], x[0]+8), y, iz, role, **k)
    box(f'C_{id}_B', ix, (y[0], y[0]+T), iz, role, grain='x', **k)
    if top: box(f'C_{id}_T', ix, (y[1]-T, y[1]), iz, role, grain='x', **k)
    for i, h in enumerate(shelves): box(f'C_{id}_S{i}', ix, (h, h+T), (iz[0], iz[1]-25) if face == '+z' else iz, role, grain='x', **k)

def base():
    D, dt = S.BASE_D, S.DOOR_T; cz = (0, D-dt); by = (S.KICK_H, 737)
    X = S.BASE_X
    # --- nhánh chính
    carcass('b_goc', (20, 1150), by, cz, top=False)
    carcass('b2', (1150, 1600), by, cz, [400], top=False)
    carcass('b_bep', (1600, 2500), by, cz, [530], top=False)
    carcass('b4', (2500, 2950), by, cz, [400], top=False)
    box('F_filler_duoi', S.CORNER_FILLER, S.BASE_DOOR, (D-dt, D), FRONT['base'], .8, extras={'front': 'base'})
    door('b1', (X[0], X[1]), S.BASE_DOOR, D, 'L', 'base', 'Tủ góc mâm xoay 450', clash='DOOR_s1,DOOR_s2a')   # clash: 2 cánh này va nhau khi cùng mở
    door('b2', (X[1], X[2]), S.BASE_DOOR, D, 'L', 'base', 'Tủ dưới 450')
    y0, y1 = S.HOB_DRAWER_Y
    door('b3a', (X[2], X[3]), (50, y0), D, 'L', 'base', 'Tủ dưới bếp nấu'); door('b3b', (X[3], X[4]), (50, y0), D, 'R', 'base', 'Tủ dưới bếp nấu')
    pivot('DRAWER_hob', (X[2], y0, D), 'drawer', dx=0, dy=0, dz=400, label='Hộc kéo 900')
    slab('F_hob_dr', (X[2]+G, X[4]-G), (y0+G, y1-G), (D-dt, D), 'base', '+z', 'DRAWER_hob')
    kw = dict(parent='DRAWER_hob', bake='open', bevel=.5)
    dx = (X[2]+30, X[4]-30)
    box('DR_day', dx, (y0+18, y0+30), (100, D-dt), 'white_carcass', **kw)
    box('DR_trai', (dx[0], dx[0]+14), (y0+30, y0+110), (100, D-dt), 'white_carcass', **kw)
    box('DR_phai', (dx[1]-14, dx[1]), (y0+30, y0+110), (100, D-dt), 'white_carcass', **kw)
    box('DR_sau', (dx[0]+14, dx[1]-14), (y0+30, y0+110), (100, 114), 'white_carcass', **kw)
    door('b5', (X[4], X[5]), S.BASE_DOOR, D, 'R', 'base', 'Tủ dưới 450')
    # mâm xoay góc (nét đứt trên mặt bằng): 2 tầng, bán kính ~480
    for i, h in enumerate((150, 440)):
        ring = arc(516, 550, 470, 180, 360, 28)
        prism(f'MAM_{i}', ring, 'y', h, h+12, 'white_carcass', bake='open', bevel=1)
        edge = arc(516, 550, 470, 180, 360, 28) + arc(516, 550, 464, 360, 180, 28)
        prism(f'MAM_go_{i}', edge, 'y', h+12, h+46, 'steel', bake='open')
    cyl('MAM_truc', (516, 68, 540), 12, 660, 'steel', bake='open')
    # --- nhánh chậu rửa
    Z = S.SINK_Z; xr = (20, D-dt)
    carcass('s1', xr, by, (Z[0], Z[1]), [400], '+x', top=False); carcass('s2', xr, by, (Z[1], Z[3]), [], '+x', top=False)
    carcass('s3', xr, by, (Z[3], Z[4]-T), [400], '+x', top=False)
    door_x('s1', (Z[0], Z[1]), S.BASE_DOOR, D, 'lo', 'base', 'Tủ dưới 400')
    door_x('s2a', (Z[1], Z[2]), S.BASE_DOOR, D, 'lo', 'base', 'Tủ chậu rửa 900'); door_x('s2b', (Z[2], Z[3]), S.BASE_DOOR, D, 'hi', 'base', 'Tủ chậu rửa 900')
    door_x('s3', (Z[3], Z[4]), S.BASE_DOOR, D, 'hi', 'base', 'Tủ dưới 400')
    box('F_hoi_chau', (0, D-dt), (S.KICK_H, 770), (Z[4]-T, Z[4]), FRONT['base'], .8, extras={'front': 'base'})
    # --- khe tay nắm âm 20 + len chân
    box('GOLA_chinh', (D-dt-2, 2950), (738, 770), (D-dt-22, D-dt-2), 'gola', .5, grain='x'); box('GOLA_chau', (D-dt-22, D-dt-2), (738, 770), (D-dt-2, Z[4]-T), 'gola', .5, grain='z')
    box('LEN_chinh', (D-dt-18, 3430), (0, S.KICK_H), (D-dt-18, D-dt), 'white_matte', .5, grain='x'); box('LEN_chau', (D-dt-18, D-dt), (0, S.KICK_H), (D-dt, Z[4]-20), 'white_matte', .5)
    box('LEN_hoi', (0, D-dt), (0, S.KICK_H), (Z[4]-38, Z[4]-20), 'white_matte', .5)

def counter():
    D = S.BASE_D; ze = S.SINK_WALL_LOW_Z; y0, y1 = S.STONE; t = S.STONE_T; e = S.TALL_X[0]
    sx, sz = S.SINK['x'], S.SINK['z']; m = 12
    hole = [(sx[0]+m, sz[0]+m), (sx[1]-m, sz[0]+m), (sx[1]-m, sz[1]-m), (sx[0]+m, sz[1]-m)]
    prism('DA_mat', [(0, 0), (e, 0), (e, D), (D, D), (D, ze), (0, ze)], 'y', y1-t, y1, 'marble', bevel=.7, holes=[hole], seed=False)
    k = dict(bevel=0, seed=False)
    # nẹp lên hết đoạn vát .7 của mặt đá, không vát: mép 40 liền khối, không hở khe
    box('DA_mui_chinh', (D-20, e), (y0, y1-t+.7), (D-20, D), 'marble', grain='x', **k)
    box('DA_mui_chau', (D-20, D), (y0, y1-t+.7), (D, ze-20), 'marble', grain='z', **k)
    box('DA_mui_hoi', (0, D), (y0, y1-t+.7), (ze-20, ze), 'marble', grain='x', **k)

def splash():
    y0, y1 = S.SPLASH_Y; e = S.TALL_X[0]; t = 6; c = S.COL5; h = S.HOOD_X
    k = dict(seed=False, bevel=.6)
    box('KINH_1', (t, c['x'][0]-t), (y0, y1), (0, t), 'splash', **k)
    box('KINH_cot_L', (c['x'][0]-t, c['x'][0]), (y0, y1), (0, c['z'][1]+t), 'splash', **k)
    box('KINH_cot', (c['x'][0], c['x'][1]), (y0, y1), (c['z'][1], c['z'][1]+t), 'splash', **k)
    box('KINH_cot_R', (c['x'][1], c['x'][1]+t), (y0, y1), (0, c['z'][1]+t), 'splash', **k)
    prism('KINH_2', [(c['x'][1]+t, y0), (e, y0), (e, y1), (h[1], y1), (h[1], S.HOOD['top']), (h[0], S.HOOD['top']), (h[0], y1), (c['x'][1]+t, y1)], 'z', 0, t, 'splash', bevel=.6, seed=False)
    prism('KINH_chau', [(0, y0), (S.SINK_WALL_LOW_Z, y0), (S.SINK_WALL_LOW_Z, S.SINK_WALL_LOW_H), (S.SINK_WALL_FULL_Z, S.SINK_WALL_LOW_H), (S.SINK_WALL_FULL_Z, y1), (0, y1)], 'x', 0, t, 'splash', bevel=.6, seed=False)

def upper():
    W = FRONT['upper']; ex = {'front': 'upper'}; dt = S.DOOR_T
    # hàng trên cùng sâu 600
    X = S.TOP_X; D = S.TOP_D
    for i in range(0, 10, 2):
        x = (X[i], X[i+2]); carcass(f't{i//2}', x, S.TOP_Y, (0, D-dt), [2490])
        lb = f'Tủ trên {x[1]-x[0]}'
        door(f't{i}', (X[i], X[i+1]), S.TOP_Y, D, 'L', 'upper', lb); door(f't{i+1}', (X[i+1], X[i+2]), S.TOP_Y, D, 'R', 'upper', lb)
    box('NEP_tran', (0, 4230), S.TOP_FILLER, (D-dt-18, D-dt), W, .5, extras=ex)
    box('DAY_tren', (0, 2950), (S.TOP_Y[0]-1, S.TOP_Y[0]), (S.MID_D-dt, D-dt), W, 0, extras=ex)
    # hàng giữa sâu 400
    D = S.MID_D; y = S.MID_Y
    o = S.OPEN_SHELF; oz = (0, D)      # kệ hở 2 ô 350, ván gỗ
    k = dict(bevel=.8)
    box('KE_L', (0, T), y, oz, 'oak', **k); box('KE_R', (o['x'][1]-T, o['x'][1]), y, oz, 'oak', **k); box('KE_lung', (T, o['x'][1]-T), y, (0, 8), 'oak', **k)
    for n, h in (('day', y[0]), ('giua', o['mid']-T/2), ('noc', y[1]-T-1)): box(f'KE_{n}', (T, o['x'][1]-T), (h, h+T), (8, D), 'oak', grain='x', **k)
    box('F_filler_tren', S.MID_FILLER, y, (D-dt, D), W, .8, extras=ex)
    carcass('m1', (700, 1600), y, (0, D-dt), [1850]); carcass('m2', (1600, 2500), S.HOOD_CAB_Y, (0, D-dt)); carcass('m3', (2500, 2950), y, (0, D-dt), [1850])
    for i, (a, b, h) in enumerate(S.MID_DOORS): door(f'm{i}', (a, b), y, D, h, 'upper', 'Tủ treo 900')
    door('m2a', (1600, 2050), S.HOOD_CAB_Y, D, 'L', 'upper', 'Tủ máy hút mùi 900'); door('m2b', (2050, 2500), S.HOOD_CAB_Y, D, 'R', 'upper', 'Tủ máy hút mùi 900')
    door('m3', (2500, 2950), y, D, 'R', 'upper', 'Tủ treo 450')
    for n, x, h in (('1', (600, 1600), y[0]), ('2', (1600, 2500), S.HOOD_CAB_Y[0]), ('3', (2500, 2950), y[0])):
        box(f'DAY_giua{n}', x, (h-1, h), (0, D-dt), W, 0, extras=ex)
    for n, x in (('a', (1598.5, 1600)), ('b', (2500, 2501.5))): box(f'HOI_hut_{n}', x, (y[0], 1700), (0, D-dt), W, 0, extras=ex)
    # LED hắt dưới tủ treo
    for n, x in (('1', (30, 570)), ('2', (640, 1580)), ('3', (2520, 2935))):
        box(f'LED_{n}', x, (y[0]-6, y[0]-1.2), (D-60, D-46), 'led_warm', .3, bake='none')

def tall():
    D = S.BASE_D; dt = S.DOOR_T; x, y = S.TALL_X, S.TALL_Y; role = FRONT['tall']; ex = {'front': 'tall'}
    carcass('cao', x, y, (0, D-dt), [440, 800, 1160, 1500], role='oak')
    box('HOI_cao', (x[0]-1, x[0]), (S.KICK_H, y[1]), (0, D-dt), role, 0, extras=ex)
    g = S.TALL_GLASS; p = 'DOOR_cao'
    pivot(p, (x[1]-G, 0, D), 'door', open=90, label='Tủ kho cánh kính 480')
    outer = [(x[0]+G, y[0]+G), (x[1]-G, y[0]+G), (x[1]-G, y[1]-G), (x[0]+G, y[1]-G)]
    hole = [(g['x'][0], g['y'][0]), (g['x'][1], g['y'][0]), (g['x'][1], g['y'][1]), (g['x'][0], g['y'][1])]
    prism('F_cao', outer, 'z', D-dt, D, role, bevel=.8, holes=[hole], parent=p, extras=ex)
    # kính sọc: sóng 12 mm
    n = 27; w = (g['x'][1]-g['x'][0]+8)/n; x0 = g['x'][0]-4; front = []
    for i in range(n):
        for j in range(6): t = j/6; front.append((x0+(i+t)*w, D-9+1.6*math.sin(math.pi*t)))
    front.append((x0+n*w, D-9))
    prism('KINH_soc', front+[(x0+n*w, D-13), (x0, D-13)], 'y', g['y'][0]-4, g['y'][1]+4, 'glass_reeded', parent=p, bake='none', auto_angle=70)
    # khoang tủ lạnh + tủ trên nóc
    oy = S.OVER_Y; X = S.OVER_X
    carcass('o1', (X[0], X[1]), oy, (0, D-dt)); carcass('o2', (X[1], X[3]), oy, (0, D-dt))
    door('o1', (X[0], X[1]), oy, D, 'R', 'upper', 'Tủ trên 480'); door('o2', (X[1], X[2]), oy, D, 'L', 'upper', 'Tủ trên tủ lạnh 800'); door('o3', (X[2], X[3]), oy, D, 'R', 'upper', 'Tủ trên tủ lạnh 800')
    box('HOI_o1', (x[0]-1, x[0]), (oy[0], oy[1]-1), (S.MID_D, D-dt), FRONT['upper'], 0, extras={'front': 'upper'})   # hông lộ ra trước hàng tủ treo
    box('DAY_tulanh', (X[1], S.END_PANEL[0]), (oy[0]-1, oy[0]), (0, D-dt), 'white_matte', 0)
    box('HOI_cao_phai', (x[1]-1, x[1]+1), (0, y[1]), (0, D-dt), role, 0, extras=ex)
    box('HOI_phai', S.END_PANEL, (0, oy[0]-1), (0, D), role, .8, extras=ex)
    box('HOI_phai_tren', (4230, 4231), (oy[0], S.CEIL), (0, D-dt), FRONT['upper'], 0, extras={'front': 'upper'})

def shelf750():
    s = S.SHELF; x0, x1 = s['x']; z = (0, 600); t = s['t']; k = dict(bevel=.8)
    x0 += 2
    box('KE750_L', (x0, x0+20), (0, s['h']-s['top']), z, 'oak', **k); box('KE750_R', (x1-20, x1), (0, s['h']-s['top']), z, 'oak', **k)
    box('KE750_lung', (x0+20, x1-20), (0, s['h']-s['top']), (0, 10), 'oak', **k)
    box('KE750_noc', (x0, x1), (s['h']-s['top'], s['h']), z, 'oak', grain='x', **k)
    box('KE750_de', (x0+20, x1-20), (0, s['base']), (10, z[1]-2), 'oak', grain='x', **k)
    for i in (1, 2):
        h = s['base']+i*s['gap']+(i-1)*t; box(f'KE750_{i}', (x0+20, x1-20), (h, h+t), (10, z[1]-2), 'oak', grain='x', **k)

def build_all():
    set_collection('TuBep'); base(); counter(); splash(); upper(); tall(); shelf750()
