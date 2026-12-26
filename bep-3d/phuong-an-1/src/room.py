"""Vỏ phòng: sàn, tường, cột, trần, cửa sổ lấy sáng, cầu thang."""
import math
import spec as S
from core import box, prism, cyl, set_collection

XL, XR = -2400, 4980          # giới hạn dựng bối cảnh theo chiều dài nhà (ngoài phạm vi bản vẽ)
H = S.CEIL; T = S.WALL_T; D = S.ROOM_D

def shell():
    k = dict(bevel=0, seed=False)
    zcut = {'hide': 'z>3.28'}; ycut = {'hide': 'y>2.83'}; xr = {'hide': 'x>4.95'}; xl = {'hide': 'x<-2.38'}
    box('SAN', (XL-T, XR+T), (-60, 0), (-T, D+T), 'floor', **k)
    box('TUONG_chinh', (-T, XR+T), (0, H), (-T, 0), 'wall', **k)
    box('TUONG_chau', (-T, 0), (0, H), (0, S.SINK_WALL_FULL_Z), 'wall', extras={'hide': 'x<-0.12'}, **k)
    box('TUONG_ngang', (XL, -T), (0, H), (1300, 1400), 'wall', extras={'hide': 'z<1.28'}, **k)
    box('TUONG_lung', (-T, 0), (0, S.SINK_WALL_LOW_H-20), (S.SINK_WALL_FULL_Z, S.SINK_WALL_LOW_Z), 'wall', **k)
    box('DA_nap_tuong_lung', (-T-8, 8), (S.SINK_WALL_LOW_H-20, S.SINK_WALL_LOW_H), (S.SINK_WALL_FULL_Z+.5, S.SINK_WALL_LOW_Z+8), 'marble', 1.5, seed=False)
    box('TUONG_doi_dien', (XL-T, XR+T), (0, H), (D, D+T), 'wall', extras=zcut, **k)
    box('COT_5', S.COL5['x'], (0, H), (0, S.COL5['z'][1]), 'wall', **k); box('COT_4', S.COL4['x'], (0, H), (0, S.COL4['z'][1]), 'wall', **k)
    box('COT_5b', S.COL5['x'], (0, H), (D-100, D), 'wall', extras=zcut, **k); box('COT_4b', S.COL4['x'], (0, H), (D-100, D), 'wall', extras=zcut, **k)
    box('TRAN', (XL-T, 4230), (H, H+150), (-T, D+T), 'ceiling', extras=ycut, **k)
    box('TRAN_truoc_thang', (4230, XR+T), (H, H+150), (2310, D+T), 'ceiling', extras=ycut, **k)
    # đầu phòng phía trái: cửa sổ lớn lấy sáng (bối cảnh)
    wz, wy = (1650, 3080), (250, 2500)
    prism('TUONG_cuaso', [(1400, 0), (D, 0), (D, H), (1400, H)], 'x', XL-T, XL, 'wall', holes=[[(wz[0], wy[0]), (wz[1], wy[0]), (wz[1], wy[1]), (wz[0], wy[1])]], seed=False, extras=xl)
    f = 45
    for n, a, b in (('d', wz, (wy[0], wy[0]+f)), ('t', wz, (wy[1]-f, wy[1])), ('l', (wz[0], wz[0]+f), wy), ('r', (wz[1]-f, wz[1]), wy), ('m', ((wz[0]+wz[1])/2-f/2, (wz[0]+wz[1])/2+f/2), wy)):
        box(f'KHUNG_{n}', (XL-70, XL-20), b, a, 'white_matte', 1, extras=xl)
    # mặt cắt tường (chỉ thấy khi trần được ẩn đi)
    c = (H+1, H+3); q = dict(bevel=0, seed=False, bake='none')
    for i, (x, z) in enumerate((((-T, XR+T), (-T, 0)), ((-T, 0), (0, S.SINK_WALL_FULL_Z)), ((XL, -T), (1300, 1400)), ((XL-T, XL), (1300, D+T)), ((XR, XR+T), (0, D)), ((XL, XR), (D, D+T)), ((600, 800), (D-100, D)), ((3994, 4230), (D-100, D)))):
        ex = zcut if z[0] >= D-100 else (xr if x[0] >= XR else None)
        box(f'MATCAT_{i}', x, c, z, 'section', extras=ex, **q)
        if ex: box(f'MATCAT_san{i}', x, (.4, 1.4), z, 'section', **q)
    for n, x, e in (('p', (XR, XR+T), xr), ('t', (XL-T, XL), xl)): box(f'MATCAT_dau_{n}', x, (0, H), (D+.5, D+2), 'section', extras=e, **q)
    box('MATCAT_tu', (0, 4230), (H+1, H+2), (0, 582), 'section_light', **q)
    # rèm voan
    n = 150; za, zb = 1480, 3250; w = [(XL+95+22*math.sin(i*.62)+9*math.sin(i*.23), za+(zb-za)*i/n) for i in range(n+1)]
    prism('REM', w+[(x+2, z) for x, z in reversed(w)], 'y', 15, H-60, 'curtain', bake='none', auto_angle=80, extras=xl)
    box('REM_thanh', (XL+60, XL+130), (H-60, H-35), (za-30, zb+30), 'white_matte', 1, extras=xl)
    # cuối phòng phía phải: tường sau cầu thang; giếng thang
    box('TUONG_thang', (XR, XR+T), (0, H), (-T, D), 'wall', extras=xr, **k); box('GIENG_phai', (XR, XR+T), (H, 4300), (-T, D+T), 'wall', extras=ycut, **k)
    box('GIENG_sau', (4230, XR), (H, 4300), (-T, 0), 'wall', extras=ycut, **k); box('GIENG_trai', (4130, 4230), (H+150, 4300), (-T, 2410), 'wall', extras=ycut, **k)
    box('GIENG_truoc', (4230, XR), (H+150, 4300), (2310, 2410), 'wall', extras=ycut, **k); box('GIENG_nap', (4130, XR+T), (4300, 4350), (-T, 2410), 'ceiling', extras=ycut, **k)
    # đèn âm trần
    for i, (x, z) in enumerate(((900, 1000), (2050, 1000), (3200, 1000), (900, 2300), (2050, 2300), (3200, 2300), (-1200, 2300))):
        cyl(f'DEN_vien{i}', (x, H-3, z), 52, 3, 'white_matte', extras=ycut); cyl(f'DEN_{i}', (x, H-4.5, z), 38, 1.5, 'downlight', bake='none', extras=ycut)

def stair():
    """Cầu thang vẽ tối giản: 6 bậc 230 + 2 bậc rẽ quạt theo nét mặt bằng, cao độ giả định."""
    s = S.STAIR; x0, x1 = s['x']; x0 += 1; g = {'group': 'stair'}
    n, tr, r, z0, y0 = s['n'], s['tread'], s['riser'], s['z0'], s['y0']; ze = z0+n*tr
    pts = [(z0, y0-30)]
    for i in range(n): pts += [(z0+i*tr, y0+(i+1)*r-30), (z0+(i+1)*tr, y0+(i+1)*r-30)]
    drop = 150; pts += [(ze, y0+n*r-drop), (z0, y0-drop)]
    prism('THANG_ban', pts, 'x', x0, x1, 'wall', seed=False, extras=g)
    for i in range(n): box(f'THANG_bac{i}', (x0, x1), (y0+(i+1)*r-30, y0+(i+1)*r), (z0+i*tr-15, z0+(i+1)*tr), 'oak', 2, grain='x', extras=g)
    a, b = (x0, 333), (x1, 912); cy = s['corner_y']
    prism('THANG_quat1', [(x0, 0), (x0, 332), (x1, 911), (x1, 0)], 'y', cy-58, cy-30, 'wall', seed=False, extras=g); prism('THANG_quat1_mat', [(x0-6, 101), (x0-6, 331), (x1, 910), (x1, 0), (x0, 0), (x0, 101)], 'y', cy-30, cy, 'oak', bevel=2, grain='x', extras=g)
    prism('THANG_quat2', [a, (x0, z0), (x1, z0), b], 'y', cy-58, y0-30, 'wall', seed=False, extras=g); prism('THANG_quat2_mat', [(x0-6, 318), (x0-6, z0), (x1, z0), (x1, 897)], 'y', y0-30, y0, 'oak', bevel=2, grain='x', extras=g)
    prism('THANG_kinh', [(z0-40, y0-60), (ze-6, y0+n*r-70), (ze-6, H-8), (1180, H-8), (z0-40, y0+880)], 'x', x0+20, x0+30, 'glass_clear', bake='none', extras=g)

def build_all():
    set_collection('Phong'); shell(); stair()
