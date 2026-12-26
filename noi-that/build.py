"""Bản vẽ nội thất khu thay đồ + bếp -> thay-do.html và bep.html, mỗi file in A3 riêng.   python3 noi-that/build.py"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import spec as D
import gia
OAK, WHITE, SPL, STONE, FLOOR = '#dfc7a3', '#fbfaf7', '#d5cbbb', '#efede8', '#f1ece3'

class Dw:
    """Bản vẽ mm; y hướng lên (mặt đứng) hoặc xuống (mặt bằng). scale: 1 đơn vị giấy = scale mm."""
    def __init__(s, x0, x1, y0, y1, scale, up=True, title='', flip=False):
        """flip: X của tủ chạy ngược x mặt bằng tầng -> đổi dấu để vẽ đúng hướng floor plan."""
        s.f = -1 if flip else 1; s.b = (min(x0*s.f, x1*s.f), max(x0*s.f, x1*s.f), y0, y1); s.k = scale; s.up = up; s.o = []; s.name = title
    def Y(s, y): return -y if s.up else y
    def r(s, x0, x1, y0, y1, fill='none', st='#39464d', w=.18, dash='', op=1, rx=0):
        x0, x1 = x0*s.f, x1*s.f; a, b = sorted((s.Y(y0), s.Y(y1))); s.o.append(f'<rect x="{min(x0,x1):g}" y="{a:g}" width="{abs(x1-x0):g}" height="{b-a:g}" rx="{rx}" fill="{fill}" fill-opacity="{op}" stroke="{st}" stroke-width="{w*s.k:g}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def l(s, x0, y0, x1, y1, w=.18, st='#39464d', dash=''): s.o.append(f'<line x1="{x0*s.f:g}" y1="{s.Y(y0):g}" x2="{x1*s.f:g}" y2="{s.Y(y1):g}" stroke="{st}" stroke-width="{w*s.k:g}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def p(s, pts, fill='none', st='#39464d', w=.18, dash=''): s.o.append(f'<polygon points="{" ".join(f"{x*s.f:g},{s.Y(y):g}" for x, y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{w*s.k:g}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def c(s, x, y, r, fill='none', st='#39464d', w=.18): s.o.append(f'<circle cx="{x*s.f:g}" cy="{s.Y(y):g}" r="{r:g}" fill="{fill}" stroke="{st}" stroke-width="{w*s.k:g}"/>')
    def t(s, x, y, txt, h=2.3, b=False, col='#22303a', rot=0, a='middle'):
        x *= s.f; yy = s.Y(y); s.o.append(f'<text x="{x:g}" y="{yy+h*s.k*.35:g}" font-size="{h*s.k:g}" text-anchor="{a}" fill="{col}"'+(' font-weight="700"' if b else '')+(f' transform="rotate({rot} {x:g} {yy:g})"' if rot else '')+f'>{txt}</text>')
    def tag(s, x, y, txt):
        w = (len(txt)*1.75+2.4)*s.k; h = 4.2*s.k; s.o.append(f'<rect x="{x*s.f-w/2:g}" y="{s.Y(y)-h/2:g}" width="{w:g}" height="{h:g}" rx="{h/2:g}" fill="#26323a"/>'); s.t(x, y, txt, 2.5, True, '#fff')
    def el(s, x, y, n): s.c(x, y, 2.1*s.k, '#c4532d', '#fff'); s.t(x, y, n, 2.3, True, '#fff')
    def h(s, xs, y):
        s.l(xs[0], y, xs[-1], y, .12, '#7b878d'); q = 0
        for x in xs: s.l(x-.8*s.k, y-.8*s.k, x+.8*s.k, y+.8*s.k, .3)
        for a, b in zip(xs, xs[1:]):
            w = b-a; sm = w < 5.5*s.k; q = (not q) if sm else 0
            s.t((a+b)/2, y+(1.6 if not (sm and q) else -1.9)*s.k*(1 if s.up else -1), f'{w:g}', 1.9 if sm else 2.2, col='#44525a')
    def v(s, ys, x):
        s.l(x, ys[0], x, ys[-1], .12, '#7b878d')
        for y in ys: s.l(x-.8*s.k, y-.8*s.k, x+.8*s.k, y+.8*s.k, .3)
        for a, b in zip(ys, ys[1:]):
            sm = b-a < 6*s.k
            s.t(x+3*s.k*s.f, (a+b)/2, f'{b-a:g}', 1.9, col='#44525a') if sm else s.t(x-1.6*s.k*s.f, (a+b)/2, f'{b-a:g}', 2.2, col='#44525a', rot=-90)
    def view(s, x, y, dx, dy, n):
        """Mũi tên hướng nhìn của mặt đứng; (dx, dy) theo hệ trục bản vẽ."""
        k = 2.6*s.k; q = [(x+dx*k*1.9, y+dy*k*1.9), (x+dx*k*.5-dy*k, y+dy*k*.5+dx*k), (x+dx*k*.5+dy*k, y+dy*k*.5-dx*k)]
        s.p(q, '#2d7288', 'none'); s.c(x, y, k, '#2d7288', 'none'); s.t(x, y, n, 2.5, True, '#fff')
    def door(s, x0, x1, y0, y1, hinge, fill):
        s.r(x0, x1, y0, y1, fill); m = (y0+y1)/2; a, b = (x0, x1) if hinge == 'L' else (x1, x0)
        s.l(b, y0, a, m, .1, '#8b9499', f'{1.5*s.k} {s.k}'); s.l(b, y1, a, m, .1, '#8b9499', f'{1.5*s.k} {s.k}')
    def svg(s):
        x0, x1, y0, y1 = s.b; a = -y1 if s.up else y0; w, h = x1-x0, y1-y0
        return f'<figure style="--w:{w/s.k:.2f}mm"><svg viewBox="{x0} {a} {w} {h}" role="img" aria-label="{s.name}">{"".join(s.o)}</svg><figcaption>{s.name} <span>TL 1/{s.k}</span></figcaption></figure>'

def hangers(d, x0, x1, y, L):
    n = int((x1-x0-60)//75)
    for i in range(n): x = x0+45+i*75; d.p([(x, y-60), (x+38, y-60), (x+38, y-L-(i*37 % 110)), (x, y-L-(i*37 % 110))], ('#d9d5cb', '#b9c3bd', '#c6b8a8', '#a9b3b9')[i % 4], '#7b878d', .1)
    d.l(x0, y, x1, y, .5, '#a9803f')

# ============ KHU THAY ĐỒ ============
def td_plan():
    d = Dw(-420, 2720, -260, 1960, 25, False, 'Mặt bằng khu thay đồ', True)
    # cùng hướng floor-plan: tường trong ở dưới, phòng ngủ ở trên
    Z = lambda z: 1700-z
    R = lambda x, z, *a, **k: d.r(x[0], x[1], Z(z[1]), Z(z[0]), *a, **k)
    R((-100, 2470), (0, 1600), FLOOR, 'none')
    for x, z in (((-100, 2600), (-100, 0)), ((-100, 0), (0, 1600)), ((-100, 970), (1500, 1600))): R(x, z, '#26323a', 'none')
    R((0, 1870), (0, 680), OAK); R((1870, 2470), (0, 1600), OAK); R(D.COLUMN['x'], D.COLUMN['z'], '#26323a', 'none')
    d.l(1960, Z(680), 2470, Z(680), .18, '#39464d', '40 25'); d.l(1870, Z(0), 1870, Z(590), .18, '#39464d', '40 25')
    d.l(D.T2_MID, Z(0), D.T2_MID, Z(590)); d.l(1890, Z(689), 2470, Z(689), .3)
    for x in range(40, 2420, 80):
        if not (905 < x+32 and x < 965): d.r(x, x+32, Z(D.RAIL_Z-225), Z(D.RAIL_Z+225), '#c9c2b4', '#8b9499', .1)
    for z in range(710, 1570, 80): d.r(D.RAIL_X-225, D.RAIL_X+225, Z(z), Z(z+32), '#c9c2b4', '#8b9499', .1)
    R((0, 1870), (590, 680), '#e9e6df'); d.r(1870, 1960, Z(1582), Z(680), '#e9e6df'); d.r(1870, 1960, Z(680), Z(590), OAK)      # vùng ray, trụ góc
    for (p, q), x0 in zip(D.T1_DOORS, (1915, 1873)): R((x0, x0+D.DT), (p, q), '#2d7288', 'none')
    def slide(x0, z0, x1, z1):
        d.l(x0, Z(z0), x1, Z(z1), .25, '#2d7288'); n = math.hypot(x1-x0, z1-z0); u, v = (x1-x0)/n, (z1-z0)/n
        d.p([(x1, Z(z1)), (x1-55*u+25*v, Z(z1-55*v-25*u)), (x1-55*u-25*v, Z(z1-55*v+25*u))], '#2d7288', 'none')
    slide(1825, 800, 1825, 1020); slide(1825, 1480, 1825, 1260)
    d.l(18, Z(D.RAIL_Z), 2440, Z(D.RAIL_Z), .4, '#a9803f'); d.l(D.RAIL_X, Z(690), D.RAIL_X, Z(1580), .4, '#a9803f')
    R((0, 24), D.MIRROR['z'], '#8fc3d4', '#4a93ab')
    for k in range(D.HOOKS['n']): d.c(180+k*122, Z(1470), 14, '#a9803f', 'none')
    d.p([(970+i*50, Z(1650+(25 if i % 2 else -25))) for i in range(19)]+[(970+i*50, Z(1650+(25 if i % 2 else -25))) for i in range(18, -1, -1)], 'none', '#4a93ab', .25)
    d.tag(450, Z(480), 'T2a'); d.tag(1420, Z(480), 'T2b'); d.tag(D.RAIL_X, Z(1140), 'T1'); d.t(935, Z(635), 'khoang ray 90: phương án 1, 2 hoặc 3', 2.2, col='#2d7288')
    d.t(900, Z(1160), 'THAY ĐỒ', 3.2, True); d.t(900, Z(1050), f'Sàn trống {D.FLOOR[0]} × {D.FLOOR[1]}', 2.3); d.t(75, Z(1090), 'Gương 700', 2.2, col='#2d7288', rot=-90); d.t(485, Z(1405), 'Thanh móc', 2.1, col='#8a6420')
    d.t(1420, Z(1760), 'Rèm vải, lối vào 900', 2.3, col='#2d7288'); d.t(1420, Z(1850), '↓ từ phòng ngủ 1', 2.1)
    d.h([0, 935, 1870, 2470], Z(-190)); d.v([Z(1600), Z(1500), Z(680), Z(0)], -240); d.v([Z(1600), Z(680), Z(0)], 2640)
    return d.svg()

def el_frame(x0, x1, t, w0=250, w1=110): return Dw(x0-w0, x1+w1, -230, 3060, 25, True, t)
def shell(d, x0, x1):
    d.r(x0, x1, 0, D.KICK, '#c9ae86'); d.r(x0, x1, D.LOFT, D.CEIL, '#e9e6df'); d.l(x0-60, 0, x1+60, 0, .5); d.l(x0-60, D.CEIL, x1+60, D.CEIL, .5)
def lofts(d, x0, x1, n):
    s = (x1-x0)/n
    for i in range(n): d.door(x0+i*s, x0+(i+1)*s, D.TOP, D.LOFT, 'L' if i % 2 == 0 else 'R', WHITE)

def slab(d, x0, x1, dr, y=D.T1_DOOR_Y, hy=(1050, 1290)):      # cánh gỗ trượt: dr = +1 sang phải, -1 sang trái. Vẽ hơi trong để thấy đồ bên trong
    y0, y1 = y; d.r(x0, x1, y0, y1, OAK, '#39464d', .25, op=.62); hx = x0+45 if dr > 0 else x1-45; d.r(hx-14, hx+14, *hy, '#a9803f', 'none')
    c = (x0+x1)/2; a, b = c-dr*90, c+dr*90; d.l(a, 860, b, 860, .35, '#2d7288'); d.p([(b+dr*20, 860), (b-dr*45, 890), (b-dr*45, 830)], '#2d7288', 'none')
def td_t1():
    z0, m, z1 = D.T1_Z; W = z1-z0; k = m-z0; d = el_frame(0, W, 'T1: treo đồ + ngăn kéo'); shell(d, 0, W); lofts(d, 0, W, 2)
    d.r(0, W, D.T1_TOP, D.TOP, '#f3e8d6'); d.r(0, 18, D.KICK, D.TOP, OAK); d.r(W-18, W, 0, D.TOP, OAK); hangers(d, 18, W-18, D.RAIL_HIGH, 1240)
    [slab(d, a-z0, b-z0, s) for (a, b), s in zip(D.T1_DOORS, (1, -1))]; d.r(0, W-18, 2165, D.TOP, '#e9e6df'); d.r(0, W-18, D.T1_TOP-18, D.T1_TOP, OAK)
    d.r(0, W-18, D.KICK, D.T1_TOP-18, '#8d7a5c', 'none')
    for (a, b), ten in zip(((0, k), (k, W-18)), (('Đồ gấp', 'Áo thun', 'Đồ lót'), ('Đồ gấp', 'Đồ ngủ', 'Tất, phụ kiện'))):
        for y0, y1, t in zip(D.T1_DRAWER, D.T1_DRAWER[1:], ten): d.r(a+2, b-2, y0+3, y1-22, OAK); d.t((a+b)/2, (y0+y1)/2-10, t, 2)
    d.tag(W/2, 1930, 'T1'); d.h([0, k, W], -130); d.v([0, 80, D.T1_TOP, D.RAIL_HIGH, D.TOP, 2850, 2900], -110)
    return d.svg()
def glass(d, x0, x1, dr):     # cánh kính khung nhôm
    y0, y1 = D.DOOR_Y; f = D.FRAME; d.r(x0+f, x1-f, y0+f, y1-f, '#bcdce6', 'none', op=.25)
    for q in ((x0, x0+f, y0, y1), (x1-f, x1, y0, y1), (x0+f, x1-f, y0, y0+f), (x0+f, x1-f, y1-f, y1)): d.r(*q, '#8f7350', 'none')
    c = (x0+x1)/2; a, b = c-dr*110, c+dr*110; d.l(a, 860, b, 860, .35, '#2d7288'); d.p([(b+dr*20, 860), (b-dr*45, 890), (b-dr*45, 830)], '#2d7288', 'none')
def cloth(d, x0, x1, n):      # rèm T2
    y0, y1 = D.CURTAIN_Y; d.r(x0, x1, y0, y1, '#efe8db', '#8a8272', .2, op=.8)
    for i in range(1, n): x = x0+(x1-x0)*i/n; d.l(x, y0, x, y1, .12, '#b3a994')
def td_t2(pa=0):       # 0: chỉ phần bên trong; 1 kính, 2 rèm, 3 gỗ
    d = el_frame(0, 1870, ('T2: bên trong, treo 2 tầng', 'Phương án 1: kính trượt', 'Phương án 2: rèm (trái đóng, phải mở)', 'Phương án 3: gỗ trượt')[pa]); shell(d, 0, 1870); lofts(d, 0, 1870, 4); m = D.T2_MID
    d.r(0, 1870, D.KICK, D.TOP, '#f3e8d6'); d.r(0, 18, D.KICK, D.TOP, OAK); d.r(m-9, m+9, D.KICK, D.TOP, OAK)
    for a, b in ((18, m-9), (m+9, 1870)):
        d.r(a, b, D.MID_SHELF, D.MID_SHELF+18, OAK); hangers(d, a, b, D.RAIL_HIGH, 700); hangers(d, a, b, D.RAIL_LOW, 700)
        d.l(a+20, D.MID_SHELF-8, b-20, D.MID_SHELF-8, .5, '#e2a93b')
    d.r(400, 600, D.KICK, D.TOP, 'none', '#c4532d', .2, '40 30'); 
    if pa == 1: [glass(d, a, b, s) for (a, b), s in zip(D.T2_DOORS, (1, -1))]
    if pa == 2: cloth(d, 2, m, 16); cloth(d, 1870-D.CURTAIN_STACK, 1868, 11)
    if pa == 3: [slab(d, a, b, s, D.DOOR_Y, (1000, 1240)) for (a, b), s in zip(D.T2_DOORS, (1, -1))]
    d.r(0, 1870, 2165, D.TOP, '#e9e6df'); d.l(400, 180, 400, 330, .2, '#c4532d'); d.l(600, 180, 600, 330, .2, '#c4532d'); d.t(500, 250, 'cột', 2, col='#c4532d')
    d.tag(m/2, 1930, 'T2a'); d.tag((m+1870)/2, 1930, 'T2b')
    d.h([0, m, 1870], -130); d.v([0, 80, D.RAIL_LOW, D.RAIL_HIGH, D.TOP, 2850, 2900], -110)
    return d.svg()
def td_mir():      # nhìn vào tường gương: trái = phía lối vào, phải = phía T2
    d = el_frame(0, 820, 'Tường gương (vị trí T3 cũ)'); d.r(0, 820, 0, 2900, '#f2efe9'); a, b = 1500-D.MIRROR['z'][1], 1500-D.MIRROR['z'][0]; y0, y1 = D.MIRROR['y']
    d.r(a, b, y0, y1, '#cfe3ea', '#a9803f', .5); d.l(170, 700, 540, 1300, .15, '#fff'); d.l(250, 1300, 620, 1950, .15, '#fff'); d.t(410, 1250, 'Gương', 2.6, True); d.t(410, 1130, '700 × 2000', 2.3)
    d.l(-60, 0, 880, 0, .5); d.l(-60, 2900, 880, 2900, .5); d.el(410, 2400, '2'); d.h([0, a, b, 820], -130); d.v([0, y0, y1, 2900], -110)
    return d.svg()
def td_hook():     # nhìn ra phía phòng ngủ: trái = lối vào, phải = góc gương
    d = el_frame(0, 970, 'Vách cạnh lối vào'); d.r(0, 970, 0, 2900, '#f2efe9'); X = lambda x: 970-x; h = D.HOOKS
    d.r(X(h['x'][1]), X(h['x'][0]), h['y']-40, h['y']+40, OAK)
    for k in range(h['n']): x = X(h['x'][0]+60+k*(h['x'][1]-h['x'][0]-120)/(h['n']-1)); d.c(x, h['y'], 20, '#a9803f', 'none')
    d.t(485, 1810, 'Thanh móc: đồ mặc lại, túi', 2); d.l(-60, 0, 1030, 0, .5); d.l(-60, 2900, 1030, 2900, .5); d.el(840, 400, '1'); d.el(130, 1250, '3'); d.h([0, 970], -130); d.v([0, h['y'], 2900], -110)
    return d.svg()

# ============ BẾP ============
def bep_plan():
    d = Dw(-1950, 4560, -420, 3900, 50, False, 'Mặt bằng bếp + ăn', True)      # cùng hướng với floor-plan
    d.r(-1900, 4200, 100, 3400, FLOOR, 'none'); d.r(-1900, 4500, 0, 100, '#26323a', 'none'); d.r(-1900, 4500, 3400, 3500, '#26323a', 'none'); d.r(-100, 0, 2000, 3400, '#26323a', 'none'); d.r(-1900, -900, 2000, 2100, '#26323a', 'none'); d.r(-300, 0, 2000, 2100, '#26323a', 'none'); d.r(-900, -300, 2000, 2100, '#d3e8ef')
    d.r(-100, 0, 1100, 2000, '#a9b2b5'); d.p([(0, 1100), (600, 1100), (600, 2800), (2950, 2800), (2950, 3400), (0, 3400)], STONE); d.r(2950, 3400, 2800, 3400, OAK); d.r(3430, 4170, 2530, 3230, '#dcdcd8'); d.l(3430, 2600, 4170, 2600)
    for x in (600, 3995): 
        for y in (0, 3300): d.r(x, x+200, y, y+200, '#26323a', 'none')
    d.r(1724, 2365, 2856, 3337, '#2b3134'); [d.c(x, y, 70, 'none', '#c9caca', .2) for x in (1890, 2200) for y in (2985, 3210)]
    d.r(94, 534, 1526, 2366, '#d3e8ef'); d.l(94, 1946, 534, 1946); d.p([(516+440*math.cos(math.radians(q)), 2960+440*math.sin(math.radians(q))) for q in range(0, 181, 10)], 'none', '#7b878d', .18, '50 35')
    d.r(120, 560, 2930, 3270, '#5b666c'); d.t(340, 3100, 'Lò VS', 1.9, col='#fff')
    d.r(1730, 2930, 100, 800, OAK)
    for x in (1850, 2400): d.r(x, x+430, 700, 1130, '#dfe6e4', w=.15)
    d.r(1730, 2930, 100, 800, OAK); d.r(2850, 3380, 240, 660, '#dfe6e4', w=.15); d.r(1730, 2930, 100, 800, OAK)
    d.t(2330, 400, 'Bàn ăn 1200 × 700', 2.3, True); d.t(2330, 540, '(đề xuất)', 2); d.view(1500, 2130, 0, 1, 'A'); d.view(1500, 1500, -1, 0, 'C')
    for x, y, n in ((3800, 2880, 'TL'), (3175, 3100, 'K1'), (2725, 3100, 'D4'), (2050, 2680, 'D3'), (1375, 3100, 'D2'), (850, 3240, 'D1'), (300, 2600, 'C3'), (300, 1430, 'C2'), (300, 1250, 'C1')):
        d.tag(x, y, n) if n not in ('C2',) else d.tag(720, 1946, n)
    for i in range(3): d.l(4200, 1140+i*230, 4500, 1140+i*230, .12)
    d.t(4370, 1900, 'Cầu thang', 2, rot=-90); d.t(-1000, 1650, 'Lavabo', 2.2); d.t(-1000, 2800, 'WC', 2.2); d.t(-1000, 600, 'Lối vào phòng ngủ 1', 2.2)
    d.l(2330, 1130, 2330, 2800, .15, '#c4532d'); d.t(2400, 1950, '1670', 2.3, col='#c4532d', a='end')
    d.h([0, 600, 700, 1150, 1600, 2500, 2950, 3400, 4200], 3700); d.h([0, 4200], -200)
    return d.svg()
def bep_main():
    d = Dw(-420, 5250, -330, 3120, 25, True, 'Mặt đứng A, tường bếp chính')
    d.r(0, 4200, 0, 2850, '#f4f1ea', '#39464d', .4); d.r(0, 2950, 810, 1500, SPL); d.r(0, 600, 0, 770, '#c9ae86'); d.t(300, 400, 'Góc, xem mặt đứng C', 1.9)
    d.r(600, 3400, 0, 50, '#a89f92'); d.r(0, 2950, 770, 810, '#fff')
    d.r(600, 700, 50, 750, OAK); d.door(700, 1150, 50, 750, 'L', OAK); d.r(1150, 1600, 50, 750, OAK); d.r(1600, 2500, 550, 750, OAK); d.door(1600, 2050, 50, 550, 'L', OAK); d.door(2050, 2500, 50, 550, 'R', OAK)
    for a, b in ((50, 330), (330, 570), (570, 750)): d.r(2500, 2950, a, b, OAK)
    d.door(2950, 3400, 50, 1850, 'R', OAK); d.r(3400, 4200, 0, 1850, '#e9e7e1'); d.r(3430, 4170, 20, 1780, '#d5d5d1'); d.l(3430, 1280, 4170, 1280); d.r(3480, 3510, 990, 1190, '#8d8c89')
    for a, b, h in ((0, 350, 'L'), (350, 700, 'R'), (700, 1150, 'L'), (1150, 1600, 'R'), (1600, 2050, 'L'), (2050, 2500, 'R'), (2500, 2950, 'L'), (2950, 3400, 'R'), (3400, 3800, 'L'), (3800, 4200, 'R')): d.door(a, b, 2200, 2800, h, WHITE)
    d.r(0, 600, 1500, 2200, '#f3e8d6'); d.r(0, 600, 1850, 1868, OAK); d.r(600, 700, 1500, 2200, WHITE); d.door(700, 1150, 1500, 2200, 'L', WHITE); d.door(1150, 1600, 1500, 2200, 'R', WHITE); d.door(1600, 2050, 1700, 2200, 'L', WHITE); d.door(2050, 2500, 1700, 2200, 'R', WHITE); d.door(2500, 2950, 1500, 2200, 'R', WHITE)
    for a, b, h in ((2950, 3400, 'R'), (3400, 3800, 'L'), (3800, 4200, 'R')): d.door(a, b, 1850, 2200, h, WHITE)
    d.p([(1630, 1530), (1850, 1610), (2250, 1610), (2470, 1530)], '#b9c0c2'); d.l(20, 1490, 1590, 1490, .6, '#e2a93b'); d.l(2510, 1490, 2940, 1490, .6, '#e2a93b')
    d.r(1724, 2365, 810, 830, '#2b3134'); d.r(100, 550, 810, 1090, '#5b666c'); d.t(325, 950, 'Lò vi sóng', 1.9, col='#fff')
    d.r(4200, 4950, 0, 1500, '#f3e8d6'); [d.r(4200, 4950, a, b, OAK) for a, b in ((0, 50), (500, 530), (980, 1010), (1460, 1500))]
    for x, y, n in ((925, 400, 'D1'), (1375, 400, 'D2'), (2050, 300, 'D3'), (2725, 450, 'D4'), (3175, 1000, 'K1'), (3800, 700, 'TL'), (300, 2030, 'M0'), (1150, 1850, 'M1'), (2050, 1950, 'M2'), (2725, 1850, 'M3'), (3650, 2025, 'M4'), (2100, 2500, 'S (tủ sát trần)'), (4575, 760, 'K2')): d.tag(x, y, n)
    for x, y, n in ((660, 1080, '1'), (1330, 1080, '2'), (2725, 1080, '3'), (2380, 2080, '4'), (2620, 650, '5'), (4100, 1950, '6'), (2880, 2100, '7')): d.el(x, y, n)
    d.h([0, 600, 700, 1150, 1600, 2500, 2950, 3400, 4200, 4950], -130); d.h([0, 4200], -250); d.v([0, 50, 750, 810, 1500, 2200, 2800, 2850], -180); d.v([0, 1500, 1850, 2200, 2850], 5080)
    return d.svg()
def bep_c():
    d = Dw(-330, 2480, -330, 3120, 25, True, 'Mặt đứng C, phía chậu rửa')
    d.r(900, 2300, 0, 2850, '#f4f1ea', '#39464d', .4); d.r(0, 900, 810, 1200, SPL); d.r(900, 2300, 810, 1500, SPL); d.r(-10, 900, 1200, 1220, '#fff'); d.t(450, 2000, 'Trống, nhìn sang lavabo', 2.1); d.t(450, 1890, 'và thông tầng', 2.1)
    d.r(0, 1700, 0, 50, '#a89f92'); d.r(0, 2300, 770, 810, '#fff'); d.r(0, 400, 50, 750, OAK); d.door(400, 850, 50, 750, 'L', OAK); d.door(850, 1300, 50, 750, 'R', OAK); d.door(1300, 1700, 50, 750, 'R', OAK)
    d.r(1700, 2300, 0, 770, '#e8d6b8'); d.r(1900, 2300, 1500, 2200, '#ece9e2'); d.r(1700, 2300, 2200, 2800, '#ece9e2'); d.t(2100, 1850, 'cắt M0', 1.9); d.t(2000, 2500, 'cắt tủ S', 1.9); d.t(2000, 400, 'cắt góc', 1.9)
    d.o.append('<path d="M850 -810V-1040Q850 -1110 920 -1110" fill="none" stroke="#6e7072" stroke-width="22"/>'); d.r(430, 1270, 800, 812, '#9aa3a6')
    for x, n in ((200, 'C1'), (850, 'C2'), (1500, 'C3')): d.tag(x, 400, n)
    d.el(1180, 560, '8'); d.el(540, 200, '9')
    d.h([0, 400, 1300, 1700, 2300], -130); d.h([0, 900, 2300], -250); d.v([0, 50, 750, 810, 1200], -130); d.l(-60, 0, 2360, 0, .5)
    return d.svg()

def table(head, rows): return '<table><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
_m = lambda v: f'{v/1000:.1f}'.replace('.', ',')
TD = table(('Mã', 'Kích thước', 'Dùng cho', 'Cấu tạo'), [
 ('T2a', '935 × sâu 680', 'Áo sơ mi, áo khoác, quần gấp đôi', '2 tầng treo, thanh cao 1080 và 2100. Lòng tủ sâu 590'),
 ('T2b', '935 × sâu 680', 'Áo, chân váy', '2 tầng treo, thông sang góc khuất'),
 ('T1 trên', '920 × sâu 600', 'Đầm, áo dài, vest, áo khoác', f'1 thanh treo cao 2100, thông thủy 1400. Lòng tủ sâu 490'),
 ('T1 dưới', '6 ngăn, mỗi ngăn rộng 450', 'Đồ lót, áo thun, đồ gấp', '3 hàng × 2 dãy, mỗi hàng cao 200, ray âm giảm chấn dài 500. Kéo ra không vướng cửa'),
 ('Góc T1–T2b', '600 × 680', 'Đồ trái mùa', 'Thanh treo T2b kéo dài vào góc, không ngăn vách. Trụ góc 90 × 90 che khe giữa mặt trước T2 và T1'),
 ('Mặt trước T2', 'phủ 1870, cao 2070', 'Che đồ, chắn bụi', 'Chọn 1 trong 3 phương án ở trang 2. Khoang ray 90 dùng chung nên sau này đổi được'),
 ('Cửa gỗ T1', '2 cánh 471', 'Cao 1454, dày 25', 'Trượt trên 2 ray, chồng nhau 40; mỗi lần mở khoảng 430'),
 ('Tủ sát trần', 'cao 650', 'Chăn, vali, đồ gấp ít dùng', 'Cánh trắng mờ, nhấn mở'),
 ('Gương', '700 × 2000', 'Soi toàn thân', 'Tường T3 cũ. Đứng lùi được khoảng 1,8 m'),
 ('Thanh móc', 'dài 730, cao 1700', 'Đồ mặc lại, túi xách', '6 móc, trên vách cạnh lối vào')])
BP = table(('Mã', 'Rộng', 'Bên trong'), [
 ('TL', '800', 'Tủ lạnh: chọn máy rộng tối đa 750, cao tối đa 1750. Chừa khe thoáng theo hãng'),
 ('K1', '450', 'Tủ đồ khô cao 1850: 5 khay kéo, để gạo, mì, đồ hộp'),
 ('D4', '450', '3 ngăn kéo: muỗng đũa / chén dĩa / nồi. Thay cho 1 cánh ở bản gốc'),
 ('D3', '900', 'Dưới bếp nấu: ngăn kéo dụng cụ + 2 cánh để xoong chảo'),
 ('D2', '450', 'Giá kéo gia vị, dầu ăn, cạnh tay khi nấu. Thay cho 1 cánh'),
 ('D1', '450', 'Cửa vào mâm xoay góc'),
 ('C3', '400', 'Nước rửa, giấy, khăn'), ('C2', '900', 'Dưới chậu: lọc nước, van khóa. Thùng tủ chống nước'), ('C1', '400', 'Thùng rác kéo 2 ngăn'),
 ('M0', '600', 'Kệ hở 2 tầng: ly, sách nấu ăn'), ('M1', '900', 'Giá bát nâng hạ, có khay hứng nước'), ('M2', '900', 'Máy hút mùi, ống thoát'), ('M3', '450', 'Ly tách, trà, cà phê'), ('M4', '1250', 'Khay nướng, đồ ít dùng'),
 ('S', '4200', 'Đồ dự trữ, dùng ghế bước'), ('K2', '750', 'Kệ hở dưới thang: rổ đựng rau củ, máy xay. Độ sâu chờ đo thực tế')])
MAT = lambda rows: '<ul class="mat">'+''.join(f'<li><i style="background:{c}"></i><span><b>{n}</b> {t}</span></li>' for c, n, t in rows)+'</ul>'
COT = (('1-kinh', 'Kính cường lực trượt ray', ('Kính trong 5 mm dán phim an toàn, khung nhôm 25 màu đồng', 'Kín bụi, sáng, dễ lau', 'Luôn thấy đồ bên trong nên phải xếp gọn', 'Mỗi lần mở được một nửa tủ')),
 ('2-rem', 'Rèm kéo', ('2 tấm voan dày màu kem, giặt máy được', 'Mở gần hết tủ, mỗi bên rèm gom khoảng 200', 'Chắn bụi kém nhất, cần giặt định kỳ', 'Nhẹ, dễ thay, sau này đổi sang cửa trượt được')),
 ('3-go', 'Cánh gỗ trượt ray', ('2 cánh gỗ công nghiệp vân sồi, dày 25, cùng màu T1', 'Kín bụi, che hết đồ', 'Đóng lại thì khu này tối và chật hơn', 'Mỗi lần mở được một nửa tủ; cánh cao dễ cong')))
def cot(i):
    f, ten, y = COT[i]; a = 'style="width:128mm;height:98mm"'
    return f'''<div style="flex:none;width:128mm"><h2>{i+1}. {ten}</h2><img class="pic" src="thay-do-{f}-dong.jpg" alt="{ten}, đang đóng" {a}><img class="pic" src="thay-do-{f}-mo.jpg" alt="{ten}, đang mở" style="width:128mm;height:98mm;margin-top:3mm"><p style="font-size:3.6mm;margin:2.5mm 0 1.5mm"><b>{gia.kh(gia.tong(gia.PA[i][1]))}</b> riêng mặt trước, <b>{gia.kh(gia.TDP[i])}</b> cả khu</p><ol class="e">{"".join(f"<li><b>•</b> {x}</li>" for x in y)}</ol></div>'''
LUU_Y = '<ol class="e">'+''.join(f'<li style="margin-bottom:1.2mm"><b>{a}</b> {b}</li>' for a, b in (('1', 'Hai cánh 955 × 2072, mỗi cánh khoảng 26 kg. Bánh xe chịu từ 40 kg mỗi cánh'), ('1', 'Kính phải cắt, mài, khoan trước khi tôi: đo thực tế sau khi lắp thân tủ rồi mới đặt'), ('2', 'Rèm cao 2070, cách sàn 95, độ nhún 2 đến 2,5. Ray con lăn nhựa cho êm'), ('2', 'Đèn LED cách vải ít nhất 50'), ('3', 'Hai cánh 955 × 2072 dày 25, mỗi cánh khoảng 37 kg nếu làm bằng MDF. Bánh xe chịu từ 60 kg mỗi cánh'), ('3', 'Bắt buộc có thanh nhôm chống cong ở mặt sau cánh'), ('1, 3', 'Hai cánh chồng nhau 40, có chổi chắn bụi ở khe, giảm chấn hai đầu')))+'</ol>'
def page(ten, nav, than):
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nội thất: {ten}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#e4e7e7;color:#22303a;font:14px/1.45 "Helvetica Neue",Arial,sans-serif}}
nav{{position:sticky;top:0;background:#fff;border-bottom:1px solid #cfd6d8;padding:10px 20px;display:flex;gap:20px;z-index:1}}nav a{{color:#8f3a1c;font-weight:700}}nav button{{margin-left:auto;font:inherit;padding:3px 12px}}
.sheet{{width:420mm;background:#fff;margin:16px auto;padding:10mm 12mm;overflow:hidden;position:relative}}h1{{font-size:7mm;margin:0 0 1mm;line-height:1.1}}h2{{font-size:4.2mm;margin:0 0 1.5mm}}.sub{{margin:0 0 4mm;font-size:3.4mm;color:#44525a}}
figure{{margin:0;width:var(--w);flex:none}}figure svg{{display:block;width:100%;height:auto;font-family:"Helvetica Neue",Arial,sans-serif}}figcaption{{white-space:nowrap;font-size:2.9mm;font-weight:700;text-align:center;margin-top:.5mm}}figcaption span{{font-weight:400;color:#56646b;margin-left:1.2mm}}
.row{{display:flex;gap:6mm;align-items:flex-start}}.row>div{{min-width:0;flex:1}}.pic{{object-fit:cover;border-radius:1mm;display:block}}
table{{border-collapse:collapse;width:100%;font-size:3mm;line-height:1.3}}th,td{{text-align:left;vertical-align:top;padding:.75mm 1.6mm;border-bottom:.2mm solid #d5dbdd}}th{{border-bottom:.4mm solid #26323a}}td:first-child{{font-weight:700;white-space:nowrap}}
.mat{{list-style:none;margin:0;padding:0;font-size:3mm;line-height:1.3}}.mat li{{display:flex;gap:2mm;margin-bottom:1.3mm}}.mat i{{flex:none;width:8mm;height:6mm;border:.2mm solid #b9c2c5;border-radius:.8mm}}
ol.e{{margin:0;padding:0;list-style:none;font-size:3mm;line-height:1.35}}ol.e b{{display:inline-block;min-width:4mm;color:#b0441f}}
@page{{size:420mm 297mm;margin:0}}@media print{{nav{{display:none}}body{{background:#fff}}.sheet{{margin:0;height:297mm;break-after:page}}.sheet:last-child{{break-after:auto}}*{{print-color-adjust:exact;-webkit-print-color-adjust:exact}}}}
</style></head><body><nav>{"".join(f'<a href="#{i}">{t}</a>' for i, t in nav)}<button type="button" onclick="print()">In A3</button></nav>
{than}</body></html>'''
def thay_do():
    return page('khu thay đồ', (('td', 'Bản vẽ'), ('pa', '3 phương án'), ('pc', 'Mặt đứng'), ('gia', 'Dự toán')), f'''<section class="sheet" id="td"><h1>Khu thay đồ, phòng ngủ 1</h1><p class="sub">Ưu tiên treo đồ: khoảng {_m(D.RAIL_SHORT)} m thanh treo áo ngắn và {_m(D.RAIL_LONG)} m treo dài, chưa tính góc khuất. Mặt bằng cùng hướng với floor plan. Kích thước mm, trần 2900.</p>
<div class="row" style="margin-bottom:4mm">{td_t2()}{td_t1()}{td_mir()}{td_hook()}<div><h2>Vật liệu</h2>{MAT(((OAK,'Thân tủ, cửa và ngăn kéo T1','MFC hoặc MDF chống ẩm, vân sồi sáng'),('#d3e8ee','Mặt trước T2','kính, rèm hoặc gỗ: xem trang 2 và 3'),(WHITE,'Cánh tủ sát trần','trắng mờ'),('#a9803f','Thanh treo, tay nắm, viền gương','màu đồng mờ'),('#e6dfd2','Rèm lối vào','tùy chọn, che khi thay đồ')))}<h2 style="margin-top:4mm">Điện</h2><ol class="e"><li><b>1</b> Ổ đôi cao 400: máy hút ẩm, bàn ủi hơi</li><li><b>2</b> Đèn trên gương, cao 2400</li><li><b>3</b> Công tắc cao 1250, cạnh lối vào</li><li><b>•</b> LED 3500K, CRI từ 90, trong tủ, sáng theo cảm biến người, có công tắc tắt riêng</li></ol></div></div>
<div class="row">{td_plan()}<div style="flex:1.7">{TD}<div style="margin-top:4mm"><div><h2>Lưu ý thi công</h2><ol class="e"><li><b>•</b> Cửa gỗ T1: ray treo trên, dẫn hướng dưới đặt trên nóc hệ ngăn kéo, có giảm chấn hai đầu và chốt chống trật bánh</li><li><b>•</b> Ray T2 bắt vào thanh gia cường chịu lực, không chỉ bắt vào đáy tủ sát trần. Làm sẵn thanh này cho cả 3 phương án</li><li><b>•</b> T2 sâu 680 thay vì 600 vì khoang ray chiếm 90 và cột trục 7 nhô 100 sau T2a. Tim thanh treo cách tường 335</li><li><b>•</b> T1 lòng chỉ sâu 490: dùng móc áo rộng tối đa 450</li><li><b>•</b> Hai vách giáp sân sau và kho dày 100: chống thấm trước. Chừa khe 20 sau lưng tủ và lỗ thoáng ở chân, nóc tủ</li><li><b>•</b> Thanh T2b vươn vào góc: thêm giá đỡ giữa. Mặt sau T1 nhìn thấy từ giường: ốp cùng vân sồi</li></ol></div></div></div></div></section>
<section class="sheet" id="pa"><h1>Mặt trước tủ T2: 3 phương án</h1><p class="sub">Chỉ khác mặt trước tủ cạnh dài. Phần còn lại giống nhau. Giá: triệu đồng, chưa VAT, ước tính từ giá trên mạng.</p><div class="row">{"".join(cot(i) for i in (0, 1, 2))}</div></section>
<section class="sheet" id="pc"><h1>Mặt đứng từng phương án và phần dùng chung</h1><p class="sub">Kích thước mm. Hai ảnh dưới minh họa với phương án 2.</p><div class="row" style="justify-content:space-between;margin-bottom:5mm">{td_t2(1)}{td_t2(2)}{td_t2(3)}<div style="flex:none;width:105mm"><h2>Lưu ý theo phương án</h2>{LUU_Y}</div></div>
<div class="row" style="gap:6mm"><img class="pic" src="thay-do-t1.jpg" alt="Tủ T1: trên treo đồ cửa gỗ, dưới 6 ngăn kéo" style="width:136mm;height:104mm"><img class="pic" src="thay-do-tu-tren.jpg" alt="Nhìn từ trên xuống, rèm T2 mở, T1 mở một cánh và một ngăn kéo" style="width:136mm;height:104mm"></div></section>
{gia.sheet_td()}''')
def bep():
    return page('bếp', (('bep', 'Bản vẽ'), ('bep2', 'Chi tiết khoang tủ'), ('gia', 'Dự toán')), f'''<section class="sheet" id="bep"><h1>Bếp + ăn</h1><p class="sub">Giữ bố cục chữ L và cao độ của kiến trúc sư. Thay đổi: tủ đồ khô từ 480 còn 450 để tổng dài vừa 4200, và dời bàn ăn. Mặt bằng vẽ cùng hướng với floor plan; mặt đứng nhìn theo mũi tên A, C.</p>
<div class="row" style="margin-bottom:5mm">{bep_c()}{bep_main()}</div><div class="row">{bep_plan()}<div><h2>Vật liệu</h2>{MAT(((OAK,'Tủ dưới, tủ đồ khô','cánh vân sồi sáng, MDF chống ẩm'),(WHITE,'Tủ trên','trắng mờ, chống bám vân tay'),(SPL,'Tường ốp kính','kính cường lực 8 mm sơn màu be cát'),(STONE,'Mặt bếp','đá trắng vân mây, nên dùng thạch anh nhân tạo'),('#a89f92','Tay nắm','rãnh âm giữa cánh và mặt đá')))}<ol class="e" style="margin-top:3mm"><li>Phụ kiện: bản lề và ray giảm chấn, inox 304 ở khu chậu.</li><li>LED 4000K dưới tủ treo, CRI từ 90.</li></ol></div><div style="flex:1.25"><h2>Điện, nước (cao độ từ sàn)</h2><ol class="e"><li><b>1</b> Ổ đôi 1080: lò vi sóng</li><li><b>2</b> Ổ đôi 1080: ấm nước, máy xay</li><li><b>3</b> Ổ đôi 1080: nồi cơm điện</li><li><b>4</b> Ổ 2080 trong tủ: máy hút mùi</li><li><b>5</b> Nguồn bếp trong D4, cao 650: đường điện riêng nếu dùng bếp từ</li><li><b>6</b> Ổ 1950 trên tủ lạnh, rút được khi cần</li><li><b>7</b> Nguồn LED trong M3</li><li><b>8</b> Ổ 560 dưới chậu: máy lọc nước, cách xa van</li><li><b>9</b> Cấp nước nóng, lạnh và thoát D60, cao 200</li></ol><p style="font-size:3mm;margin:2mm 0 0">Mọi ổ dùng chống giật (RCBO 30 mA). Thợ điện tính lại tiết diện dây theo thiết bị thật.</p></div></div></section>
<section class="sheet" id="bep2"><h1>Bếp: chi tiết từng khoang tủ</h1><p class="sub">Mã khoang theo bản vẽ ở trang trước.</p><div class="row"><div style="flex:1.5">{BP}</div><div><h2>Cách dùng bếp</h2><ol class="e"><li>Thứ tự: tủ lạnh → chậu rửa → góc sơ chế → bếp nấu → D4 để bày món.</li><li>Đoạn mặt đá trống: 450 bên phải bếp nấu, khoảng 1000 bên trái, 400 mỗi bên chậu.</li><li>Khay úp bát M1 nằm gần chậu rửa.</li></ol><h2 style="margin-top:5mm">Vì sao dời bàn ăn</h2><ol class="e"><li>Bản gốc: bàn khoảng 1600 × 800 sát cầu thang, ghế cách tủ lạnh khoảng 480, khó mở cửa tủ.</li><li>Đề xuất: bàn 1200 × 700 sát tường trái, 3 ghế thường trực, thêm 1 ghế khi cần.</li><li>Từ ghế (đẩy vào) đến mặt tủ bếp còn 1670. Khi có người ngồi còn khoảng 1400.</li><li>Lối vào phòng ngủ 1 đi vòng phía ngoài bàn.</li></ol><h2 style="margin-top:5mm">Cần chốt trước khi đóng tủ</h2><ol class="e"><li><b>•</b> Đo thực tế chiều dài 4200 và trần (bản vẽ ghi cả 2850 lẫn 2900)</li><li><b>•</b> Bếp gas hay bếp từ. Nếu gas: chỗ đặt bình phải thoáng, có van và báo rò</li><li><b>•</b> Model tủ lạnh, chậu, máy hút mùi, bếp</li><li><b>•</b> Màu kính ốp</li><li><b>•</b> Hướng ống thoát máy hút mùi</li></ol></div></div></section>{gia.sheet_bep()}''')
if __name__ == '__main__':
    for f, h in (('thay-do', thay_do), ('bep', bep)): open(os.path.join(HERE, f+'.html'), 'w', encoding='utf-8').write(h())
