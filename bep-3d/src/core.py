"""Hàm dựng hình dùng chung. Mọi toạ độ là mm theo hệ trục trong spec.py (X phải, Y lên, Z ra phòng)."""
import bpy, bmesh, math, random, zlib
from mathutils import Vector, Matrix

MM = 0.001
TEX_M = {'marble': 1.9, 'floor': 1.6}   # kích thước thật của 1 ô texture (m), mặc định 1.0
_mats = {}             # role -> bpy material (materials.py điền vào)
_pivots = {}           # tên -> (empty, toạ độ mm)
COLL = None

def P(x, y, z):
    """spec mm -> toạ độ Blender (m)."""
    return Vector((x * MM, -z * MM, y * MM))

def set_collection(name):
    global COLL
    COLL = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if COLL.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(COLL)
    return COLL

def mat(role):
    if role not in _mats:
        m = bpy.data.materials.new(role); m.use_nodes = True
        _mats[role] = m
    return _mats[role]

def _rng(name):
    return random.Random(zlib.crc32(name.encode()))

def project_uv(me, grain='y', seed=None, scale=1.0):
    """UV chiếu hộp theo mét thật; trục U chạy theo vân gỗ `grain` (x|y|z của spec)."""
    uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    r = _rng(seed) if seed else None
    ou, ov = (r.random(), r.random()) if r else (0, 0)
    g = {'x': 0, 'y': 2, 'z': 1}[grain]            # chỉ số trục Blender
    for p in me.polygons:
        n = max(range(3), key=lambda i: abs(p.normal[i]))
        axes = [i for i in range(3) if i != n]
        u, v = (g, [a for a in axes if a != g][0]) if g in axes else axes
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (c[u] / scale + ou, c[v] / scale + ov)

def add_mesh(name, bm, role, parent=None, grain='y', smooth=False, bake='closed', seed=True, extras=None, auto_angle=None):
    """Đưa bmesh (toạ độ Blender, mét, tuyệt đối) vào scene. parent = tên pivot."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    project_uv(me, grain, seed if isinstance(seed, str) else name if seed else None, TEX_M.get(role, 1.0))
    if smooth or auto_angle:
        me.shade_smooth()
        if auto_angle: me.set_sharp_from_angle(angle=math.radians(auto_angle))
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat(role))
    COLL.objects.link(ob)
    if parent:
        emp, org = _pivots[parent]
        me.transform(Matrix.Translation(-P(*org)))
        ob.parent = emp
    ob['bake'] = bake      # 'closed' | 'open' (nướng sáng khi mở cánh) | 'none'
    for k, v in (extras or {}).items(): ob[k] = v
    return ob

def box(name, x, y, z, role, bevel=1.0, grain='y', parent=None, bake='closed', seg=1, seed=True, extras=None):
    """Khối hộp x=(x0,x1), y=(y0,y1), z=(z0,z1) mm; vát cạnh `bevel` mm."""
    bm = bmesh.new()
    a, b = P(min(x), min(y), max(z)), P(max(x), max(y), min(z))
    vs = [bm.verts.new((X, Y, Z)) for X in (a.x, b.x) for Y in (a.y, b.y) for Z in (a.z, b.z)]
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([vs[i] for i in f])
    m = min(b.x-a.x, b.y-a.y, b.z-a.z)
    bv = min(bevel * MM, m * 0.45)
    if bv > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bv, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return add_mesh(name, bm, role, parent, grain, bake=bake, seed=seed, extras=extras, auto_angle=(40 if seg > 1 else None))

def prism(name, poly, axis, lo, hi, role, bevel=0, holes=(), **kw):
    """Đùn đa giác. axis='y': poly là [(x,z)], 'z': [(x,y)], 'x': [(z,y)]. holes: danh sách đa giác lỗ."""
    to = {'y': lambda p, t: P(p[0], t, p[1]), 'z': lambda p, t: P(p[0], p[1], t), 'x': lambda p, t: P(t, p[1], p[0])}[axis]
    bm = bmesh.new()
    edges = []
    for ring in (poly, *holes):
        vs = [bm.verts.new(to(p, lo)) for p in ring]
        edges += [bm.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:]) if not holes else None
    r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    d = to(poly[0], hi) - to(poly[0], lo)
    bmesh.ops.translate(bm, vec=d, verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
    if bevel:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35)]
        bmesh.ops.bevel(bm, geom=es, offset=bevel*MM, segments=1, affect='EDGES', clamp_overlap=True)
    kw.setdefault('auto_angle', 35)
    return add_mesh(name, bm, role, **kw)

def cyl(name, c, r, h, role, axis='y', r2=None, seg=40, bevel=0, **kw):
    """Trụ/côn: tâm đáy c (mm), cao h theo +axis."""
    rot = {'y': Matrix(), 'x': Matrix.Rotation(math.pi/2, 4, 'Y'), 'z': Matrix.Rotation(math.pi/2, 4, 'X')}[axis]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r*MM, radius2=(r if r2 is None else r2)*MM, depth=h*MM,
                          matrix=Matrix.Translation(P(*c)) @ rot @ Matrix.Translation((0, 0, h*MM/2)))
    if bevel:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35)]
        bmesh.ops.bevel(bm, geom=es, offset=bevel*MM, segments=2, affect='EDGES', clamp_overlap=True)
    kw.setdefault('auto_angle', 35)
    return add_mesh(name, bm, role, **kw)

def lathe(name, c, profile, role, seg=48, **kw):
    """Tròn xoay quanh trục đứng qua c; profile = [(bán kính, cao)] mm tính từ c."""
    bm = bmesh.new(); o = P(*c)
    rings = []
    for r, h in profile:
        if r <= 1e-6: rings.append([bm.verts.new(o + Vector((0, 0, h*MM)))]); continue
        rings.append([bm.verts.new(o + Vector((r*MM*math.cos(2*math.pi*i/seg), r*MM*math.sin(2*math.pi*i/seg), h*MM))) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i+1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2: bm.faces.new(q)
    kw.setdefault('auto_angle', 40)
    return add_mesh(name, bm, role, **kw)

def tube(name, pts, r, role, seg=16, closed=False, **kw):
    """Ống tròn bán kính r theo đường gấp khúc pts (mm)."""
    bm = bmesh.new(); ps = [P(*p) for p in pts]; n = len(ps); rings = []
    up = None
    for i, p in enumerate(ps):
        a = ps[(i-1) % n] if (closed or i) else p; b = ps[(i+1) % n] if (closed or i < n-1) else p
        t = (b - a).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up)
        rings.append([bm.verts.new(p + (up*math.cos(2*math.pi*k/seg) + s*math.sin(2*math.pi*k/seg)) * r*MM) for k in range(seg)])
    for i in range(n if closed else n-1):
        A, B = rings[i], rings[(i+1) % n]
        for k in range(seg): bm.faces.new((A[k], A[(k+1) % seg], B[(k+1) % seg], B[k]))
    if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    kw.setdefault('auto_angle', 50)
    return add_mesh(name, bm, role, **kw)

def arc(cx, cy, r, a0, a1, n=12):
    """Các điểm (u,v) trên cung tròn, góc tính bằng độ."""
    return [(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

def rrect(x0, x1, y0, y1, r, n=6):
    """Đa giác chữ nhật bo góc."""
    return (arc(x1-r, y0+r, r, -90, 0, n) + arc(x1-r, y1-r, r, 0, 90, n) + arc(x0+r, y1-r, r, 90, 180, n) + arc(x0+r, y0+r, r, 180, 270, n))

def pivot(name, at, kind, **extras):
    """Nút xoay/trượt để mở cánh. Quy ước extras (xuất sang GLB cho trình xem 3D):
       kind='door'  : axis='y', open=<độ, + là ngược chiều kim đồng hồ nhìn từ trên xuống>
       kind='drawer': dx,dy,dz (mm) theo hệ trục spec
       label, use   : tên tiếng Việt và công dụng hiển thị
       all          : phần mở (0..1) khi bấm "Mở tất cả"; level: tầng ngăn kéo (1 dưới)
       corner='R'|'L'|'M', near='R'|'L': cánh góc phải/trái, mâm xoay; ngăn kéo nằm cạnh cánh góc nào."""
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.05
    COLL.objects.link(e); e.location = P(*at)
    e['kind'] = kind
    for k, v in extras.items(): e[k] = v
    _pivots[name] = (e, at)
    return e

def pose(name, f):
    """Mở một cánh / ngăn kéo tới tỷ lệ f (0..1)."""
    e, at = _pivots[name]
    if e['kind'] == 'door': e.rotation_euler[2] = math.radians(e['open'] * f)
    else: e.location = P(at[0] + e.get('dx', 0)*f, at[1] + e.get('dy', 0)*f, at[2] + e.get('dz', 0)*f)

def open_all(f=1.0, only=None):
    """Mở (f=1) / đóng (f=0). Mỗi nút dừng ở tỷ lệ 'all' của nó: ngăn kéo so le, cánh góc 90 độ.
    only = {tên: tỷ lệ}: chỉ mở các nút này, còn lại đóng."""
    for n, (e, at) in _pivots.items(): pose(n, only.get(n, 0) if only is not None else f*e.get('all', 1))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _pivots.clear()

def use_gpu(scene):
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'GPU'
    scene.cycles.use_denoising = True; scene.cycles.denoiser = 'OPENIMAGEDENOISE'
