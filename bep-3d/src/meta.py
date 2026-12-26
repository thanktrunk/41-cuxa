"""Dữ liệu kèm theo cho trình xem 3D: góc nhìn, đường kích thước, phối màu."""
import json, math
import spec as S
from cams import VIEWS

SCHEMES = [
    dict(id='trang-go', label='Trên trắng, dưới gỗ', desc='Tủ trên trắng mờ, tủ dưới và tủ kho gỗ sồi sáng', fronts=dict(upper='white_matte', base='oak', tall='oak'), splash='#CDC3B3', swatches=['#F4F3EF', '#D2B793', '#CDC3B3']),
    dict(id='go', label='Gỗ chủ đạo', desc='Toàn bộ cánh tủ gỗ sồi sáng, kính ốp trắng sữa', fronts=dict(upper='oak', base='oak', tall='oak'), splash='#E9E6DF', swatches=['#D2B793', '#D2B793', '#E9E6DF']),
    dict(id='trang', label='Trắng chủ đạo', desc='Cánh tủ trắng mờ, gỗ ở tủ kho và kệ hở', fronts=dict(upper='white_matte', base='white_matte', tall='oak'), splash='#CFCBC1', swatches=['#F4F3EF', '#F4F3EF', '#D2B793']),
]

def dims():
    D = []
    def d(a, b, g, t=None):
        L = round(math.dist(a, b)); D.append(dict(a=[v/1000 for v in a], b=[v/1000 for v in b], text=t or str(L), group=g))
    # mặt đứng chính: chuỗi ngang phía trên, chuỗi đứng hai bên
    def chain(pts, g):
        for a, b in zip(pts, pts[1:]): d(a, b, g)
    zf = 620; fronts = (S.Y_LOW[0], S.Y_LOW[1], S.Y_UP[0], S.Y_TOP[0], S.Y_TOP[1])      # chia mặt ngăn kéo tủ dưới
    chain([(x, 2960, zf) for x in (0, 600, 700, 1600, 2500, 2950, 3430, 4230)], 'front'); chain([(x, 3090, zf) for x in (0, 2950, 4230)], 'front'); d((0, 3220, zf), (4230, 3220, zf), 'front')
    chain([(-160, y, zf) for y in (0, 50, 750, 810, 1500, 2200, 2800, 2850)], 'front'); d((-420, 0, zf), (-420, 2850, zf), 'front')
    chain([(5060, y, zf) for y in (0, 1500, 1850, 2200, 2850)], 'front'); chain([(x, -130, zf) for x in S.BASE_X], 'front'); chain([(-290, y, zf) for y in fronts], 'front'); d((4230, -130, zf), (4980, -130, zf), 'front')
    # nhánh chậu rửa (nhìn về -X)
    xs = 620
    chain([(xs, -130, z) for z in (0, 600, 1000, 1900, 2300)], 'side'); chain([(xs, 2960, z) for z in (0, 600, 1400, 2300)], 'side')
    chain([(xs, y, 2430) for y in (0, 50, 750, 810, 1200)], 'side'); chain([(xs, y, 2560) for y in (S.Y_LOW[0], S.Y_LOW[1], S.Y_UP[0], S.Y_UP[1])], 'side'); chain([(xs, y, -130) for y in (0, 810, 1500, 2200, 2850)], 'side')
    # mặt bằng
    yp = 830
    chain([(x, yp, -260) for x in (0, *S.BASE_X, 3430, 4230)], 'plan'); chain([(-260, yp, z) for z in (0, 600, 1000, 1900, 2300, 3300)], 'plan'); d((-520, yp, 0), (-520, yp, 3300), 'plan')
    return D

def write(path, rng):
    cams = []
    for k, v in VIEWS.items():
        w, h = v['size']; fov = math.degrees(2*math.atan(18*h/w/v['lens']))
        cams.append(dict(id=k, label=v['label'], **({'mo': v['mo']} if 'mo' in v else {}), pos=[c/1000 for c in v['pos']], target=[c/1000 for c in v['look']], fov=round(fov, 2)))
    cams.append(dict(id='mat-bang', label='Mặt bằng', pos=[1.9, 14, 1.66], target=[1.9, 0, 1.65], fov=17))
    json.dump(dict(lightmapRange=rng, cameras=cams, dims=dims(), schemes=SCHEMES), open(path, 'w'), ensure_ascii=False, indent=1)
