"""Sinh SVG từng tầng + floor-plan.html từ plan.py.   python3 floor-plan/build.py"""
import math, os
import plan as P
HERE = os.path.dirname(os.path.abspath(__file__))
CSS = """
.fp text{font-family:"Helvetica Neue",Arial,sans-serif;fill:#22303a;text-anchor:middle}
.fp .wall,.fp .col{fill:#26323a}.fp .new{fill:#c4532d}.fp .low{fill:#a9b2b5;stroke:#26323a;stroke-width:12}
.fp .ln{fill:none;stroke:#26323a;stroke-width:14}.fp .thin{fill:none;stroke:#5d6b72;stroke-width:9}
.fp .f{fill:#fff;stroke:#5d6b72;stroke-width:12}.fp .soft{fill:#dfe6e4;stroke:#5d6b72;stroke-width:12}.fp .stone{fill:#eceae4;stroke:#5d6b72;stroke-width:14}
.fp .win{fill:#d3e8ef;stroke:#26323a;stroke-width:12}.fp .glass{fill:none;stroke:#4a93ab;stroke-width:24}
.fp .dash{fill:none;stroke:#5d6b72;stroke-width:12;stroke-dasharray:80 50}
.fp .dim line{stroke:#7b878d;stroke-width:8}.fp .dim .tk{stroke:#26323a;stroke-width:18}.fp .dim text{fill:#44525a}
.fp .axis line{stroke:#a07a4a;stroke-width:8;stroke-dasharray:220 60 40 60}.fp .axis circle{fill:#fff;stroke:#a07a4a;stroke-width:16}
.fp .name{font-weight:700}.fp .halo{paint-order:stroke;stroke:#fff;stroke-opacity:.75;stroke-width:50;stroke-linejoin:round}
.fp .mark circle{fill:#c4532d}.fp .mark text{fill:#fff;font-weight:700}
.fp .hit{fill:transparent}.fp .hit.on{fill:#c4532d;fill-opacity:.13;stroke:#c4532d;stroke-width:30}
"""
vn = lambda v: f'{v:.1f}'.replace('.', ',')
def R(c, r, extra=''): return f'<rect class="{c}" x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" {extra}/>'
def T(x, y, s, t, c='', extra=''): return f'<text class="{c}" x="{x:g}" y="{y:g}" font-size="{s}" {extra}>{t}</text>'
def LN(a, b, c, d, k='thin'): return f'<line class="{k}" x1="{a:g}" y1="{b:g}" x2="{c:g}" y2="{d:g}"/>'
def poly(pts, c): return f'<polygon class="{c}" points="{" ".join(f"{x},{y}" for x, y in pts)}"/>'

def patterns(i):
    return f'''<defs>
<pattern id="{i}-wood" width="1200" height="300" patternUnits="userSpaceOnUse"><rect width="1200" height="300" fill="#f1e4cf"/><path d="M0 0H1200M0 150H1200M300 0V150M900 150V300" stroke="#dfcba9" stroke-width="8"/></pattern>
<pattern id="{i}-tile" width="400" height="400" patternUnits="userSpaceOnUse"><rect width="400" height="400" fill="#e6e8e4"/><path d="M0 0H400M0 0V400" stroke="#cdd2cc" stroke-width="10"/></pattern>
<pattern id="{i}-wet" width="200" height="200" patternUnits="userSpaceOnUse"><rect width="200" height="200" fill="#d9e8ea"/><path d="M0 0H200M0 0V200" stroke="#bdd3d7" stroke-width="8"/></pattern>
<pattern id="{i}-plain" width="400" height="400" patternUnits="userSpaceOnUse"><rect width="400" height="400" fill="#eeece7"/></pattern>
<pattern id="{i}-void" width="400" height="400" patternUnits="userSpaceOnUse"><rect width="400" height="400" fill="#fff"/></pattern>
<pattern id="{i}-tole" width="200" height="200" patternUnits="userSpaceOnUse"><rect width="200" height="200" fill="#e9edee"/><path d="M0 0H200" stroke="#c3cccf" stroke-width="14"/></pattern>
<pattern id="{i}-glass" width="1040" height="875" patternUnits="userSpaceOnUse" x="-400"><rect width="1040" height="875" fill="#e2f0f4"/><path d="M0 0H1040M0 0V875" stroke="#93b6c1" stroke-width="22"/></pattern>
<pattern id="{i}-sky" width="160" height="160" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="160" height="160" fill="#cfe6ee" fill-opacity=".55"/><path d="M0 0V160" stroke="#8fbccb" stroke-width="10"/></pattern>
</defs>'''

def furn(i, f):
    k, *a = f
    if k in ('box', 'fridge', 'washer', 'hob', 'sink2', 'bed', 'sofa', 'wardrobe', 'wardrobe_x', 'skylight'):
        x0, y0, x1, y1 = a; w, h = x1-x0, y1-y0; cx, cy = (x0+x1)/2, (y0+y1)/2
    if k == 'box': return R('f', a)
    if k == 'poly': return poly(a[0], 'f')
    if k == 'counter': return poly(a[0], 'stone')
    if k == 'chair': return R('soft', a, 'rx="60"')
    if k == 'sofa': return R('soft', (x0, y0+305, x1, y1), 'rx="60"')+R('f', (x0+104, y0, x1-96, y1-105), 'rx="60"')+LN(cx, y0, cx, y1-105)
    if k == 'bed':
        return R('soft', a, 'rx="50"')+R('f', (x0+90, y1-470, cx-40, y1-90), 'rx="70"')+R('f', (cx+40, y1-470, x1-90, y1-90), 'rx="70"')+R('f', (x0, y0, x1, y1-650), 'rx="50"')+LN(x0, y0+260, x1, y0+260)
    if k == 'wardrobe': return R('f', a)+''.join(LN(x0+60, y, x1-60, y) for y in range(y0+100, y1, 130))+LN(cx, y0, cx, y1)
    if k == 'wardrobe_x': return R('f', a)+''.join(LN(x, y0+60, x, y1-60) for x in range(x0+100, x1, 130))+LN(x0, cy, x1, cy)
    if k == 'fridge': return R('f', a, 'rx="30"')+LN(x0, y0+90, x1, y0+90)+T(cx, cy+90, 110, 'Tủ lạnh')
    if k == 'washer': return R('f', a, 'rx="40"')+f'<circle class="thin" cx="{cx}" cy="{cy}" r="280"/>'+T(cx, cy+35, 105, 'Máy giặt')
    if k == 'hob': return R('f', a, 'rx="20"')+''.join(f'<circle class="ln" cx="{x}" cy="{y}" r="72"/>' for x in (x0+165, x1-165) for y in (y0+130, y1-130))
    if k == 'sink2': return R('f', a, 'rx="40"')+R('win', (x0+50, y0+50, x1-60, cy-20), 'rx="40"')+R('win', (x0+50, cy+20, x1-60, y1-50), 'rx="40"')
    if k == 'basin': return f'<circle class="f" cx="{a[0]}" cy="{a[1]}" r="{a[2]}"/><circle class="win" cx="{a[0]}" cy="{a[1]}" r="{a[2]-55}"/>'
    if k == 'stool': return f'<circle class="soft" cx="{a[0]}" cy="{a[1]}" r="{a[2]}"/>'
    if k == 'wc': x, y = a; return R('f', (x-190, y-170, x+190, y-10), 'rx="40"')+f'<ellipse class="f" cx="{x}" cy="{y-430}" rx="180" ry="270"/><ellipse class="win" cx="{x}" cy="{y-440}" rx="115" ry="185"/>'
    if k == 'shower': x, y = a; return f'<circle class="thin" cx="{x}" cy="{y}" r="110"/><circle class="thin" cx="{x}" cy="{y}" r="35"/>'
    if k == 'glass': return LN(*a, 'glass')
    if k == 'curtain':
        x0, y, x1 = a; n = 12; s = (x1-x0)/n
        return f'<polyline class="thin" points="{" ".join(f"{x0+j*s:.0f},{y+(35 if j%2 else -35)}" for j in range(n+1))}"/>'
    if k == 'plant':
        x, y, r = a; o = ''
        for j in range(9):
            t = j*40; o += f'<ellipse cx="{x+r*.55}" cy="{y}" rx="{r*.5}" ry="{r*.16}" transform="rotate({t} {x} {y})" fill="#8fb58a" stroke="#567f58" stroke-width="8"/>'
        return o
    if k == 'skylight': return f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="url(#{i}-sky)" stroke="#4a93ab" stroke-width="12"/>'+T(cx, y0+780, 115, 'Mái lấy', 'halo')+T(cx, y0+920, 115, 'sáng', 'halo')
    raise ValueError(k)

def stair(first):
    o = [R('plainfill', (13180, 1140, 14980, 3300), 'fill="#f7f1e6"')]
    for j in range(7):
        y = 1140+230*j; o += [LN(13180, y, 13960, y), LN(14200, y, 14980, y)]
    o += [LN(13960, 1140, 13960, 3300), LN(14200, 1140, 14200, 3300), LN(13960, 2520, 13180, 3300), LN(14200, 2520, 14980, 3300), LN(13180, 3300, 14980, 3300), R('low', (14030, 1140, 14130, 2470))]
    y0, y1, xa, xb = 1270, 2910, 13570, 14590
    if not first: xa, xb = xb, xa      # lầu 1: đi xuống, từ vế phải sang vế trái
    pts = [(xa, y0), (xa, y1), (xb, y1), (xb, y0)]
    o.append(f'<polyline class="ln" points="{" ".join(f"{x},{y}" for x, y in pts)}"/><polyline class="ln" points="{xb-80},{y0+150} {xb},{y0} {xb+80},{y0+150}"/><circle cx="{xa}" cy="{y0}" r="40" fill="#26323a"/>')
    if first:
        for n, x, y in [(j+1, 13260, 1140+230*j+150) for j in range(0, 6, 2)]+[(7, 13260, 2680), (9, 14080, 3230), (11, 14900, 2960)]+[(13, 14900, 2210), (15, 14900, 1750), (17, 14900, 1290), (18, 14900, 1110)]: o.append(T(x, y, 95, n))
    o.append(T(14080, 2790, 120, 'LÊN' if first else 'XUỐNG', 'halo'))
    return ''.join(o)

def hdim(xs, y, s=125):
    o = [LN(xs[0], y, xs[-1], y, '')]; up = False
    for x in xs: o.append(f'<line class="tk" x1="{x-45}" y1="{y+45}" x2="{x+45}" y2="{y-45}"/>'); o.append(LN(x, y-90, x, y+90, ''))
    for a, b in zip(xs, xs[1:]):
        small = b-a < 330; up = small and not up
        o.append(T((a+b)/2, y+(175 if up else -45) if small else y-45, 100 if small else s, b-a))
    return ''.join(o)
def vdim(ys, x, s=125):
    o = [LN(x, ys[0], x, ys[-1], '')]
    for y in ys: o.append(f'<line class="tk" x1="{x-45}" y1="{y+45}" x2="{x+45}" y2="{y-45}"/>'); o.append(LN(x-90, y, x+90, y, ''))
    for a, b in zip(ys, ys[1:]):
        m = (a+b)/2; small = b-a < 250
        o.append(T(x+130, m+35, 95, b-a) if small else T(x-45, m, s, b-a, '', f'transform="rotate(-90 {x-45} {m:g})"'))
    return ''.join(o)

def svg(F, standalone=False):
    i = F['id']; o = []; A = o.append; fill = lambda m, r: f'<rect x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" fill="url(#{i}-{m})"/>'
    vb = (-1500, -1000, 31400, 6550)
    A(f'<svg xmlns="http://www.w3.org/2000/svg" class="fp" id="svg-{i}" viewBox="{" ".join(map(str, vb))}" role="img" aria-label="{F["title"]}, tỷ lệ 1/100">')
    if standalone: A(f'<style>{CSS}</style><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="#fff"/>')
    A(patterns(i))
    for m, r in F.get('roof', []): A(fill(m, r)+R('ln', r))
    if F.get('roof'): A(T(1675, 1830, 220, 'MÁI CHỖ ĐỂ XE', 'name halo')+T(8360, 1830, 220, 'MÁI TOLE PHÒNG KHÁCH', 'name halo'))
    for m, r in F['floor_extra']: A(fill(m, r))
    for _, _, rs, _, m, _ in F['rooms']:
        if m: o += [fill(m, r) for r in rs]
    for r in F['steps']: A(R('f', r)+T((r[0]+r[2])/2, 2300, 100, 'Bậc', '', f'transform="rotate(-90 {(r[0]+r[2])/2+30} 2300)"'))
    if i == 'lau1': A(LN(19280, 1200, 21080, 2000, 'dash')+LN(19280, 2000, 21080, 1200, 'dash'))
    A(stair(F['stair']['first']))
    A('<g class="l-furn">'+''.join(furn(i, f) for f in F['furn'])+'</g>')
    for t, r in F['dashed']: A(R('dash', r, f'><title>{t}</title></rect').replace('/>', '>'))
    A('<g class="l-wall">')
    o += [R('low', r) for r in F['low']]+[R('wall', r) for r in F['walls']]+[R('new', r) for r in F['new']]+[R('col', r) for r in F['cols']]
    for r in F['windows']:
        A(R('win', r)); v = r[3]-r[1] > r[2]-r[0]
        A(LN((r[0]+r[2])/2, r[1], (r[0]+r[2])/2, r[3]) if v else LN(r[0], (r[1]+r[3])/2, r[2], (r[1]+r[3])/2))
    for x, y, r, a, b in F['doors']:
        p = lambda t: (x+r*math.cos(math.radians(t)), y+r*math.sin(math.radians(t))); (ax, ay), (bx, by) = p(a), p(b)
        A(f'<path class="thin" d="M{ax:.0f} {ay:.0f}A{r} {r} 0 0 {1 if (b-a)%360 == 90 else 0} {bx:.0f} {by:.0f}"/>'+f'<line x1="{x}" y1="{y}" x2="{ax:.0f}" y2="{ay:.0f}" stroke="#26323a" stroke-width="40"/>')
    for x0, x1, y, h in F['folds']:      # h: phía gắn cánh xếp
        d = 230 if h == x0 else -230; A(f'<polyline class="ln" style="stroke-width:28" points="{h},{y} {h+d},{y-270} {h+2*d},{y}"/>'+LN(x0, y, x1, y, 'dash'))
    A('</g>')
    for t in F['new'][:1]: A(T(10320, 3230, 120, 'Tường xây mới', 'halo', 'style="fill:#c4532d"'))
    A('<g class="l-name">')
    for id_, n, rs, (x, y), m, s in F['rooms']:
        A(T(x, y, s, n, 'name halo')); 
        if id_ != 'tho': A(T(x, y+s*.95, round(s*.75), vn(P.area(rs))+' m²', 'halo'))
    A('</g><g class="l-hit">')
    for id_, n, rs, *_ in F['rooms']: A(f'<g data-room="{i}-{id_}">'+''.join(R('hit', r) for r in rs)+'</g>')
    A('</g><g class="axis l-axis">')
    for n, x in enumerate(P.AXES, 1): A(LN(x, -850, x, 4720, '')+f'<circle cx="{x}" cy="4900" r="180"/>'+T(x, 4970, 200, n, 'name'))
    A('</g><g class="dim l-dim">')
    for j, c in enumerate(F['top']): A(hdim(c, -420-300*j))
    for j, c in enumerate(F['bottom']): A(hdim(c, 3850+320*j))
    for j, c in enumerate(F['left']): A(vdim(c, (-950 if i == 'tret' else -750)-320*(len(F['left'])-1-j) if i == 'lau1' else -1000-300*j))
    for j, c in enumerate(F['right']): A(vdim(c, 28850+420*j))
    A('</g><g class="mark l-mark">')
    for n, x, y in F['marks']: A(f'<circle cx="{x}" cy="{y}" r="130"/>'+T(x, y+55, 160, n))
    A('</g>')
    A(T(14250, 5450, 260, F['title']+'   –   TL 1/100', 'name')); A('</svg>')
    return ''.join(o)

def html():
    btn = ''.join(f'<h2>{"Tầng trệt" if F["id"]=="tret" else "Lầu 1"}</h2><ul>'+''.join(f'<li><button type="button" data-go="{F["id"]}-{r[0]}"><span>{r[1] if r[1] == "WC" else r[1].capitalize()}</span><span>{vn(P.area(r[2]))} m²</span></button></li>' for r in F['rooms'] if r[0] != 'tho')+'</ul>' for F in P.FLOORS)
    lay = ''.join(f'<label><input type="checkbox" data-layer="{k}" checked> {n}</label>' for k, n in (('name', 'Tên phòng'), ('furn', 'Nội thất'), ('dim', 'Kích thước'), ('axis', 'Trục'), ('mark', 'Điểm cần chốt')))
    return open(os.path.join(HERE, 'template.html'), encoding='utf-8').read().replace('/*CSS*/', CSS).replace('<!--ROOMS-->', btn).replace('<!--LAYERS-->', lay).replace('<!--PLANS-->', ''.join(f'<section>{svg(F)}</section>' for F in P.FLOORS))

if __name__ == '__main__':
    for F, n in zip(P.FLOORS, ('tang-tret', 'lau-1')): open(os.path.join(HERE, n+'.svg'), 'w', encoding='utf-8').write(svg(F, True))
    open(os.path.join(HERE, 'floor-plan.html'), 'w', encoding='utf-8').write(html())
