"""Đồ trang trí nhỏ (không thuộc bản vẽ). Model Poly Haven CC0 + vài món tự dựng."""
import bpy, os, math
from mathutils import Matrix, Vector
import core
from core import P, lathe, cyl, tube, box, set_collection

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models')

def place(model, at, rot=0, h=None, scale=1.0, tilt=None, only=None, name=None):
    """Nhập glTF, gộp, đặt đáy tại `at` (mm); h = chiều cao mong muốn (mm)."""
    path = os.path.join(MODELS, model, model + '.gltf')
    if not os.path.exists(path): return None
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH' and (not only or any(k in o.name for k in only))]
    bpy.context.view_layer.update()
    R = tilt or Matrix()
    pts = [R @ o.matrix_world @ v.co for o in ms for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    if h: scale = h * core.MM / (hi.z - lo.z)
    M = Matrix.Translation(P(*at)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))) @ R
    for i, o in enumerate(ms):
        w = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(M @ w); o.matrix_world = Matrix()
        o.name = f'DECOR_{name or model}_{i}'; o['group'] = 'decor'; o['bake'] = 'none'
        for c in list(o.users_collection): c.objects.unlink(o)
        core.COLL.objects.link(o)
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    return ms

SPOON_UP = Matrix.Rotation(math.radians(-90), 4, 'X')   # dựng đứng, đầu muỗng lên trên
DK = dict(bake='none', extras={'group': 'decor'})

def bowl(n, c, r, h, role='ceramic'):
    lathe(f'DECOR_{n}', c, [(0, 0), (r*.42, 0), (r*.46, 4), (r*.8, h*.45), (r, h), (r-4, h), (r*.77, h*.47), (r*.4, 9), (0, 8)], role, **DK)

def jar(n, c, r, h, role, lid):
    lathe(f'DECOR_{n}', c, [(0, 0), (r-3, 0), (r, 4), (r, h-6), (r-4, h), (0, h)], role, seg=32, **DK)
    cyl(f'DECOR_{n}_nap', (c[0], c[1]+h, c[2]), r-1, 14, lid, seg=32, bevel=1.5, **DK)

def pot(c, r=105, h=105):
    x, y, z = c
    lathe('DECOR_noi', c, [(0, 0), (r-10, 0), (r, 10), (r, h), (r+4, h+2), (r+2, h+7), (r*.75, h+20), (r*.3, h+27), (0, h+28)], 'ceramic', **DK)
    lathe('DECOR_noi_num', (x, y+h+27, z), [(0, 0), (8, 0), (8, 8), (17, 13), (17, 19), (0, 22)], 'brass', seg=32, **DK)
    for s in (-1, 1):
        tube(f'DECOR_noi_quai{s}', [(x+s*(r-4), y+h-22, z-30), (x+s*(r+20), y+h-20, z-26), (x+s*(r+26), y+h-20, z), (x+s*(r+20), y+h-20, z+26), (x+s*(r-4), y+h-22, z+30)], 6, 'ceramic', seg=12, **DK)

def build_all():
    set_collection('TrangTri')
    # mặt bếp
    place('wooden_cutting_board', (1260, 811, 44), 0, tilt=Matrix.Rotation(math.radians(83), 4, 'X'))
    place('ceramic_vase_02', (1010, 810.5, 150), 20, h=210)
    lathe('DECOR_ong_thia', (1500, 810.5, 120), [(0, 0), (48, 0), (52, 5), (52, 150), (47, 150), (47, 8), (0, 8)], 'ceramic', **DK)
    for i, (dx, dz, t, r) in enumerate(((-12, 6, 9, 20), (14, -8, -8, 140), (4, 16, 12, 250))):
        place('wooden_spoon', (1500+dx, 822, 120+dz), r, h=285, tilt=Matrix.Rotation(math.radians(t), 4, 'Y') @ SPOON_UP, name=f'thia{i}')
    pot((1894, 868, 176))
    bowl('to_chanh', (2720, 810.5, 280), 140, 78)
    for i, (dx, dy, dz, r) in enumerate(((-42, 24, -30, 10), (45, 24, -20, 80), (0, 24, 48, 160), (4, 66, 2, 220))):
        place('lemon', (2720+dx, 810+dy, 280+dz), r, h=62, name=f'chanh{i}')
    # đầu nhánh chậu rửa + tường lửng
    place('potted_plant_04', (-46, 1200.5, 2120), 30, h=170)
    place('ceramic_vase_04', (-48, 1200.5, 1960), 100, h=185)
    # kệ hở 2 ô
    o = 1519
    for i in range(4): bowl(f'bat{i}', (150, o+i*17, 250), 78, 44)
    lathe('DECOR_dia', (420, o, 250), [(0, 0), (70, 0), (120, 14), (120, 17), (70, 4), (0, 4)], 'ceramic', **DK)
    for i in range(1, 6): lathe(f'DECOR_dia{i}', (420, o+i*7, 250), [(0, 0), (70, 0), (120, 14), (120, 17), (70, 4), (0, 4)], 'ceramic', **DK)
    o2 = 1860
    place('ceramic_vase_01', (130, o2, 230), 0, h=235); jar('hu1', (290, o2, 250), 48, 110, 'ceramic', 'oak'); jar('hu2', (400, o2, 235), 48, 150, 'ceramic', 'oak'); jar('hu3', (505, o2, 255), 42, 90, 'ceramic', 'oak')
    # kệ 750: ô trên cây + bình, ô giữa giỏ, ô dưới bình lớn
    s = [50, 530, 1010]
    place('potted_plant_02', (4430, s[2]+.5, 380), 30, h=360); place('ceramic_vase_04', (4760, s[2]+.5, 380), 200, h=260); place('ceramic_vase_03', (4870, s[2]+.5, 300), 15, h=200)
    place('wicker_basket_02', (4470, s[1]+.5, 370), 200, h=290); place('ceramic_vase_02', (4790, s[1]+.5, 380), 0, h=300)
    place('ceramic_vase_01', (4420, s[0]+.5, 360), 0, h=340)
    for i in range(3): box(f'DECOR_sach{i}', (4600+i*4, 4860-i*9), (s[0]+i*32, s[0]+i*32+30), (240+i*6, 470-i*5), ('ceramic', 'gola', 'white_matte')[i], 2, **DK)
    # tủ kho sau kính sọc
    for r, h in enumerate((458, 818, 1178, 1518)):
        for j in range(3): jar(f'kho{r}{j}', (3060+j*130, h, 330), 48, 130+((r*2+j*3) % 4)*22, ('ceramic', 'glass_clear', 'ceramic', 'brass')[(r+j) % 3], 'oak')
