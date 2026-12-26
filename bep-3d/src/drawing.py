"""Tờ A3 tủ dưới phương án 2 (mặt bằng góc L, hai mặt đứng, mặt cắt, bảng công năng), tỷ lệ 1:20, sinh từ spec.py.  python drawing.py <tệp .html>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec as S, base
K = 20; out = []; e = out.append
def net(id):
    """Chiều cao lọt lòng đựng được đồ: từ mặt đáy hộp tới vật cản phía trên, trừ hở 5."""
    y = next(d[3] for d in S.DRAWERS if d[0] == id); top = {S.Y_LOW: S.Y_LOW[1]-S.GOLA_C[0], S.Y_MID: S.Y_MID[1]}.get(y, S.GOLA_L)
    if id == 'bep_3': top = S.HOB_SHIELD
    if id == 'chau_2': top = 612                     # đáy hộc chậu
    return top-(base.sill(y[0])+base.FLOOR)-5
class V:
    """Khung vẽ: gốc giấy (mm) và phép chiếu."""
    def __init__(s, ox, oy, fx=1, fy=1, x0=0, y0=0, k=K): s.o = (ox, oy); s.f = (fx, fy); s.z = (x0, y0); s.k = k
    def p(s, x, y): return s.o[0]+s.f[0]*(x-s.z[0])/s.k, s.o[1]+s.f[1]*(y-s.z[1])/s.k
    def poly(s, pts, c='l', close=True): e(f'<path class="{c}" d="M'+'L'.join('%.2f %.2f' % s.p(*q) for q in pts)+('Z' if close else '')+'"/>')
    def rect(s, x, y, c='l'): s.poly([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], c)
    def line(s, a, b, c='l'): s.poly([a, b], c, False)
    def text(s, x, y, t, c='t', dy=0, rot=0): a, b = s.p(x, y); e(f'<text class="{c}" x="{a:.2f}" y="{b+dy:.2f}"'+(f' transform="rotate({rot} {a:.2f} {b+dy:.2f})"' if rot else '')+f'>{t}</text>')
    def arc(s, c, r, a0, a1, cl='d', n=40): s.poly([(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)), c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)], cl, False)
    def dim(s, a, b, off, vert=False, t=None, shift=0):
        """Đường kích thước: a, b là hai điểm, off là khoảng dời trên giấy (mm)."""
        (x1, y1), (x2, y2) = s.p(*a), s.p(*b); d = abs((y2-y1) if vert else (x2-x1))*s.k; t = t or f'{d:.0f}'
        if vert:
            x = x1+off; e(f'<path class="k" d="M{x:.2f} {y1:.2f}V{y2:.2f}M{x-1.4:.2f} {y1:.2f}h2.8M{x-1.4:.2f} {y2:.2f}h2.8M{x-.8:.2f} {y1+.8:.2f}l1.6 -1.6M{x-.8:.2f} {y2+.8:.2f}l1.6 -1.6"/>')
            m = (y1+y2)/2; side = abs(y2-y1) < 4.4; e(f'<text class="n" x="{x-1 if not side else x+(3.4 if off > 0 else -3.4):.2f}" y="{m+(.9 if side else 0)+shift:.2f}"'+('' if side else f' transform="rotate(-90 {x-1:.2f} {m:.2f})"')+f'>{t}</text>')
        else:
            y = y1+off; e(f'<path class="k" d="M{x1:.2f} {y:.2f}H{x2:.2f}M{x1:.2f} {y-1.4:.2f}v2.8M{x2:.2f} {y-1.4:.2f}v2.8M{x1-.8:.2f} {y+.8:.2f}l1.6 -1.6M{x2-.8:.2f} {y+.8:.2f}l1.6 -1.6"/><text class="n" x="{(x1+x2)/2:.2f}" y="{y-1:.2f}">{t}</text>')
def title(x, y, n, t, sub=''): e(f'<circle class="l" cx="{x+3.4}" cy="{y-1.4}" r="3.4"/><text class="h" x="{x+3.4}" y="{y}" text-anchor="middle">{n}</text><text class="h" x="{x+9}" y="{y}" style="text-anchor:start">{t}<tspan class="s" dx="3">{sub}</tspan></text>')

def plan():
    v = V(32, 42); D = 600; I = 580; X = S.BASE_X; Z = S.SINK_Z; c = S.COL5; e0 = S.TALL_X[0]
    title(14, 20, 1, 'Mặt bằng tủ dưới', 'nhìn từ trên xuống, bỏ mặt đá. Cánh góc và ngăn kéo sát góc vẽ mở hết để thấy tầm quay, thực tế không mở cùng lúc')
    v.poly([(-100, -100), (3430, -100), (3430, 0), (0, 0), (0, 2300), (-100, 2300)], 'w'); v.rect(c['x'], (0, c['z'][1]), 'w')
    for d in S.DRAWERS:                              # hộp ngăn kéo tầng dưới, vẽ khi mở
        if not d[0].endswith('_1'): continue
        a, b = d[2]; r = (D, D+S.RUNNER); u = (a+2, b-2); main = d[1] == 'chinh'
        v.rect(u if main else r, r if main else u, 'o'); w = (D+S.RUNNER-20, D+S.RUNNER); v.rect(u if main else w, w if main else u, 'f')
    v.poly([(0, 0), (e0, 0), (e0, I), (I, I), (I, 2300), (0, 2300)], 'l')
    for x in X[1:]: v.line((x, 0), (x, I))
    for z in Z[1:2]+Z[3:4]: v.line((0, z), (I, z))
    for a, b in zip(X[1:], X[2:]): v.rect((a+2, b-2), (I, D), 'f0')
    for a, b in ((1000, 1900), (1900, 2300)): v.rect((I, D), (a+2, b-2), 'f0')
    # góc L: hai cánh ở 155 độ, cung quay, mâm xoay, vách khay
    for h, r, a0, sg in (((1150, D), 550, 180, -1), ((D, 1000), 400, -90, 1)):
        a1 = a0+sg*S.CORNER['open']; v.arc(h, r, a0, a1); u = (math.cos(math.radians(a1)), math.sin(math.radians(a1))); n = (u[1]*20*sg, -u[0]*20*sg)
        v.poly([h, (h[0]+u[0]*r, h[1]+u[1]*r), (h[0]+u[0]*r+n[0], h[1]+u[1]*r+n[1]), (h[0]+n[0], h[1]+n[1])], 'f'); v.line(h, (h[0]+r*math.cos(math.radians(a0)), h[1]+r*math.sin(math.radians(a0))), 'd')
    m = S.CAROUSEL; (cx, cz), r = m['c'], m['r']; v.poly([(cx, cz)]+[(cx+r*math.cos(math.radians(a)), cz+r*math.sin(math.radians(a))) for a in range(90, 361, 5)], 'm'); v.arc((cx, cz), 26, 0, 360, 'l', 24)
    v.rect((S.TRAY_SLOT, S.TRAY_SLOT+18), (8, 550), 'f')
    for i in range(4): x = S.TRAY_SLOT+36+i*32; v.line((x, 60), (x, 500), 'k')
    k = S.SINK; v.rect(k['x'], k['z'], 'd'); q = S.SINK_CUT; v.rect((q['x'][0], q['x'][1]), q['z'], 'u'); v.line((k['x'][0], k['divider']), (k['x'][1], k['divider']), 'd'); h = S.HOB; v.rect(h['x'], h['z'], 'd')
    for x, z, t, u in ((415, 350, 'Mâm xoay 3/4', f'Ø{2*r}, 2 tầng'), (454, 1240, 'Chậu', ''), (314, 2110, 'Rác', ''), (1375, 300, 'Soạn', ''), (2045, 300, 'Bếp nấu', ''), (2725, 300, 'Gia vị, gạo', '')):
        v.text(x, z, t, 'b'); u and v.text(x, z, u, 't', 3.2)
    v.text(1118, 300, 'Khay, thớt', 't', 0, -90); v.text(700, 50, 'Cột', 't', .8); v.text(3190, 300, 'Tủ kho', 't')
    for x, z, t in ((1290, 1030, '3 ngăn'), (2050, 870, '3 ngăn'), (2725, 870, '2 ngăn'), (850, 1480, '2 ngăn'), (850, 2110, '1 mặt kéo')): v.text(x, z, t, 't')
    v.text(1590, 1285, f'Cánh phải 550, mở {S.CORNER["open"]}°', 't'); v.line((1560, 1225), (1560, 800), 'k'); v.text(1590, 1500, f'Cánh trái 400, mở {S.CORNER["open"]}°', 't'); v.line((1300, 1480), (740, 1270), 'k')
    a, b = q['z']; v.text(sum(q['x'])/2, b-150, 'khoét', 't'); v.text(sum(q['x'])/2, b-150, 'chữ U', 't', 3)
    for a, b in zip([0]+X, X+[3430]): v.dim((a, -100), (b, -100), -4)
    v.dim((0, -100), (3430, -100), -9.5)
    for a, b in ((0, 600), (600, 1000), (1000, 1900), (1900, 2300)): v.dim((-100, a), (-100, b), -4, True)
    v.dim((-100, 0), (-100, 2300), -9.5, True); v.dim((2950, 600), (2950, 1100), 5, True); v.dim((2950, 0), (2950, 600), 5, True)

def front(v, u0, u1, items, corner):
    v.rect((u0, u1), (0, S.KICK_H), 'l0'); v.rect((u0-(0 if v.f[0] > 0 else 0), u1), (770, 810), 's')
    for id, run, (a, b), y, side, lv, lb, use in items:
        v.rect((a+1.5, b-1.5), y, 'fr'); m = (a+b)/2; big = b-a > 500; ws = use.split(', ')
        lines = ['ba thùng', 'phân loại,', 'túi rác'] if id == 'rac_1' else [use] if big or len(use) < 17 else [', '.join(ws[:-1])+',' if len(ws) > 1 else ' '.join(use.split()[:2]), ws[-1] if len(ws) > 1 else ' '.join(use.split()[2:])]
        cy = (y[0]+y[1])/2; n = len(lines); v.text(m, cy, f'{b-a} × {y[1]-y[0]}', 'b', -1.6*n+.9)
        for i, l in enumerate(lines): v.text(m, cy, l[0].upper()+l[1:] if i == 0 else l, 't', -1.6*n+4.1+i*2.9)
    (a, b), side = corner; v.rect((a+1.5, b-1.5), S.BASE_DOOR, 'fr'); h, t = (b, a) if side == 'R' else (b, a)
    v.poly([(t, 750), (h, 400), (t, 50)], 'd', False); v.text((a+b)/2, 400, f'{b-a} × 700', 'b', -.7); v.text((a+b)/2, 400, 'cánh góc', 't', 2.5)
def elev():
    D = {d[0]: d for d in S.DRAWERS}; v = V(232, 84, 1, -1, 600, 0); y = 20
    title(232, y, 2, 'Mặt đứng nhánh bếp', 'nhìn vào tường bếp chính'); front(v, 600, 2950, [d for d in S.DRAWERS if d[1] == 'chinh'], ((600, 1150), 'R'))
    X = S.BASE_X
    for a, b in zip(X, X[1:]): v.dim((a, 0), (b, 0), 5)
    ys = [0, 50, 315, 345, 550, 750, 770, 810]
    for a, b in zip(ys, ys[1:]): v.dim((2950, a), (2950, b), 5, True, shift={750: .9, 770: -.9}.get(a, 0))
    v.dim((2950, 0), (2950, 810), 14, True)
    v = V(232, 158, -1, -1, 2300, 0); title(232, 102, 3, 'Mặt đứng nhánh chậu rửa', 'nhìn vào tường chậu, góc L nằm bên phải'); front(v, 600, 2300, [d for d in S.DRAWERS if d[1] == 'chau'], ((600, 1000), 'L'))
    for a, b in ((2300, 1900), (1900, 1000), (1000, 600)): v.dim((a, 0), (b, 0), 5)
    ys = [0, 50, 315, 345, 750, 770, 810]
    for a, b in zip(ys, ys[1:]): v.dim((600, a), (600, b), 5, True, shift={750: .9, 770: -.9}.get(a, 0))

    v.dim((600, 0), (600, 810), 14, True)

def section():
    """Mặt cắt đứng qua tủ dưới bếp nấu: w là chiều sâu từ tường, y là cao độ."""
    title(135, 116, 4, 'Mặt cắt tủ ngăn kéo', 'qua tủ bếp nấu, tỷ lệ 1:15'); v = V(143, 181, 1, -1, 0, 0, 15); g = S.GOLA_C; L = S.GOLA_L; I = 580
    v.rect((-50, 0), (0, 880), 'w'); v.line((-50, 0), (680, 0)); v.poly([(0, 810), (600, 810), (600, 770), (580, 770), (580, 790), (0, 790)], 's')
    c0, c1 = S.Y_LOW[1]-g[0], S.Y_UP[0]+g[1]                        # nẹp chữ C
    v.poly([(8, 50), (I, 50), (I, c0), (I-26, c0), (I-26, c1), (I, c1), (I, L), (I-26, L), (I-26, 789), (8, 789)]); v.rect((0, 8), (50, 789)); v.rect((8, I), (50, 68)); v.rect((562, I), (0, 50), 'f')
    v.poly([(I-1, c0), (I-25, c0), (I-25, c1), (I-1, c1)], 'g', False); v.poly([(I-1, L), (I-25, L), (I-25, 789)], 'g', False)
    for id in ('bep_1', 'bep_2', 'bep_3'):
        d = next(q for q in S.DRAWERS if q[0] == id); _, y, (w0, w1), h = base.inner(id); b = y-base.FLOOR+base.UNDER
        v.rect((w0-base.WALL, w1), (b, b+h), 'o0'); v.rect((I, 600), (d[3][0]+1.5, d[3][1]-1.5), 'f'); v.line((I-S.RUNNER, b-5), (I-10, b-5), 'g')
    v.line((30, S.HOB_SHIELD), (550, S.HOB_SHIELD), 'g'); h = S.HOB; v.poly([(h['z'][0]+10, 790), (h['z'][0]+10, 720), (h['z'][1]-10, 720), (h['z'][1]-10, 790)], 'd', False)
    v.text((h['z'][0]+h['z'][1])/2, 752, 'thân bếp, sâu tới 90', 't', .9); v.dim((0, 0), (600, 0), 5); v.dim((0, 0), (0, 810), -6, True)
    for w, y, ly, t in ((598, 800, 850, 'Mặt đá dày 20, mũi đá 40'), (570, L+8, 765, f'Nẹp chữ L 24 × {789-L}'), (548, S.HOB_SHIELD, 685, 'Tấm cách nhiệt, tháo được'), (572, 640, 600, 'Hộp ngăn kéo'), (572, 352, 400, f'Nẹp chữ C 26 × {c1-c0}'), (560, 88, 215, f'Ray âm dài {S.RUNNER}'), (300, 59, 110, 'Vách và đáy thùng dày 18')):
        if y == 59: continue
        v.line((w, y), (690, ly), 'k'); a, b = v.p(700, ly); e(f'<text class="t" style="text-anchor:start" x="{a:.2f}" y="{b+.9:.2f}">{t}</text>')
    a, b = v.p(700, 60); e(f'<text class="t" style="text-anchor:start" x="{a:.2f}" y="{b:.2f}">Vách thùng dày 18, cao 739,<tspan x="{a:.2f}" dy="3.2">khoét mép trước cho nẹp</tspan></text>'); v.line((520, 56), (690, 60), 'k')

def table():
    x, y = 14, 196; title(x, y, 5, 'Bảng ngăn kéo', 'cao lọt lòng: chiều cao tối đa của đồ đựng'); y += 6
    cols = ((0, 'Vị trí', 's'), (66, 'Mặt (rộng × cao)', 'm'), (96, 'Thành hộp', 'm'), (120, 'Cao lọt lòng', 'm'), (134, 'Để đồ gì', 's'))
    for c, t, a in cols: e(f'<text class="b" style="text-anchor:{"start" if a == "s" else "middle"}" x="{x+c}" y="{y}">{t}</text>')
    e(f'<path class="l" d="M{x} {y+1.6}h206"/>'); y += 6
    pos = {'soan': 'Tủ soạn, cạnh góc L', 'bep': 'Tủ dưới bếp nấu', 'giavi': 'Tủ gia vị, cạnh tủ kho', 'chau': 'Tủ dưới chậu rửa', 'rac': 'Tủ rác, cuối nhánh chậu'}; last = None
    for id, run, (a, b), f, side, lv, lb, use in S.DRAWERS:
        k = id.split('_')[0]; t = {3: 'trên', 2: 'giữa' if k in ('soan', 'bep') else 'trên', 1: 'dưới'}[lv] if k != 'rac' else 'một mặt kéo'
        if last and last != k: e(f'<path class="k" d="M{x} {y-4}h206"/>')
        last = k; cells = (f'{pos[k]}: {t}', f'{b-a} × {f[1]-f[0]}', f'{S.BOX_SIDE[side]}', f'{net(id)}', use[0].upper()+use[1:])
        for (c, _, al), q in zip(cols, cells): e(f'<text class="r" style="text-anchor:{"start" if al == "s" else "middle"}" x="{x+c}" y="{y}">{q}</text>')
        y += 5.4
    e(f'<path class="k" d="M{x} {y-4}h206"/><text class="r" style="text-anchor:start" x="{x}" y="{y}">Tủ góc L: hai cánh</text><text class="r" style="text-anchor:middle" x="{x+66}" y="{y}">550 + 400, cao 700</text><text class="r" style="text-anchor:start" x="{x+134}" y="{y}">Nồi lớn trên mâm xoay, khay và thớt dựng</text>')
    e(f'<text class="r" style="text-anchor:start" x="{x}" y="{y+8}"><tspan font-weight="600">Kích thước mặt là kích thước ô, đã tính cả khe hở.</tspan> Khi cắt trừ 3 mm mỗi chiều: ô 450 × 200 cắt 447 × 197.</text>')

def notes():
    x, y = 232, 178; title(x, y, 6, 'Ghi chú cho thợ'); y += 7
    c = S.SINK_CUT
    N = [('Bản lề cánh góc', 'loại góc rộng 155°, cánh 550 dùng 3 cái, cánh 400 dùng 2 cái, có giảm chấn. Bản lề 110° thông thường không dùng được: hai cánh còn chắn lối và va nhau. Mở hẳn một cánh rồi mới mở cánh kia.'),
         ('Góc L không có trụ', 'đáy và nóc tủ góc làm liền tấm chữ L. Chân chỉnh ngay dưới góc trong chỉ đỡ đáy tủ và mâm xoay. Dưới mặt đá cần thêm khung sắt chữ L bắt vào hai tường và hai vách tủ bên. Khe giữa hai cánh 3 mm.'),
         ('Ray', f'ray âm mở hết, dài {S.RUNNER}, giảm chấn. Hai ngăn 900 đựng chảo và nồi dùng loại chịu tải 70 kg, còn lại 40 kg.'),
         ('Tay nắm', 'khe 30 có nẹp chữ C để kéo ngăn dưới và ngăn ngay trên nó. Khe dưới mặt đá có nẹp chữ L để kéo ngăn trên cùng, tủ rác và hai cánh góc. Khe này theo bản vẽ là 20, hơi chật: nên thử mẫu trước, hoặc giảm chiều dày mũi đá từ 40 còn 30 để khe thành 30.'),
         ('Bếp gas', f'tấm cách nhiệt tháo được ở cao độ {S.HOB_SHIELD}. Van gas để chỗ với tới được (đề xuất: ngăn khay sau cánh góc phải); ống mềm không đi qua chỗ ngăn kéo chạy. Nếu dùng bình gas thì chốt chỗ đặt bình trước khi đóng tủ: phương án này không còn tủ nào chứa vừa bình 12 kg.'),
         ('Dưới chậu', f'xi phông loại dẹt, ống chạy ngang sát tường; ngăn trên khoét chữ U rộng {c["z"][1]-c["z"][0]}, tới cách tường {c["x"][1]}, chỉnh theo xi phông thật. Chốt vị trí van nước và ống thải trước khi ốp tường. Dưới chậu không còn chỗ cho máy lọc nước cỡ thường: nếu lắp máy lọc thì chọn máy mỏng hoặc bớt một ngăn.'),
         ('Vật liệu (đề xuất)', 'mặt cánh vân gỗ sồi sáng, thùng trắng dày 18, cốt chống ẩm; tủ chậu và tủ rác nên dùng cốt chịu nước.'),
         ('Đo lại tại chỗ', 'chiều dài tường bếp (bản vẽ bếp cần 4230, mặt bằng nhà chỉ có 4200; phần thiếu trừ vào tủ kho, tủ dưới giữ nguyên), cột trong tủ góc (vẽ 200 × 100), mã chậu, mã bếp, bộ mâm xoay Ø820, bộ thùng rác 20 + 10 + 10 lít cho tủ 400.')]
    e(f'<foreignObject x="{x}" y="{y-3}" width="176" height="106"><div xmlns="http://www.w3.org/1999/xhtml" class="notes">'+''.join(f'<p><b>{a}:</b> {b}</p>' for a, b in N)+'</div></foreignObject>')

CSS = '''@page{size:420mm 297mm;margin:0}html,body{margin:0;background:#fff}svg{display:block;width:420mm;height:297mm;font-family:"Helvetica Neue",Arial,sans-serif;fill:#22201c}
path,circle{fill:none;stroke:#22201c;stroke-width:.25;stroke-linejoin:round}.l{stroke-width:.35}.l0,.f0{stroke-width:.2}.w{fill:#cfcac1;stroke-width:.35}.s{fill:#eceae6}.f,.f0{fill:#dcc6a6}.fr{fill:#f1e5d2;stroke-width:.35}.o{fill:#faf6ef;stroke:#8d8371;stroke-dasharray:1.6 1}.m{fill:#f1e5d2}.o0{stroke:#8d8371;fill:#faf6ef}.g{stroke-width:.55;stroke:#7a5a30}.u{stroke:#7a5a30;stroke-width:.3;stroke-dasharray:.7 .7}.d{stroke:#6d675c;stroke-width:.2;stroke-dasharray:1.4 .9}.k{stroke:#6d675c;stroke-width:.18}
text{font-size:2.55px;text-anchor:middle;stroke:none}.b{font-weight:600;font-size:2.8px}.h{font-weight:700;font-size:4.2px}.n{font-size:2.5px}.r{font-size:3px}tspan.s{font-weight:400;font-size:2.9px;fill:#5d574c}
.notes{font:3px/1.42 "Helvetica Neue",Arial,sans-serif;color:#22201c}.notes p{margin:0 0 1.7px}'''
if __name__ == '__main__':
    e('<path d="M7 7H413V290H7Z" class="l"/>'); plan(); elev(); section(); table(); notes()
    e('<text class="r" style="text-anchor:end" x="408" y="286">Tủ bếp dưới, phương án 2. Tỷ lệ 1:20 khi in khổ A3 (mặt cắt 1:15). Kích thước mm. Bản đề xuất, đo lại tại chỗ trước khi sản xuất.</text>')
    open(sys.argv[1], 'w').write(f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Tủ bếp dưới phương án 2</title><style>{CSS}</style><svg viewBox="0 0 420 297" xmlns="http://www.w3.org/2000/svg">{"".join(out)}</svg></html>')
