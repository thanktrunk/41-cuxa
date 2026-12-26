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
CEIL = dict(khach=3000, bep=2900, wc=2700, lau=F1+3000, wc2=F1+2700)   # [DRAWN], trừ khach: ghi 3200 nhưng đo từ sàn được 3000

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

# --- tường: mặc định trệt 0 -> đáy sàn lầu, lầu F1 -> mái
def walls():
    o = []
    for r in P.TRET['walls']:
        x0, y0, x1, y1 = r
        if x1-x0 > 20000 or x0 == 28400: continue                       # tường bao: dựng theo biên dạng bên dưới
        if x1 <= 200: b, t = STREET, FRONT_TOP
        elif x0 == 4350: b, t = STREET, AX2_TOP
        elif x0 == 13080: b, t = 0, BEAM[0]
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
    o += [dict(r=r, b=0 if r[0] == 19180 else YARD, t=low[r[0]], f=0, low=1) for r in P.TRET['low']]
    for r in P.LAU['low']:
        t = PARAPET if r[0] >= 26430 else F1+1000                        # ban công [DRAWN]; lan can thang, thông tầng 1000 [ASSUMED]
        o.append(dict(r=r, b=F1 if r[0] in (14980, 26430, 27300, 28400) else F1-12, t=t, f=1, low=1))
    o.append(dict(r=(13180, 3300, 14980, 3400), b=0, t=PART_TOP, f=0))    # sau thang: thang ghi dài 2160 nên hết ở y = 3300 [DRAWN]; xây kín 100 còn lại là [ASSUMED]
    # tường bao hai bên theo từng đoạn (chồng nhau 1 ở x = 26430 để mặt cắt không hở vệt); tường sau
    for y0, y1 in ((0, 100), (3400, 3500)):
        for x0, x1, b, t in ((0, 4350, STREET-60, FRONT_TOP), (4350, 12980, STREET-60, 'mai'), (12980, 26431, STREET-60, 'mai'), (26430, L, STREET-60, F1)):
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
    dict(r=(4350, 500, 4550, 1000), f=0, sill=400, base=STREET, head=2587, top=AX2_TOP, glass=1),  # cửa sổ trước: đầu [SCALED], bệ [ASSUMED]
    dict(r=(4350, 1400, 4550, 3000), f=0, sill=0, base=STREET, head=2587, top=AX2_TOP),   # cửa chính [SCALED]
    dict(r=(19480, 2000, 20080, 2100), f=0, sill=1700, head=2200, top=F1-SLAB, glass=1),  # cửa sổ WC [DRAWN]
    dict(r=(20280, 2000, 21030, 2100), f=0, sill=None, head=2200, top=F1-SLAB),           # cửa WC [DRAWN]
    dict(r=(21080, 200, 21180, 960), f=0, sill=None, head=2200, top=F1-SLAB),             # cửa phòng ngủ 1 [ASSUMED]
    dict(r=(21080, 960, 21180, 1700), f=0, sill=900, head=2200, top=F1-SLAB, glass=1),    # ô kính cạnh cửa [ASSUMED]
    dict(r=(25860, 300, 25960, 1500), f=0, sill=None, head=2200, top=F1-SLAB),            # cửa ra sân [ASSUMED]
    dict(r=(26930, 2500, 27630, 2600), f=0, sill=None, head=2200, top=F1-SLAB),           # lối vào kho [DRAWN]
    dict(r=(19480, 2000, 20080, 2100), f=1, sill=1700, head=2200, top='mai', glass=1),    # [DRAWN]
    dict(r=(21230, 2000, 21980, 2100), f=1, sill=None, head=2200, top='mai'),             # [DRAWN]
    dict(r=(21080, 200, 21180, 1000), f=1, sill=None, head=2200, top='mai'),              # [ASSUMED]
    dict(r=(21080, 1000, 21180, 2000), f=1, sill=900, head=2200, top='mai', glass=1),     # vách kính phòng ngủ 2 - thông tầng: vị trí [DRAWN], chiều cao [ASSUMED]
    dict(r=(26230, 200, 26430, 800), f=1, sill=900, head=2200, top='mai', glass=1),       # [ASSUMED]
    dict(r=(26230, 2000, 26430, 3200), f=1, sill=None, head=2200, top='mai')]             # [ASSUMED]
def doors():
    kind = {0: 'cong', 3: 'cong', 4: 'cong', 5: 'cong', 1: 'chinh', 2: 'chinh', 6: 'go', 7: 'kinh', 8: 'kinh'}
    size = dict(cong=(YARD+30, 1840), chinh=(10, 2140), go=(8, 2190), kinh=(8, 2190))     # cổng, cửa chính [SCALED], còn lại [ASSUMED]
    o = [dict(d=d, f=0, k=kind[i], h=size[kind[i]]) for i, d in enumerate(P.TRET['doors'])]
    o += [dict(d=d, f=1, k=k, h=size[k]) for d, k in zip(P.LAU['doors'], ('go', 'kinh', 'kinh'))]
    return o
FOLDS = [dict(x=(x0, x1), y=y, pivot=p, f=i) for i, fl in enumerate(P.FLOORS) for x0, x1, y, p in fl['folds']]        # cửa xếp cao 2200, xếp về phía pivot [DRAWN]
TRANSOM = [dict(r=(60, 500, 140, 3000), h=(1845, 2294), k='cong'), dict(r=(4400, 1400, 4460, 3000), h=(2145, 2587), k='chinh')]   # [SCALED]

# --- sàn
def floors():
    mats = dict(xe=YARD, san=0)
    o = []
    for i, f in enumerate(P.FLOORS):
        for key, name, rs, at, mat, _ in f['rooms']:
            if mat in (None, 'void'): continue
            if key == 'bancong': rs = [(26430, 100, 27400, 3400), (27400, 1800, 28400, 3400)]      # chừa ô lấy sáng xuống sân sau
            o += [dict(r=r, h=(F1 if i else mats.get(key, 0)), m=mat, f=i) for r in rs]
        for mat, r in f['floor_extra']:
            h = F1 if i else (YARD if r[2] <= 200 else 0)
            if r == (13180, 100, 15080, 3400): o += [dict(r=(13180, 100, 14980, 1140), h=h, m=mat, f=i), dict(r=(14980, 100, 15080, 3400), h=h, m=mat, f=i)]   # chừa ô thang
            else: o.append(dict(r=r, h=h, m=mat, f=i))
    return o
SLABS = [dict(r=r, b=F1-SLAB, t=F1-12) for r in ((13180, 100, 14980, 1140), (15080, 100, 19280, 3400), (19280, 100, 21080, 1200), (19280, 2000, 21080, 3400),
                                                (21080, 100, 27400, 3400), (27400, 1800, 28400, 3400))]
SLABS += [dict(r=(4550, 100, 28400, 3400), b=BACK-60, t=-12), dict(r=(200, 100, 4350, 3400), b=STREET-60, t=YARD-12)]
BEAMS = [dict(r=(x, 100, x+200, 3400), b=BEAM[0], t=F1-12) for x in P.COL_X[2:]]
BEAMS += [dict(r=(26430, y, 28300, y+100), b=COL8_TOP-200, t=COL8_TOP) for y in (0, 3400)]
CEILS = [dict(r=r, h=h, f=f) for r, h, f in (
    ((4550, 100, 12980, 3300), CEIL['khach'], 0), ((15080, 100, 19180, 3400), CEIL['bep'], 0), ((19180, 100, 21080, 1200), CEIL['bep'], 0),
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
STEPS = [dict(r=r, b=YARD-12, t=-154) for r in P.TRET['steps']]    # [SCALED]
GUARD = [dict(a=(13180, 1140), b=(14200, 1140), h=(F1, F1+1050))]  # lan can mép sàn [SCALED]
RAIL = 900                                                         # tay vịn theo thang [ASSUMED]

# --- đồ đạc: loại, tầng, ô mặt bằng, (đáy, đỉnh), tên. Ô lấy theo plan.py; chiều cao [ASSUMED]
def furn():
    o = []
    def a(k, f, r, h=(0, 0), **kw): o.append(dict(k=k, f=f, r=r, h=h, **kw))
    a('tu', 0, (4550, 100, 6350, 700), (0, 2400), n=4, face='y+')
    a('ke', 0, (6350, 100, 7415, 400), (0, 2400), n=5, face='y+')
    a('hoc', 0, (7415, 100, 9815, 550), (150, 550), n=4, face='y+')
    a('tv', 0, (7865, 110, 9365, 150), (950, 1800))
    a('ke', 0, (9815, 100, 10880, 400), (0, 2400), n=5, face='y+')
    a('tu', 0, (4550, 3000, 6350, 3300), (0, 1000), n=4, face='y-')
    a('sofa', 0, (7563, 2540, 9763, 3245), (0, 800), face='y-')
    a('khoi', 0, (10880, 2600, 10980, 3300), (0, 2400), m='go')
    a('tho', 0, (10980, 2700, 12780, 3300), (0, 1270), face='y-')
    a('lam', 0, (12780, 1375, 13080, 3300), (0, 2400), face='x-')
    # bàn ăn 1200 x 700 sát tường trái theo noi-that (mặt bằng gốc: 1600 x 800 cạnh thang)
    a('ban', 0, BAN, (0, 750))
    for x in (16350, 16900): a('ghe', 0, (x, 700, x+430, 1130), (0, 800), face='y-')
    a('ghe', 0, (15800, 240, 16330, 660), (0, 800), face='x+')
    a('lavabo', 0, (19294, 1200, 20254, 2000), (780, 850), c=(19774, 1700))
    a('voisen', 0, (19480, 2140, 20030, 3100), face='y-'); a('kinh', 0, (20220, 2800, 20230, 3100), (0, 2000)); a('xi', 0, (20480, 2740, 20880, 3400), face='y-')
    a('hoc', 0, (21180, 2795, 21980, 3300), (0, 500), n=1, face='y-'); a('giuong', 0, (21980, 1200, 23580, 3300), (0, 1050), face='y-')
    a('hoc', 0, (23580, 2840, 24360, 3300), (0, 500), n=1, face='y-')
    a('giat', 0, (27650, 1690, 28400, 2290), (0, 850), face='x-')
    # lầu 1
    a('kinh', 1, (20270, 2700, 20280, 3100), (0, 2000)); a('voisen', 1, (19480, 2140, 20030, 3100), face='y-'); a('xi', 1, (20480, 2740, 20880, 3400), face='y-')
    a('lavabo', 1, (21080, 2840, 21980, 3400), (780, 850), c=(21527, 3100))
    a('tu', 1, (22080, 2000, 22680, 3300), (0, 2400), n=3, face='x+')
    a('hoc', 1, (22680, 3000, 23480, 3400), (0, 500), n=1, face='y-'); a('giuong', 1, (23480, 1300, 25080, 3400), (0, 1050), face='y-')
    a('hoc', 1, (25080, 3000, 25880, 3400), (0, 500), n=1, face='y-')
    a('hoc', 1, (22680, 100, 25080, 500), (150, 550), n=4, face='y+'); a('tv', 1, (23630, 110, 24930, 150), (950, 1700))
    a('banviet', 1, (25080, 100, 26230, 700), (720, 750), p=next(f for f in P.LAU['furn'] if f[0] == 'poly')[1]); a('don', 1, (25581, 785, 25931, 1135), (0, 450))
    a('giat', 1, (26440, 960, 27250, 1755), (0, 850), face='y+')
    a('cay', 1, (26550, 150, 27150, 750), (0, 1300)); a('cay', 1, (18550, 1200, 19150, 1800), (0, 1500)); a('cay', 0, (3850, 450, 4350, 900), (YARD, 700), pot=0)
    return o
BAN = (16250, 100, 17450, 800)

def main():
    # bếp và khu thay đồ có trục riêng X = gốc - x, Z = 3400 - y
    bep = dict(x0=19180, y0=3400, run=N.RUN, base=N.BASE, drawers=[d[1:4] for d in K.DRAWERS], corner=K.CORNER, sinkz=K.SINK_Z, d=K.BASE_D, stone=K.STONE, kick=K.KICK_H,
               topY=K.TOP_Y, topD=K.TOP_D, midY=K.MID_Y, midD=K.MID_D, hoodX=K.HOOD_X, hoodCab=K.HOOD_CAB_Y, hoodBot=K.HOOD['arc_end'], open=K.OPEN_SHELF, tallY=K.TALL_Y, overY=K.OVER_Y,
               hob=K.HOB, sink=K.SINK, splash=K.SPLASH_Y, fridge=dict(y=K.FRIDGE['y'], z=K.FRIDGE['z'], split=K.FRIDGE['split']), sinkWall=(K.SINK_WALL_FULL_Z, K.SINK_WALL_LOW_Z, K.SINK_WALL_LOW_H))
    td = dict(x0=26830, y0=3400, T1=N.T1, T2=N.T2, corner=N.CORNER, kick=N.KICK, top=N.TOP, loft=N.LOFT, t=N.T, mid=N.T2_MID, railLow=N.RAIL_LOW, shelf=N.MID_SHELF, railHigh=N.RAIL_HIGH, railZ=N.RAIL_Z, railX=N.RAIL_X,
              drawer=N.T1_DRAWER, t1top=N.T1_TOP, t1doors=N.T1_DOORS, t1doorY=N.T1_DOOR_Y, t1z=N.T1_Z, mirror=N.MIRROR)
    rooms = [dict(id=k, name=n, at=at, f=i, rects=rs, area=round(P.area(rs), 1) if k not in ('tho', 'thaydo') else None) for i, f in enumerate(P.FLOORS) for k, n, rs, at, m, s in f['rooms']]
    print(json.dumps(dict(W=W, L=L, axes=P.AXES, F1=F1, STREET=STREET, YARD=YARD, BACK=BACK, walls=walls(), cols=columns(), open=OPEN, doors=doors(), folds=FOLDS, transom=TRANSOM, floors=floors(),
        slabs=SLABS, beams=BEAMS, ceils=CEILS, stairs=stairs(), steps=STEPS, guard=GUARD, rail=RAIL, roofs=ROOFS, roofT=ROOF_T, sky=SKY, purlin=PURLIN, gutter=GUTTER, well=WELL, FRONT_TOP=FRONT_TOP, PARAPET=PARAPET,
        furn=furn(), bep=bep, td=td, rooms=rooms), ensure_ascii=False))
if __name__ == '__main__': main()
