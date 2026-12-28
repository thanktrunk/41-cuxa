"""Số liệu dựng nhà 3D (mm). Chạy file này sẽ in JSON cho build.mjs.

Kích thước ngang lấy thẳng từ floor-plan/plan.py, tủ thay đồ từ noi-that/spec.py, bếp từ bep-3d/src/spec.py. File này chỉ thêm
chiều cao, mái, thang và đồ đạc.
Hệ trục: x từ cổng vào trong, y từ tường trái sang phải (như plan.py), h là cao độ so với sàn trệt.
[DRAWN] ghi trên bản vẽ | [SCALED] đo từ mặt cắt theo tỷ lệ, sai số ~20 | [ASSUMED] tự chọn, bản vẽ không nói."""
import importlib.util, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(name, path):
    s = importlib.util.spec_from_file_location(name, ROOT/path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P = load('plan', 'floor-plan/plan.py'); N = load('noithat', 'noi-that/spec.py'); K = load('bep', 'bep-3d/src/spec.py')
W, L = P.W, P.L

# --- cao độ
F1 = 3250                      # [DRAWN] sàn lầu 1
STREET, YARD, BACK = -400, -308, -150      # [SCALED] đường, chỗ để xe; [DRAWN] nền sau nhà
SLAB = 110                     # [SCALED] sàn lầu
BEAM = (2950, F1)              # [SCALED] dầm ngang tại các trục
FRONT_TOP = 2848               # [SCALED] đỉnh dầm cổng = đỉnh tường bên chỗ để xe
AX2_TOP = 3818                 # [SCALED] đỉnh tường trục 2
PART_TOP = 6440                # [SCALED] đỉnh vách trục 4 và vách WC lầu 1
PARAPET = F1+900               # [DRAWN] tường ban công
COL8_TOP = F1+900+1900         # [DRAWN] cột trục 8; dầm nối đỉnh cột là [ASSUMED]
CEIL = dict(khach=3400, bep=2900, wc=2700, lau=F1+3000, wc2=F1+2700)   # [DRAWN], trừ khach: [PHOTO] cao hơn đáy dầm hạ trần khoảng 500 (bản vẽ ghi 3200, đo hình 3000)

# --- vách thờ: [PHOTO] = ước theo ảnh phần thô chủ nhà gửi, sai số khoảng 50-100; lấy bề rộng vách 1140-2900 và trần 2900 của bản vẽ làm chuẩn
ALTAR = dict(x=(13080, 13180), y=(1140, 2900), top=BEAM[0],                 # vị trí, bề dày vách [DRAWN]
             niche=dict(y=(1470, 2570), spring=2250, d=50),                 # vòm nửa tròn rộng 1100, đỉnh 2800, chạy tới sàn [PHOTO]; sâu 50 [ASSUMED]
             low=(3300, 1650),                                              # tường thấp nối tới y = 3300, cao 1650 [PHOTO]
             bonggio=(2, round((BEAM[0]-1650)/200)))                        # ô trống phía trên lắp bông gió: chủ nhà yêu cầu; viên 200 [ASSUMED]
DROP = dict(r=(12550, 100, 13080, 3300), h=(2900, 3460))                    # dầm hạ trần bọc thạch cao trước vách: sâu 530 [PHOTO]

# --- mái: (x, h mặt dưới tấm lợp). [SCALED] theo hình vẽ (~17,5% và ~12%), khớp cao độ ghi 1400; số ghi 10% và 7% có vẻ là độ.
ROOF_T = 70
GUTTER = [(-400, -200, 2933, 3215), (12780, 12980, 6515, 6770), (27280, 27480, 6850, 7120)]   # [SCALED] máng xối: x0, x1, đáy, đỉnh
ROOFS = dict(
    xe=[(-400, 3130), (4350, 3452)],
    khach=[(3750, 3850), (12980, 4958)],
    truoc=[(12780, 6677), (21080, 8160)],
    sau=[(21080, 8160), (27280, 7063)])
SKY = dict(x=(17580, 22125), y=(1100, 2100), up=350)      # [DRAWN] mái lấy sáng nâng 350
PURLIN = dict(khach=850, truoc=900, sau=850)              # bước theo chiều dốc; [DRAWN] trừ khach: [SCALED]
WELL = dict(rect=(27300, 100, 28400, 2200), h=(PARAPET+150, PARAPET+40))   # mặt bằng, hướng dốc sang phải [DRAWN]; cao độ mép trái, mép phải [ASSUMED]

# --- cửa chính: chủ nhà yêu cầu 4 cánh, đặt giữa nhà, thay cửa 2 cánh lệch phải (y 1400-3000) của bản vẽ. plan.py vẫn theo bản vẽ.
MAIN = (750, 2750)             # tim 1750 = giữa nhà; rộng 2000, 4 cánh x 500, chừa bàn máy tính sâu tới y = 700 [ASSUMED]
MAIN_WALLS = [(4350, 100, 4550, MAIN[0]), (4350, MAIN[1], 4550, 3400)]      # bỏ cửa sổ 500 bên trái, xây kín hai bên
POT_Y = 650                    # bồn cây trước nhà thu ngắn từ 1300 để không chắn cửa [ASSUMED]
POT = [(3750, 100, 3850, POT_Y), (3850, POT_Y-100, 4350, POT_Y)]

# --- tường: mặc định trệt 0 -> đáy sàn lầu, lầu F1 -> mái
# tường phải chỗ để xe: xây cao 2000 tính từ nền sân, phía trên lắp bông gió: chủ nhà yêu cầu; viên khoảng 200, giằng đỉnh 100 đỡ khung mái [ASSUMED]
YARD_WALL = 2000
VOID_LOW = [(19180, 1100, 19280, 2000), (19180, 1100, 21080, 1200)]      # tường lan can thông tầng trên mặt bằng gốc [DRAWN], thay bằng song sắt như cầu thang: chủ nhà yêu cầu
BONGGIO = [dict(r=(200, 3400, 4350, 3500), b=YARD+YARD_WALL, t=FRONT_TOP-100, top=FRONT_TOP, n=(21, round((FRONT_TOP-100-YARD-YARD_WALL)/200)))]
def walls():
    o = []
    for r in [q for q in P.TRET['walls'] if q[0] != 4350] + MAIN_WALLS:
        x0, y0, x1, y1 = r
        if x1-x0 > 20000 or x0 == 28400: continue                       # tường bao: dựng theo biên dạng bên dưới
        if x1 <= 200: b, t = STREET, FRONT_TOP
        elif x0 == 4350: b, t = STREET, AX2_TOP
        elif x0 == 13080: continue                                      # vách thờ: dựng riêng theo ALTAR
        else: b, t = 0, F1-SLAB
        o.append(dict(r=r, b=b, t=t, f=0))
    o += [dict(r=r, b=0, t=CEIL['khach']+40, f=0) for r in P.TRET['new']]
    # tường lầu đứng trên sàn kết cấu, thấp hơn mặt hoàn thiện 12; riêng tường đứng trên lớp hoàn thiện thì bắt đầu từ F1
    for r in P.LAU['walls']:
        x0, y0, x1, y1 = r
        if x1-x0 > 10000: continue
        if x0 == 12980: r = (x0, 100, x1, 3400)
        o.append(dict(r=r, b=F1 if x0 == 14980 else F1-12, t=PART_TOP if x0 in (14980, 21980) else 'mai', f=1))
    low = {19180: 1200, 3750: 150, 3850: 150}                            # vách lavabo 1200 [DRAWN]; bồn cây trước nhà [ASSUMED]
    o += [dict(r=r, b=0 if r[0] == 19180 else YARD, t=low[r[0]], f=0, low=1) for r in [q for q in P.TRET['low'] if q[0] == 19180] + POT]
    for r in P.LAU['low']:
        if r in VOID_LOW: continue                                       # quanh ô thông tầng: lan can song sắt, xem GUARD
        t = PARAPET if r[0] >= 26430 else F1+1000                        # ban công [DRAWN]; lan can thang 1000 [ASSUMED]
        o.append(dict(r=r, b=F1 if r[0] in (14980, 26430, 27300, 28400) else F1-12, t=t, f=1, low=1))
    o.append(dict(r=(13180, 3300, 14980, 3400), b=0, t=PART_TOP, f=0))    # sau thang: thang ghi dài 2160 nên hết ở y = 3300 [DRAWN]; xây kín 100 còn lại là [ASSUMED]
    # tường bao hai bên theo từng đoạn (chồng nhau 1 ở x = 26430 để mặt cắt không hở vệt); tường sau
    for y0, y1 in ((0, 100), (3400, 3500)):
        xe = ((0, 4350, STREET-60, FRONT_TOP),) if y0 == 0 else ((0, 200, STREET-60, FRONT_TOP), (200, 4350, STREET-60, YARD+YARD_WALL))
        for x0, x1, b, t in (*xe, (4350, 12980, STREET-60, 'mai'), (12980, 26431, STREET-60, 'mai'), (26430, L, STREET-60, F1)):
            o.append(dict(r=(x0, y0, x1, y1), b=b, t=t, f=0, side=1))
    o.append(dict(r=(28400, 100, L, 3400), b=STREET-60, t=F1, f=0))
    return o

def columns():
    o = []
    for x in P.COL_X:
        t = FRONT_TOP if x == 0 else AX2_TOP if x == 4350 else COL8_TOP if x == 28300 else 'mai'
        # cột 200 x 200 nằm trong tường bao 100: chỉ dựng phần nhô vào trong; riêng trục 8 phía trên tường ban công thì dựng đủ
        o += [dict(r=(x, y, x+200, y+100), b=STREET if x < 4500 else BACK, t=PARAPET if x == 28300 else t, f=0) for y in (100, 3300)]
        if x == 28300: o += [dict(r=(x, y, x+200, y+200), b=PARAPET, t=t, f=0) for y in (0, 3300)]
    return o

# --- ô mở: ô, tầng, bệ, đầu, đỉnh tường phía trên. Phần tường trên / dưới ô được xây kín.
OPEN = [
    dict(r=(0, 500, 200, 3000), f=0, sill=None, head=2294, top=FRONT_TOP),               # cổng [SCALED]
    dict(r=(4350, MAIN[0], 4550, MAIN[1]), f=0, sill=0, base=STREET, head=2587, top=AX2_TOP),   # cửa chính: đầu [SCALED]
    dict(r=(19480, 2000, 20080, 2100), f=0, sill=1700, head=2200, top=F1-SLAB, glass=1),  # cửa sổ WC [DRAWN]
    dict(r=(20280, 2000, 21030, 2100), f=0, sill=None, head=2200, top=F1-SLAB),           # cửa WC [DRAWN]
    dict(r=(21080, 200, 21180, 960), f=0, sill=None, head=2200, top=F1-SLAB),             # cửa phòng ngủ 1 [ASSUMED]
    dict(r=(21080, 960, 21180, 1700), f=0, sill=900, head=2200, top=F1-SLAB, bonggio=(4, 7)),   # bông gió thay ô kính cạnh cửa: chủ nhà yêu cầu; 4 x 7 viên 185 [ASSUMED]
    dict(r=(25860, 300, 25960, 1500), f=0, sill=None, head=2200, top=F1-SLAB),            # cửa ra sân [ASSUMED]
    dict(r=(26930, 2500, 27630, 2600), f=0, sill=None, head=2200, top=F1-SLAB),           # lối vào kho [DRAWN]
    dict(r=(19480, 2000, 20080, 2100), f=1, sill=1700, head=2200, top='mai', glass=1),    # [DRAWN]
    dict(r=(21230, 2000, 21980, 2100), f=1, sill=None, head=2200, top='mai'),             # [DRAWN]
    dict(r=(21080, 200, 21180, 1000), f=1, sill=None, head=2200, top='mai'),              # [ASSUMED]
    dict(r=(21080, 1000, 21180, 2000), f=1, sill=900, head=2200, top='mai', cuaso=1),     # cửa sổ lùa 2 cánh thay vách kính phòng ngủ 2 - thông tầng: chủ nhà yêu cầu; vị trí [DRAWN], chiều cao, kiểu lùa [ASSUMED]
    dict(r=(26230, 200, 26430, 800), f=1, sill=900, head=2200, top='mai', glass=1),       # [ASSUMED]
    dict(r=(26230, 2000, 26430, 3200), f=1, sill=None, head=2200, top='mai')]             # [ASSUMED]
# ốp gạch vuông nhỏ xen màu be và nâu, viên 100 x 100, dày 8: chủ nhà yêu cầu; phạm vi và chiều cao ốp [ASSUMED]. r: lớp gạch, hole: (đầu, cuối theo chiều dài, bệ, đỉnh) tính từ sàn của tầng f
def lo_wc(f): return [(o['r'][0], o['r'][2], o['sill'] or 0, o['head']) for o in OPEN if o['r'][1] == 2000 and o['f'] == f and o['r'][2] <= 21080]      # chỉ lấy ô nằm trong mảng ốp
OP_WC = [dict(r=(19180, 1992, 21080, 2000), f=0, h=F1, hole=lo_wc(0)),          # trệt: mặt ngoài phía lavabo, tới mép sàn lầu
         dict(r=(19172, 1992, 21080, 2000), f=1, h=CEIL['lau']-F1, hole=lo_wc(1)), dict(r=(19172, 2000, 19180, 3400), f=1, h=CEIL['lau']-F1, hole=[])]       # lầu 1: mặt phía thông tầng và mặt phía không gian chung; trong phòng ngủ 2 và quanh lavabo để tường sơn trắng (chủ nhà yêu cầu)
# ốp chân tường cao 400 cùng màu gạch sàn, ở WC hai tầng và sân trước: chủ nhà yêu cầu
def chan(m, f, z, rs): return [dict(r=r, f=f, z=z, h=400, m=m, hole=[(a, b, 0, 400) for a, b in hs]) for r, *hs in rs]
OP_WC += chan('nau_wc', 0, 0, [((19280, 2100, 21080, 2108), (20280, 21030)), ((19280, 3392, 21080, 3400),), ((19280, 2108, 19288, 3392),), ((21072, 2108, 21080, 3392),), ((19480, 3092, 20230, 3100),), ((20230, 3092, 20238, 3200),)])
OP_WC += chan('nau_wc', 1, 0, [((19280, 2100, 21980, 2108), (21230, 21980)), ((19280, 3392, 21080, 3400),), ((19280, 2108, 19288, 3392),), ((21972, 2108, 21980, 2840),), ((19480, 3092, 20280, 3100),), ((20280, 3092, 20288, 3200),)])
OP_WC += chan('nau_san', 0, YARD, [((200, 112, 4350, 120),), ((200, 3380, 4350, 3388),), ((200, 120, 208, 500),), ((200, 3000, 208, 3380),), ((4342, 120, 4350, MAIN[0]),), ((4342, MAIN[1], 4350, 3380),)])
def doors():
    kind = {0: 'cong', 3: 'cong', 4: 'cong', 5: 'cong', 6: 'phong', 7: 'kinh', 8: 'kinh'}
    size = dict(cong=(YARD+30, 1840), phong=(8, 2190), kinh=(8, 2190))     # cổng [SCALED], còn lại [ASSUMED]
    o = [dict(d=d, f=0, k=kind[i], h=size[kind[i]]) for i, d in enumerate(P.TRET['doors']) if i in kind]
    o += [dict(d=d, f=1, k=k, h=size[k]) for d, k in zip(P.LAU['doors'], ('phong', 'kinh', 'kinh'))]
    return o
REM = [dict(x=21180, y=(880, 1780), h=(850, 2250), f=0),       # rèm vải che ô bông gió, treo phía phòng ngủ 1: chủ nhà yêu cầu; phủ dư mỗi bên 80, trên dưới 50 [ASSUMED]
       dict(x=4550, y=(715, 2850), h=(20, 2700), f=0, n=2, open=1)]        # rèm cửa chính: chủ nhà yêu cầu; hai cánh vén hai bên, treo phía phòng khách, che cả ô kính trên cửa; mép trái chừa bàn máy tính [ASSUMED]
FOLDS = [dict(x=(x0, x1), y=y, pivot=p, f=i) for i, fl in enumerate(P.FLOORS) for x0, x1, y, p in fl['folds']]        # cửa xếp cao 2200, xếp về phía pivot [DRAWN]
BIFOLD = [dict(x=4430, y=y, s=s, w=(MAIN[1]-MAIN[0])/4, h=(10, 2140)) for y, s in ((MAIN[0], 1), (MAIN[1], -1))]   # mỗi bên 2 cánh xếp vào nhau, mở ra ngoài; cao [SCALED]
TRANSOM = [dict(r=(60, 500, 140, 3000), h=(1845, 2294), k='cong'), dict(r=(4400, MAIN[0], 4460, MAIN[1]), h=(2145, 2587), k='chinh')]   # [SCALED]

# --- sàn
NEN = 'men'                      # nền trong nhà cả hai tầng lát gạch men viên 600 x 1200: chủ nhà yêu cầu; cạnh dài dọc nhà, màu trắng ngà [ASSUMED]. plan.py vẫn vẽ gỗ
def floors():
    mats = dict(xe=YARD, san=0)
    o = []
    for i, f in enumerate(P.FLOORS):
        for key, name, rs, at, mat, _ in f['rooms']:
            if mat in (None, 'void'): continue
            if key == 'bancong': rs = [(26430, 100, 27400, 3400), (27400, 1800, 28400, 3400)]      # chừa ô lấy sáng xuống sân sau
            o += [dict(r=r, h=(F1 if i else mats.get(key, 0)), m=mat, f=i) for r in rs]
        for mat, r in f['floor_extra']:
            if r[0] == 4350: r = (4350, MAIN[0], 4550, MAIN[1])
            h = F1 if i else (YARD if r[2] <= 200 else 0)
            if r == (13180, 100, 15080, 3400): o += [dict(r=(13180, 100, 14980, 1140), h=h, m=mat, f=i), dict(r=(14980, 100, 15080, 3400), h=h, m=mat, f=i)]   # chừa ô thang
            else: o.append(dict(r=r, h=h, m=mat, f=i))
    o += [dict(r=r, h=F1, m='wood', f=1) for r in ((19180, 1100, 19280, 2000), (19280, 1100, 21080, 1200))]      # lát kín chỗ chân tường lan can cũ
    for f in o:
        if f['m'] == 'wood': f['m'] = NEN
        elif f['m'] == 'wet': f['m'] = 'nau_wc'                                   # sàn WC, lavabo hai tầng và sân trước màu nâu đậm: chủ nhà yêu cầu; viên 300 và 600 [ASSUMED]
        elif f['h'] == YARD: f['m'] = 'nau_san'
    return o
SLABS = [dict(r=r, b=F1-SLAB, t=F1-12) for r in ((13180, 100, 14980, 1140), (15080, 100, 19280, 3400), (19280, 100, 21080, 1200), (19280, 2000, 21080, 3400),
                                                (21080, 100, 27400, 3400), (27400, 1800, 28400, 3400))]
SLABS += [dict(r=(4550, 100, 28400, 3400), b=BACK-60, t=-12), dict(r=(200, 100, 4350, 3400), b=STREET-60, t=YARD-12)]
BEAMS = [dict(r=(x, 100, x+200, 3400), b=BEAM[0], t=F1-12) for x in P.COL_X[2:]]
BEAMS += [dict(r=(26430, y, 28300, y+100), b=COL8_TOP-200, t=COL8_TOP) for y in (0, 3400)]
CEILS = [dict(r=r, h=h, f=f) for r, h, f in (
    ((4550, 100, 12550, 3300), CEIL['khach'], 0), ((15080, 100, 19180, 3400), CEIL['bep'], 0), ((19180, 100, 21080, 1200), CEIL['bep'], 0),
    ((19280, 2100, 21080, 3400), CEIL['wc'], 0), ((21180, 100, 25860, 3400), CEIL['bep'], 0), ((25860, 1900, 26830, 3400), CEIL['bep'], 0),
    ((13180, 100, 19180, 3400), CEIL['lau'], 1), ((19180, 100, 21080, 1100), CEIL['lau'], 1), ((19280, 2100, 21980, 3400), CEIL['wc2'], 1),
    ((21180, 100, 22080, 2000), CEIL['lau'], 1), ((22080, 100, 26230, 3400), CEIL['lau'], 1))]

# --- thang: 18 bậc [DRAWN], bậc 1-6 vế trái, 7-11 bậc chéo, 12-17 vế phải, bậc 18 là sàn lầu
RISER = F1/18
def stairs():
    xa, xb, xc, xd, y0, y1, y2 = 13180, 13960, 14200, 14980, 1140, 2520, 3300
    o = [[(xa, y0+230*i), (xb, y0+230*i), (xb, y0+230*(i+1)), (xa, y0+230*(i+1))] for i in range(6)]
    o += [[(xa, y1), (xb, y1), (xa, y2)], [(xb, y1), (xb, y2), (xa, y2)], [(xb, y1), (xc, y1), (xc, y2), (xb, y2)], [(xc, y1), (xd, y2), (xc, y2)], [(xc, y1), (xd, y1), (xd, y2)]]
    o += [[(xc, y1-230*(i+1)), (xd, y1-230*(i+1)), (xd, y1-230*i), (xc, y1-230*i)] for i in range(6)]
    return [dict(p=p, t=round((i+1)*RISER, 1), b=round(max(0, (i+1)*RISER-300), 1)) for i, p in enumerate(o)]
STEPS = [dict(r=r, b=YARD-12, t=-154) for r in [(4050, POT_Y, 4350, 3400)]]    # [SCALED], kéo dài sang trái theo cửa mới
GUARD = [dict(a=(13180, 1140), b=(14200, 1140), h=(F1, F1+1050)),  # lan can mép sàn [SCALED]
         dict(a=(19225, 1200), b=(21080, 1200), h=(F1, F1+1050)), dict(a=(19280, 1145), b=(19280, 2000), h=(F1, F1+1050))]      # quanh ô thông tầng, cùng kiểu và chiều cao với lan can thang [ASSUMED]
# hàng rào ba mặt sân sau trên lầu, dựng trên tường ban công 900: chủ nhà yêu cầu; song sắt trắng cao 1000, đỉnh rào 1900 so với sàn [ASSUMED]. a → b là tim rào
RAO = [dict(a=(26430, 50), b=(28300, 50)), dict(a=(26430, 3450), b=(28300, 3450)), dict(a=(28450, 200), b=(28450, 3300))]
RAO_H = (PARAPET, F1+1900)
RAIL = 900                                                         # tay vịn theo thang [ASSUMED]

# tranh phòng khách: chủ nhà yêu cầu nhiều tranh; cỡ, chỗ treo, hình vẽ [ASSUMED]. Mỗi cột: (rộng, [cao từng bức từ dưới lên]), khe 70
def tranh(cols, base, k=0, gap=70):
    out, u = [], 0
    for w, hs in cols:
        h = base
        for t in hs: out.append([u, h, w, t, k % 16, k % 3]); h += t+gap; k += 5
        u += w+gap
    return out, u-gap
TRANH = [(6260, 3300, 'y-', tranh([(420, [560, 420, 630]), (700, [500, 1180]), (500, [700, 340, 570]), (1000, [680, 1000]), (500, [500, 640, 470]), (760, [1050, 630]), (420, [420, 560, 630])], 1050)),
         (7460, 100, 'y+', tranh([(400, [520]), (400, [520]), (640, [520]), (400, [520]), (400, [520])], 1960, 6)),
         (4660, 100, 'y+', tranh([(420, [440, 440]), (640, [950]), (420, [440, 440])], 1450, 3))]
# bằng khen: chủ nhà yêu cầu nhiều; khung 460 x 337 cho giấy A3 420 x 297, xếp lưới, chỗ treo [ASSUMED]
def bang(cols, rows, base):
    out, w = tranh([(460, [337]*rows)]*cols, base, gap=45)
    for i, d in enumerate(out): c, r = divmod(i, rows); d[4], d[5] = (r+c*3+(r//2)*c) % 4, (r+c) % 3      # xáo mẫu và khung
    return out, w
BANG = [(4680, 3300, 'y-', bang(3, 4, 1150)), (10960, 100, 'y+', bang(4, 4, 1150))]
# quạt trần: chủ nhà yêu cầu ở phòng khách, khu thờ, chỗ ăn, phòng ngủ 2, không gian chung trên lầu. (x, y), trần, cánh cách trần, đường kính [ASSUMED]
# chỗ ăn: bàn nằm dưới thang, không treo ngay trên bàn được nên treo ở trần bếp sát bàn
QUAT = [dict(f=0, p=(8900, 1700), top=CEIL['khach'], drop=600, d=1400), dict(f=0, p=(11650, 1700), top=CEIL['khach'], drop=600, d=1200), dict(f=0, p=(15850, 1650), top=CEIL['bep'], drop=320, d=1200),
        dict(f=0, p=(22400, 800), top=CEIL['bep'], drop=250, d=1000),      # phòng ngủ 1: loại nhỏ, treo trên lối đi
        dict(f=1, p=(24280, 1750), top=CEIL['lau'], drop=400, d=1400), dict(f=1, p=(15900, 1600), top=CEIL['lau'], drop=400, d=1200)]      # không gian chung: mép cánh cách giường tầng 650 cho an toàn

# --- đồ đạc: loại, tầng, ô mặt bằng, (đáy, đỉnh), tên. Ô lấy theo plan.py; chiều cao [ASSUMED]
def furn():
    o = []
    def a(k, f, r, h=(0, 0), **kw): o.append(dict(k=k, f=f, r=r, h=h, **kw))
    # bàn máy tính thay tủ cao 1800 x 600 của mặt bằng gốc, theo yêu cầu chủ nhà; giữ nguyên ô, cao bàn và máy [ASSUMED]
    a('maytinh', 0, (4550, 100, 6350, 700), (0, 750), face='y+'); a('ghe', 0, (5235, 620, 5665, 1050), (0, 850), face='y-')
    a('ke', 0, (6350, 100, 7415, 400), (0, 2400), n=5, face='y+')
    a('hoc', 0, (7415, 100, 9815, 550), (150, 550), n=4, face='y+')
    a('tv', 0, (7865, 110, 9365, 150), (950, 1800))
    a('ke', 0, (9815, 100, 10880, 400), (0, 2400), n=5, face='y+')
    for x, y, face, (ds, w) in TRANH: a('tranh', 0, (x, y-30, x+w, y) if face == 'y-' else (x, y, x+w, y+30), (0, 0), face=face, ds=ds)
    for x, y, face, (ds, w) in BANG: a('tranh', 0, (x, y-30, x+w, y) if face == 'y-' else (x, y, x+w, y+30), (0, 0), face=face, ds=ds, bang=1)
    # tủ giày: tủ thấp 1800 x 300 cạnh cửa của mặt bằng gốc, dời ra sân để xe theo yêu cầu chủ nhà; dài còn 1440 để vừa giữa xe Lead và bậc thềm, cao 1800 bù chỗ chứa [ASSUMED]
    a('tu', 0, (2600, 3088, 4040, 3388), (YARD, YARD+1800), n=4, face='y-')
    # bộ salon gỗ đen kiểu thập niên 1990, khảm xà cừ: chủ nhà yêu cầu 1 ghế dài, 2 ghế đơn, 2 đôn, 1 bàn (thay sofa nệm và ghế nằm); kích thước và chỗ đặt [ASSUMED]
    # tất cả ghế và đôn vuông xếp một hàng, lưng tựa tường phải (mặt tường y 3300): chủ nhà yêu cầu; đôn xen giữa ghế đơn và ghế dài
    a('salon', 0, (7750, 2540, 10050, 3290), (0, 1000), n=3, face='y-')
    for x in (6430, 10570): a('salon', 0, (x, 2540, x+800, 3290), (0, 1000), n=1, face='y-')
    for x in (7290, 10110): a('donvuong', 0, (x, 2890, x+400, 3290), (0, 450), face='y-')
    a('banche', 0, (8200, 1590, 9600, 2240), (0, 480))
    # chủ nhà yêu cầu bỏ tủ thờ, treo Thánh Giá, tượng Đức Mẹ (trái), Thánh Giuse (phải) trong hốc vòm; cỡ và cao độ treo [ASSUMED]
    a('tuongtho', 0, (12950, 1470, 13130, 2570), (1350, 2600), face='x-', statue=600, cross=(1720, 2600))
    # kệ thờ gia tiên treo tường phải cạnh vách thờ: chủ nhà yêu cầu; kệ 1070 x 480, mặt kệ 1270 thấp hơn chân tượng 1350, đồ thờ và chỗ treo [ASSUMED]
    a('giatien', 0, (11650, 2820, 12720, 3300), (1100, 1270), face='y-')
    # bỏ vách 100 cạnh tủ thờ và vách lam trước vách thờ của mặt bằng gốc: ảnh phần thô không có, và chúng che mất vòm
    # hai xe máy dựng dọc hai bên sân, đầu quay ra cổng, chừa lối giữa: chủ nhà yêu cầu; Jupiter đen, Lead đỏ; cỡ xe gần đúng theo loại xe [ASSUMED]
    a('jupiter', 0, (1000, 150, 2935, 830), (YARD, YARD+1100)); a('lead', 0, (700, 2670, 2540, 3350), (YARD, YARD+1130))
    # bàn ăn 1200 x 700 cho 3 người, dời về cạnh cầu thang, nửa bàn nằm dưới vế thang trên (gầm thang chỗ thấp nhất trên bàn 1867): chủ nhà yêu cầu; chỗ đặt [ASSUMED]
    a('ban', 0, BAN, (0, 750))
    for y in (1400, 1970): a('ghe', 0, (14620, y, 15050, y+430), (0, 800), face='x-')
    a('ghe', 0, (14155, 970, 14585, 1400), (0, 800), face='y+')
    # tủ đồ khô mỏng ở tường trống đối diện bếp, chỗ bàn ăn cũ: chủ nhà yêu cầu, cánh kính; cao dưới 1500; 3200 x 300 x 1400 kín giữa hai cột nhà, 8 cánh, 8 cột x 4 tầng = 32 ngăn [ASSUMED]
    a('tukinh', 0, (15180, 100, 18380, 400), (0, 1400), n=8, rows=4, face='y+')
    # máy lọc nước nóng lạnh Karofi của chủ nhà: đứng đầu dãy tủ chậu, thay tủ rác 400, ống đi thẳng qua hông tủ chậu; hở lưng 50 cho ống; chưa rõ model,
    # lấy cỡ KAD-M68 320 x 400 x 990 (cellphones.com.vn); các model khác tra được: 310-320 x 380-415 x 960-990
    a('locnuoc', 0, (18730, 1110, 19130, 1430), (0, 990), face='x-')
    a('lavabo', 0, (19294, 1200, 20254, 2000), (780, 850), c=(19774, 1700))
    # gương và đèn rọi xuống trên lavabo: chủ nhà yêu cầu; gương tròn (chủ nhà yêu cầu) đường kính 640, tim thẳng tim chậu, đỉnh 1655 vì cửa sổ WC bắt đầu từ 1700 [ASSUMED]
    a('guongden', 0, (19454, 1872, 20094, 1992), (1015, 1655), face='y-')
    a('voisen', 0, (19480, 2140, 20030, 3100), face='y-'); a('kinh', 0, (20220, 2800, 20230, 3100), (0, 2000)); a('xi', 0, (20480, 2740, 20880, 3400), face='y-')
    # chủ nhà yêu cầu bỏ tủ đầu giường ở cả hai phòng ngủ
    # phòng ngủ 1: hai giường 1200 x 2000 (chủ nhà yêu cầu), đầu giường tựa tường phải, cộng 60 đầu giường; khe giữa 780, cột trục 6 nằm trong khe; chừa lối 1240 [ASSUMED]
    for x in (21180, 23160): a('giuong', 0, (x, 1340, x+1200, 3400), (0, 900), face='y-', n=1)
    a('giat', 0, (27650, 1690, 28400, 2290), (0, 850), face='x-')
    # kệ để đồ giặt trên máy giặt; giàn phơi kéo lên xuống treo dưới ô lấy sáng (ô trống 27400-28400 x 100-1800) để hứng nắng từ trên: chủ nhà yêu cầu;
    # 2 thanh dài 1500, cao 2880, đồ treo thấp nhất khoảng 2140 nên đi dưới không chạm đầu [ASSUMED]
    a('ketreo', 0, (28050, 1600, 28400, 2380), (1475, 1500), face='x-')
    a('gianphoi', 0, (27400, 100, 28400, 1800), (2880, 3080), face='x-')
    # lầu 1
    a('kinh', 1, (20270, 2700, 20280, 3100), (0, 2000)); a('voisen', 1, (19480, 2140, 20030, 3100), face='y-'); a('xi', 1, (20480, 2740, 20880, 3400), face='y-')
    a('lavabo', 1, (21080, 2840, 21980, 3400), (780, 850), c=(21527, 3100))
    a('guongden', 1, (21207, 3272, 21847, 3392), (1180, 1820), face='y-')      # như tầng trệt, treo cao hơn vì không vướng cửa sổ [ASSUMED]
    a('tu', 1, (22080, 2000, 22680, 3300), (0, 2400), n=3, face='x+')
    
    # phòng ngủ 2: giường 1800 x 1800 (chủ nhà yêu cầu), cộng 60 đầu giường; cách tủ áo 800, chừa 950 ra cửa ban công [ASSUMED]
    a('giuong', 1, (23480, 1540, 25280, 3400), (0, 1050), face='y-')
    # không gian chung: giường tầng (dưới 1400 x 2000, trên 1200 x 2000), chủ nhà yêu cầu; dọc tường phải, đầu giường sát tường WC, hở tường 100 vì cột trục 5; mặt giát tầng trên 1500, lan can 2050 dưới trần 3000 [ASSUMED]
    a('giuongtang', 1, (17150, 1900, 19150, 3300), (0, 2050), face='x+', deck=1500, up=1200, dao=1)
    a('hoc', 1, (22680, 100, 25080, 500), (150, 550), n=4, face='y+'); a('tv', 1, (23630, 110, 24930, 150), (950, 1700))
    a('banviet', 1, (25080, 100, 26230, 700), (720, 750), p=next(f for f in P.LAU['furn'] if f[0] == 'poly')[1]); a('don', 1, (25581, 785, 25931, 1135), (0, 450))
    a('giat', 1, (26440, 960, 27250, 1755), (0, 850), face='y+')
    a('cay', 1, (26550, 150, 27150, 750), (0, 1300)); a('cay', 1, (15200, 2700, 15800, 3300), (0, 1500)); a('cay', 0, (3850, 100, 4350, 550), (YARD, 700), pot=0)
    return o
BAN = (14020, 1300, 14720, 2500)

def main():
    # bếp và khu thay đồ có trục riêng X = gốc - x, Z = 3400 - y
    # khác bep-3d: bỏ tủ rác 400 cuối dãy chậu để đặt máy lọc nước; mặt đá dừng ở Z = 1960, thêm nẹp 60 cho mép chậu có chỗ tựa [ASSUMED]
    chau_end = 1960; drawers = [d[1:4] for d in K.DRAWERS if d[0] != 'rac_1'] + [('chau', (1900, chau_end), K.Y_ALL)]
    bep = dict(x0=19180, y0=3400, run=N.RUN, base=N.BASE, drawers=drawers, corner=K.CORNER, sinkz=K.SINK_Z[:-1]+[chau_end], d=K.BASE_D, stone=K.STONE, kick=K.KICK_H,
               topY=K.TOP_Y, topD=K.TOP_D, midY=K.MID_Y, midD=K.MID_D, hoodX=K.HOOD_X, hoodCab=K.HOOD_CAB_Y, hoodBot=K.HOOD['arc_end'], open=K.OPEN_SHELF, tallY=K.TALL_Y, overY=K.OVER_Y,
               hob=K.HOB, sink=K.SINK, splash=K.SPLASH_Y, fridge=dict(y=K.FRIDGE['y'], z=K.FRIDGE['z'], split=K.FRIDGE['split']), sinkWall=(K.SINK_WALL_FULL_Z, K.SINK_WALL_LOW_Z, K.SINK_WALL_LOW_H))
    td = dict(x0=26830, y0=3400, T1=N.T1, T2=N.T2, corner=N.CORNER, kick=N.KICK, top=N.TOP, loft=N.LOFT, t=N.T, mid=N.T2_MID, railLow=N.RAIL_LOW, shelf=N.MID_SHELF, railHigh=N.RAIL_HIGH, railZ=N.RAIL_Z, railX=N.RAIL_X,
              drawer=N.T1_DRAWER, t1top=N.T1_TOP, t1doors=N.T1_DOORS, t1doorY=N.T1_DOOR_Y, t1z=N.T1_Z, mirror=N.MIRROR)
    rooms = [dict(id=k, name=n, at=at, f=i, rects=rs, area=round(P.area(rs), 1) if k not in ('tho', 'thaydo') else None) for i, f in enumerate(P.FLOORS) for k, n, rs, at, m, s in f['rooms']]
    print(json.dumps(dict(W=W, L=L, axes=P.AXES, F1=F1, STREET=STREET, YARD=YARD, BACK=BACK, walls=walls(), cols=columns(), open=OPEN, doors=doors(), folds=FOLDS, bifold=BIFOLD, rem=REM, quat=QUAT, transom=TRANSOM, floors=floors(),
        slabs=SLABS, beams=BEAMS, ceils=CEILS, altar=ALTAR, bonggio=BONGGIO, yardWall=YARD+YARD_WALL, drop=DROP, stairs=stairs(), steps=STEPS, guard=GUARD, opWc=OP_WC, rao=RAO, raoH=RAO_H, rail=RAIL, roofs=ROOFS, roofT=ROOF_T, sky=SKY, purlin=PURLIN, gutter=GUTTER, well=WELL, FRONT_TOP=FRONT_TOP, PARAPET=PARAPET,
        furn=furn(), bep=bep, td=td, rooms=rooms), ensure_ascii=False))
if __name__ == '__main__': main()
