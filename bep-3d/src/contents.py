"""Đồ dùng trong tủ dưới, xếp theo công năng từng ngăn (minh hoạ, không thuộc bản vẽ). Nướng sáng cùng ngăn kéo chứa nó."""
import math
import spec as S
from core import prism, cyl, lathe, tube, rrect
from base import Frame, inner

N = [0]
class Bin:
    """Khoang ngăn kéo với gốc ở góc trong bên trái: u ngang, w sâu (0 = lưng), y từ mặt đáy."""
    def __init__(s, id):
        d = next(d for d in S.DRAWERS if d[0] == id); s.f = Frame(d[1]); (s.u0, u1), s.y, (s.w0, w1), s.h = inner(id)
        s.U, s.W = u1-s.u0, w1-s.w0; s.k = dict(parent=f'KEO_{id}', bake=f'd{d[5]}', extras={'group': 'dotu'}); s.id = id
    def n(s, t): N[0] += 1; return f'DO_{s.id}_{t}{N[0]}'
    def box(s, u, y, w, role, bevel=1, **k):
        return s.f.box(s.n('h'), (s.u0+u[0], s.u0+u[1]), (s.y+y[0], s.y+y[1]), (s.w0+w[0], s.w0+w[1]), role, bevel, **s.k, **k)
    def spin(s, u, w, prof, role, y=0, seg=32): return lathe(s.n('t'), s.f.at(s.u0+u, s.y+y+.3, s.w0+w), prof, role, seg=seg, **s.k)
    def flat(s, pts, y, role, holes=(), **k):
        o = lambda q: s.f.poly([(s.u0+u, s.w0+w) for u, w in q])
        return prism(s.n('p'), o(pts), 'y', s.y+y[0], s.y+y[1], role, holes=[o(h) for h in holes], **s.k, **k)
    def tube(s, pts, r, role, **k): return tube(s.n('o'), [s.f.at(s.u0+u, s.y+y, s.w0+w) for u, y, w in pts], r, role, **s.k, **k)
    def fence(s, us=(), ws=(), h=60, t=8, role='oak'):
        """Vách chia gỗ: us = vách dọc (u, w đầu, w cuối), ws = vách ngang (w, u đầu, u cuối)."""
        for u, a, b in us: s.box((u-t/2, u+t/2), (0, h), (a, b), role, .8, grain='w')
        for w, a, b in ws: s.box((a, b), (0, h), (w-t/2, w+t/2), role, .8)

class Tray(Bin):
    """Như Bin nhưng đặt trong tủ góc (toạ độ X, Z tuyệt đối), gắn vào mâm xoay hoặc đứng yên."""
    def __init__(s, y, parent=None): s.f = Frame('chinh'); s.u0 = s.w0 = 0; s.y = y; s.id = 'goc'; s.k = dict(parent=parent, bake='open', extras={'group': 'dotu'})

# ---------------------------------------------------------------- hình các món đồ
def cup(r, h, t=3, foot=.45, flare=.8): return [(0, 0), (r*foot, 0), (r*(foot+.04), 3), (r*flare, h*.45), (r, h), (r-t, h), (r*flare-t, h*.47), (r*foot-2, 8), (0, 7)]
def plate(r): return [(0, 0), (r*.58, 0), (r, 13), (r, 15.5), (r*.58, 3.5), (0, 3.5)]
def pot(b, u, w, r, h, role, lid='inox', knob='walnut', y=0, ears=True, along='u'):
    b.spin(u, w, [(0, 0), (r-7, 0), (r, 8), (r, h), (0, h)], role, y, 40); b.spin(u, w, [(0, 0), (r+3, 0), (r+3, 4), (r*.7, 15), (r*.25, 21), (0, 22)], lid, y+h, 40)
    b.spin(u, w, [(0, 0), (7, 0), (7, 9), (16, 14), (16, 21), (0, 23)], knob, y+h+21, 20)
    if ears:
        for s in (-1, 1):
            q = [(s*(r-3), h-20, -32), (s*(r+17), h-18, -27), (s*(r+23), h-18, 0), (s*(r+17), h-18, 27), (s*(r-3), h-20, 32)]
            b.tube([(u+a, y+c, w+d) if along == 'u' else (u+d, y+c, w+a) for a, c, d in q], 5, role, seg=8)
def pan(b, u, w, r, role, ang, L=175, h=46, y=0, grip='walnut'):
    b.spin(u, w, [(0, 0), (r*.78, 0), (r, h), (r-3, h), (r*.78-2, 4), (0, 4)], role, y, 40)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); pt = lambda d, e: (u+c*d-s*e, w+s*d+c*e)
    b.flat([pt(r-4, -8), pt(r+45, -8), pt(r+45, 8), pt(r-4, 8)], (y+h-12, y+h-5), 'inox', bevel=1)
    b.flat([pt(r+38, -10), pt(r+L, -13), pt(r+L+8, 0), pt(r+L, 13), pt(r+38, 10)], (y+h-17, y+h), grip, bevel=4)
def bottle(b, u, w, r, h, role, cap, neck=.36, band=None):
    s = h*.68; b.spin(u, w, [(0, 0), (r-2, 0), (r, 3), (r, s), (r*.86, s+r*.45), (r*neck, s+r*1.05), (r*neck, h-20), (0, h-20)], role, seg=28)
    b.spin(u, w, [(0, 0), (r*neck+2.5, 0), (r*neck+2.5, 20), (r*neck+1, 22), (0, 22)], cap, h-22, 20)
    if band: b.spin(u, w, [(r+.4, 0), (r+.9, 0), (r+.9, s*.42), (r+.4, s*.42), (r+.4, 0)], band, s*.3, 28)
def jar(b, u, w, r, h, role, lid, y=0):
    b.spin(u, w, [(0, 0), (r-3, 0), (r, 3), (r, h-5), (r-3, h), (0, h)], role, y, 28); b.spin(u, w, [(0, 0), (r-.5, 0), (r+.5, 1), (r+.5, 14), (r-1, 16), (0, 16)], lid, y+h, 28)
def nest(b, u, w, hs, role, r=16, step=16, inset=7):
    """Hộp nhựa không nắp xếp lồng vào nhau, nhìn từ trên thấy từng cỡ."""
    for i, h in enumerate(hs):
        d = i*inset; o = rrect(u[0]+d, u[1]-d, w[0]+d, w[1]-d, r, 5); n = rrect(u[0]+d+3, u[1]-d-3, w[0]+d+3, w[1]-d-3, r-3, 5); y = i*step+.3
        b.flat(o, (y, y+4), role[i % len(role)]); b.flat(o, (y+4, y+h), role[i % len(role)], holes=[n], bevel=1)
def open_jar(b, u, w, r, h, role, fill):
    """Hũ nắp trong: vẽ như để hở, thấy đồ bên trong."""
    b.spin(u, w, [(0, 0), (r-3, 0), (r, 3), (r, h-3), (r-1, h), (r-4, h), (r-4, h-22), (0, h-22)], role, 0, 32); b.spin(u, w, [(0, 0), (r-4.5, 0), (r-4.5, 6), (r*.5, 8), (0, 9)], fill, h-21.5, 32)
def ext(pts, u, w, up=True): return [(u+a, w+(c if up else -c)) for a, c in pts]
def oval(cu, cw, a, c, a0, a1, n=12): return [(cu+a*math.cos(math.radians(a0+(a1-a0)*i/n)), cw+c*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def spoon(L=195, w=20): return oval(0, 34, w, 34, 100, 440, 20) + [(6, L-10), (0, L), (-6, L-10)]
def fork(L=195):
    t = []
    for i, x in enumerate((-9, -3, 3, 9)): t += [(x-1.8, 40), (x-1.4, 0), (x+1.4, 0), (x+1.8, 40)]
    return t + [(11, 56), (4, 72), (6, L-10), (0, L), (-6, L-10), (-4, 72), (-11, 56)]
def knife(L=215, blade=115, w=20): return [(0, 0), (w*.75, 26), (w, blade), (w-2, blade+2), (w-1, L-6), (w-8, L), (2, L-3), (0, blade)]

# ---------------------------------------------------------------- từng ngăn
def soan():
    b = Bin('soan_3'); U, W = b.U, b.W; c = [0, 78, 156, 234, U]
    b.fence([(u, 0, W-6) for u in c[1:4]], [(118, 0, c[3])], 48)
    for i in range(6): b.flat(ext(spoon(), 24+(i % 2)*30, 132+i*17), (1+i*2.4, 3.2+i*2.4), 'inox')
    for i in range(6): b.flat(ext(fork(), 102+(i % 2)*30, 132+i*17), (1+i*2.4, 3.2+i*2.4), 'inox')
    for i in range(10): b.box((164+(i % 5)*13.5, 172+(i % 5)*13.5), (1+(i//5)*8.6, 9+(i//5)*8.6), (150+(i*7) % 11, 392+(i*7) % 11), ('walnut', 'oak')[(i//5+i) % 2], 1.5, grain='w')
    for i, (u, L, bl, w) in enumerate(((246, 330, 205, 34), (292, 290, 170, 28), (334, 230, 118, 20))):
        o = knife(L, bl, w); b.flat([(u+x, 24+y) for x, y in o if y <= bl+2] + [(u, 24+bl)], (3, 5), 'inox'); b.flat([(u, 24+bl), (u+w-2, 24+bl), (u+w-1, 24+L-6), (u+w-8, 24+L), (u+2, 24+L-3)], (1, 15), 'walnut', bevel=3)
    for i in range(4): b.flat([((22, 52, 100, 132)[i]+x*.66, 4+y*.62) for x, y in spoon(165, 20)], (1, 3), 'inox')
    b.box((166, 226), (1, 22), (14, 104), 'sand', 3)
    b = Bin('soan_2'); U = b.U
    for i in range(8): b.spin(121, W-126, plate(114), 'ceramic', i*8.5, 40)
    for i in range(6): b.spin(108, 116, plate(98), ('ceramic', 'sand')[i > 3], i*8.5, 40)
    for j in range(4):
        for i in range(4 if j % 3 else 3): b.spin(U-62, 62+j*121, cup(57, 54), ('ceramic', 'sand')[j == 2], i*19, 32)
    b.fence([(U-126, 0, W-6)], (), 90)
    b = Bin('soan_1'); U = b.U
    nest(b, (10, 196), (W-232, W-12), (96, 92, 88), ('ceramic', 'sand', 'ceramic')); nest(b, (210, U-10), (W-232, W-12), (120, 112), ('ceramic', 'ceramic')); nest(b, (210, U-10), (12, W-250), (110, 104, 98), ('sand', 'ceramic', 'sand'))
    b.fence([(200, 0, W-246)], [(W-242, 0, U)], 90)
    for i in range(7): b.box((16+i*25, 24+i*25), (.5, (168, 160, 150)[i % 3]), (14, (226, 214, 200)[i % 3]), ('ceramic', 'sand')[i % 2], 3)      # nắp dựng đứng

def bep():
    b = Bin('bep_3'); U, W = b.U, b.W; c = [0, 150, 300, 540, 690, U]
    b.fence([(u, 0, W-6) for u in c[1:5]], [(150, c[2], c[3])], 44)
    lad = lambda u, L, r, w: (b.spin(u, w+r, cup(r, 26, 2, .5, .85), 'inox', 1, 28), b.flat([(u-6, w+2*r-4), (u+6, w+2*r-4), (u+9, w+L), (u-9, w+L)], (18, 21), 'inox'))
    lad(48, 330, 40, 24); lad(108, 300, 34, 110)
    for u, L, w in ((190, 350, 34), (257, 330, 30)):
        b.flat([(u-w, 24), (u+w, 24), (u+w-4, 100), (u+8, 122), (u-8, 122), (u-w+4, 100)], (4, 6.5), 'inox'); b.flat([(u-7, 118), (u+7, 118), (u+10, L), (u, L+8), (u-10, L)], (3, 15), 'walnut', bevel=3)
    for i in range(3): b.flat([(332+i*62+x*1.25, 172+y*1.45) for x, y in spoon(200, 21)], (2, 12), ('oak', 'walnut', 'oak')[i], bevel=2.5)
    for i in range(2): b.box((c[2]+14+i*114, c[2]+116+i*114), (1, 40), (16, 134), ('ceramic', 'sand')[i], 3)
    for s in (-1, 1): b.flat([(615+s*7, 440), (615+s*26, 60), (615+s*20, 30), (615+s*12, 34), (615+s*17, 62), (615+s*1, 440)], (4, 10), 'inox', bevel=1)
    b.flat(rrect(604, 626, 420, 452, 9, 4), (2, 14), 'walnut', bevel=2)
    b.spin(757, 90, cup(52, 30, 2, .5, .85), 'inox', 1, 28); b.box((748, 766), (16, 26), (140, 420), 'walnut', 4, grain='w')
    b = Bin('bep_2'); pan(b, 150, 150, 138, 'cast_iron', 78, 165); pan(b, 420, 336, 118, 'cast_iron', -100, 150); pan(b, 420, 336, 100, 'inox', -70, 160, 40, 19)
    for u, w, rs in ((690, 340, (112, 100)), (668, 118, (96, 84))):              # nắp vung nằm úp, ngăn cao lọt lòng 133
        for i, r in enumerate(rs): b.spin(u, w, [(0, 0), (r+3, 0), (r+3, 4), (r*.7, 15), (r*.25, 21), (0, 22)], ('inox', 'ceramic')[i], i*44, 40); b.spin(u, w, [(0, 0), (7, 0), (7, 9), (16, 14), (16, 21), (0, 23)], 'walnut', i*44+21, 20)
    b.fence([(552, 0, W-6)], (), 80)
    b = Bin('bep_1'); pot(b, 150, 330, 122, 128, 'inox'); pot(b, 411, 332, 102, 122, 'ceramic', 'ceramic', 'brass', along='w'); pot(b, 672, 326, 126, 138, 'inox'); pot(b, 285, 112, 88, 92, 'inox'); pot(b, 520, 112, 84, 88, 'ceramic', 'ceramic', 'brass')

def giavi():
    b = Bin('giavi_2'); U, W = b.U, b.W
    b.fence([(U/2, 168, W-6)], [(168, 0, U), (330, 0, U)], 96)
    for i, (r, h, role, cap, band) in enumerate(((40, 305, 'sand', 'oak', None), (38, 285, 'amber', 'walnut', 'ceramic'), (38, 285, 'amber', 'walnut', 'ceramic'), (36, 270, 'olive', 'inox', 'sand'))): bottle(b, 50+i*92, 82, r, h, role, cap, band=band)
    for i in range(2): bottle(b, 48+i*92, 248, 32, 232, ('olive', 'amber')[i], ('oak', 'inox')[i], band='ceramic')
    for i in range(2): bottle(b, U/2+48+i*92, 248, 32, 215, ('amber', 'ceramic')[i], 'walnut', band=(None, 'sand')[i])
    for j in range(2):
        for i in range(4): jar(b, 48+i*92+(0 if i < 2 else 2), 375+j*72, 31, 96, ('ceramic', 'sand', 'walnut', 'ceramic')[(i+j) % 4], 'oak')
    b = Bin('giavi_1'); o = lambda d: rrect(12+d, U-12-d, W-262+d, W-14-d, 22-d, 5)           # hộp gạo 10 kg, nắp trong
    b.flat(o(0), (0, 5), 'ceramic'); b.flat(o(0), (5, 160), 'ceramic', holes=[o(5)], bevel=1.5); b.flat(o(5.5), (5.3, 118), 'linen')
    b.spin(U/2-52, W-140, cup(44, 40, 3, .6, .9), 'oak', 118, 32); b.flat([(U/2-14, W-148), (U/2+92, W-150), (U/2+98, W-140), (U/2+92, W-130), (U/2-14, W-132)], (146, 156), 'oak', bevel=3)
    for i in range(3): open_jar(b, 62+i*122, 62, 54, 160, 'ceramic', ('walnut', 'olive', 'amber')[i])
    for i in range(3): open_jar(b, 62+i*122, 170, 50, 130, 'ceramic', ('sand', 'walnut', 'oak')[i])

def chau():
    b = Bin('chau_2'); U, W = b.U, b.W; c = S.SINK_CUT; l = c['z'][0]-b.u0; r = c['z'][1]-b.u0; f = c['x'][1]-b.w0+20       # cánh trái, cánh phải, dải trước
    for i, (role, cap) in enumerate((('sand', 'ceramic'), ('olive', 'ceramic'))): bottle(b, 48, 60+i*96, 36, 182, role, cap, .4, 'ceramic')
    bottle(b, 118, 60, 27, 165, 'ceramic', 'walnut', .4); b.box((92, 142), (0, 88), (122, 206), 'ceramic', 4)
    b.box((14, 142), (0, 70), (232, 300), 'sand', 4)
    for i in range(3): b.box((l+24+i*92, l+100+i*92), (5.3, 35), (f+18, f+74), ('sand', 'olive', 'sand')[i], 7)
    b.box((l+20, l+300), (0, 5), (f+10, f+82), 'ceramic', 2)
    for i in range(3): cyl(b.n('khan'), b.f.at(b.u0+l+350+i*62, b.y, b.w0+f+46), 28, 105, ('ceramic', 'linen', 'ceramic')[i], seg=28, bevel=5, **b.k)
    for i in range(4): b.box((r+22, U-14), (i*20, i*20+18), (30, 200), ('linen', 'ceramic')[i % 2], 7)
    b.box((r+22, U-14), (0, 95), (208, 298), 'ceramic', 4); bottle(b, 60, W-60, 34, 176, 'ceramic', 'walnut', .4); b.box((r+30, U-24), (0, 58), (f+8, f+86), 'sand', 4)
    b = Bin('chau_1'); basin = lambda u, w, r, h, role, y=0: b.spin(u, w, [(0, 0), (r*.7, 0), (r*.76, 4), (r-5, h-4), (r+5, h), (r+5, h+2.5), (r-7, h), (r*.73, 7), (0, 5)], role, y, 48)
    basin(170, 318, 150, 112, 'inox'); basin(170, 318, 136, 104, 'ceramic', 20); basin(170, 318, 120, 92, 'sand', 40)
    basin(455, 332, 122, 100, 'ceramic'); basin(455, 332, 106, 88, 'inox', 20)
    b.fence([(598, 0, W-6)], (), 110)
    for i, (u, w, r, h, role) in enumerate(((655, 70, 44, 180, 'ceramic'), (755, 70, 44, 180, 'sand'), (655, 176, 40, 172, 'olive'), (755, 176, 40, 172, 'ceramic'))): bottle(b, u, w, r, h, role, 'walnut', .4, 'sand' if role == 'ceramic' else 'ceramic')
    for i in range(5): b.box((620, 796), (i*22, i*22+20), (258, 440), ('linen', 'ceramic', 'sand')[i % 3], 8)
    for i in range(3): b.box((330+i*84, 402+i*84), (0, 118), (24, 176), ('sand', 'ceramic', 'sand')[i], 4)

def rac():
    """Bộ thùng 20 + 10 + 10 lít cao 420 trong khung kéo, túi rác dựng ở vách sau."""
    b = Bin('rac_1'); U, W = b.U, b.W; g = 6; h = 420; f = 172; a = W-f-8          # f: chiều sâu thùng 20 lít phía trước; hai thùng 10 lít sau nó
    for i, (u, w, role) in enumerate((((g, U-g), (W-f, W-g), 'ceramic'), ((g, U/2-3), (a-168, a), 'sand'), ((U/2+3, U-g), (a-168, a), 'olive'))):
        o, n = rrect(*u, *w, 24, 5), rrect(u[0]+4, u[1]-4, w[0]+4, w[1]-4, 20, 5)
        b.flat(o, (0, 5), role); b.flat(o, (5, h), role, holes=[n]); b.flat(rrect(u[0]-3, u[1]+3, w[0]-3, w[1]+3, 26, 5), (h, h+9), 'white_matte', holes=[n], bevel=1.5)
        b.flat(rrect(u[0]+5, u[1]-5, w[0]+5, w[1]-5, 19, 5), (150-i*30, 152-i*30), 'linen')
    b.box((0, U), (b.h-26, b.h-20), (0, 60), 'white_matte', 1)
    for i in range(3): cyl(b.n('tui'), b.f.at(b.u0+56+i*104, b.y+b.h-19.5, b.w0+31), 25, 200, ('olive', 'ceramic', 'sand')[i], seg=28, bevel=4, **b.k)

def goc():
    m = S.CAROUSEL; (cx, cz), R = m['c'], m['r']; at = lambda a, r: (cx+r*math.cos(math.radians(a)), cz+r*math.sin(math.radians(a)))
    lo, hi = (Tray(h+16, 'MAM') for h in m['tiers'])
    pot(lo, *at(118, 262), 116, 175, 'inox'); pot(lo, *at(185, 262), 122, 145, 'ceramic', 'ceramic', 'brass'); pot(lo, *at(250, 262), 118, 200, 'inox'); pot(lo, *at(318, 272), 108, 120, 'cast_iron', 'cast_iron', 'brass')
    b = hi
    for i, (r, h, role) in enumerate(((122, 100, 'ceramic'), (108, 88, 'sand'), (94, 78, 'ceramic'))): b.spin(*at(126, 246), cup(r, h, 4, .5, .82), role, i*18, 40)
    # nồi cơm điện
    u, w = at(196, 246); b.spin(u, w, [(0, 0), (98, 0), (116, 14), (120, 60), (116, 140), (108, 150), (0, 150)], 'white_matte', 0, 48); b.spin(u, w, [(0, 0), (107, 0), (104, 16), (80, 34), (30, 42), (0, 43)], 'white_matte', 150, 48); b.box((u-26, u+26), (190, 204), (w-9, w+9), 'sand', 4)
    for i, a in enumerate((246, 274)): jar(b, *at(a, 285), 58, (170, 140)[i], ('ceramic', 'sand')[i], 'oak')
    jar(b, *at(262, 160), 46, 120, 'ceramic', 'oak'); pot(b, *at(322, 258), 100, 110, 'inox')
    # ngăn dựng khay, thớt
    s = Tray(S.KICK_H+18); a = S.TRAY_SLOT+18; e = S.CORNER['right'][1]-18
    for i in range(4): u = a+31+i*34; s.tube([(u, 0, 60), (u, 180, 66), (u, 196, 90), (u, 196, 470), (u, 180, 494), (u, 0, 500)], 3, 'inox', seg=8)
    for i, (h, L, t, role) in enumerate(((430, 300, 20, 'oak'), (400, 330, 16, 'walnut'), (360, 440, 5, 'inox'), (380, 420, 8, 'ceramic'), (330, 450, 5, 'inox'))):
        u = a+6+i*34; s.box((u, u+t), (0, h), (500-L, 500), role, min(3, t*.3), grain='y')

def build(): soan(); bep(); giavi(); chau(); rac(); goc()
