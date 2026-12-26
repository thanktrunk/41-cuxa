"""Nướng ánh sáng Cycles vào lightmap + xuất GLB cho trình xem 3D. GLB và lightmap phải cùng một lần chạy (UV có thể khác giữa các lần).  python bake.py <out> [--size 4096] [--samples 256]"""
import sys, os, json, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, core, scene as sc, spec as S
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--size', type=int, default=4096); a.add_argument('--samples', type=int, default=256); a.add_argument('--no-bake', action='store_true'); a.add_argument('--keep-raw', action='store_true', help='giữ _raw.npy'); a.add_argument('--finish', action='store_true', help='chỉ xử lý lại _raw.npy của lần nướng trước'); a = a.parse_args()
os.makedirs(a.out, exist_ok=True); import time; t0 = time.time(); log = lambda *x: print(f'[{time.time()-t0:6.1f}s]', *x, flush=True)

def solo(obs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[0]

def outside(c):
    """Mặt quay ra ngoài phòng (không bao giờ thấy cận cảnh) -> ít texel."""
    x, z, y = c.x*1000, -c.y*1000, c.z*1000
    return not (-2400 < x < 4980 and 0 < y < (4300 if x > 4230 else S.CEIL) and 0 < z < S.ROOM_D) or (-2400 < x < -100 and z < 1300)

def slivers(me, lim=.0022):
    """Mặt vát bề rộng dưới 2,2 mm -> mặt lớn liền kề. Dải vát mỏng hơn 1 texel nên tự nướng thì luôn tối, ra vệt đứt nét."""
    co = [v.co for v in me.vertices]; at = [[] for _ in co]
    for q in me.polygons:
        for v in q.vertices: at[v].append(q.index)
    thin = {q.index for q in me.polygons if q.area < lim*max((co[x]-co[y]).length for x, y in q.edge_keys)}; host = {}
    for _ in range(4):                                          # vát nhiều đoạn: lan dần từ mặt lớn vào
        new = {}
        for f in thin - host.keys():
            near = {host.get(g, g) for v in me.polygons[f].vertices for g in at[v] if g not in thin or g in host}
            if near: new[f] = max(near, key=lambda g: me.polygons[g].area)
        host.update(new)
    return host

def unwrap(obs):
    hosts = {o.name: slivers(o.data) for o in obs}
    for o in obs:
        me = o.data; me.uv_layers.active = me.uv_layers.new(name='Lightmap'); me.uv_layers['UVMap'].active_render = True
    solo(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # đưa mọi island về cùng tỷ lệ mét, thu nhỏ mặt ngoài, dải vát chụm về một điểm
    for o in obs:
        me = o.data; uv = me.uv_layers['Lightmap'].data; M = o.matrix_world
        for f in hosts[o.name]:
            for l in me.polygons[f].loop_indices: uv[l].uv = (0, 0)
        for p in me.polygons:
            if o.name.startswith(('TUONG', 'SAN', 'TRAN', 'GIENG', 'COT')) and outside(M @ p.center + (M.to_3x3() @ p.normal)*.02):
                c = np.mean([uv[l].uv[:] for l in p.loop_indices], 0)
                for l in p.loop_indices: uv[l].uv = c + (np.array(uv[l].uv[:])-c)*.08
    pack(obs); widen(obs, hosts); pack(obs)
    for o in obs:                                               # dải vát: gập về mép mặt lớn
        me = o.data; uv = me.uv_layers['Lightmap'].data
        for f, h in hosts[o.name].items():
            H = me.polygons[h]; q = [(me.vertices[me.loops[l].vertex_index].co, uv[l].uv[:]) for l in H.loop_indices]
            for l in me.polygons[f].loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = min(q, key=lambda t: (t[0]-c).length_squared)[1]
    log('dải vát', sum(map(len, hosts.values())), 'trên', sum(len(o.data.polygons) for o in obs), 'mặt')

def pack(obs):
    solo(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='SCALED', margin=3.0/a.size, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')

def widen(obs, hosts, texels=9):
    """Mép ván chỉ rộng vài texel thì nhiễu, loang: kéo giãn chiều mỏng của mảnh dài."""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    for o in obs:
        me = o.data; lay = me.uv_layers['Lightmap'].data; uv = np.empty(len(lay)*2, np.float32); lay.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        for isl in mesh_linked_uv_islands(me):
            isl = [f for f in isl if f not in hosts[o.name]]
            if not isl: continue
            l = np.concatenate([me.polygons[i].loop_indices for i in isl]); q = uv[l]; lo = q.min(0); e = np.maximum((q.max(0)-lo)*a.size, 1e-6)
            if e.max() > 14 and e.min() < texels: uv[l] = lo + (q-lo)*np.minimum(texels/e, 5).clip(1)
        lay.foreach_set('uv', uv.ravel())

def edges(px):
    """Texel rìa bị che kín hoặc nằm trong khe vát lấy theo texel sáng kề bên, rồi nới ra 3 texel. Nhờ vậy không có viền đen ở mối nối."""
    def grow(c, w):                                           # trung bình 8 texel kề
        C, W = np.zeros_like(c), np.zeros_like(w)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy: C += np.roll(c, (dy, dx), (0, 1)); W += np.roll(w, (dy, dx), (0, 1))
        return C, W
    seen = px.max(2) > .02; n = seen.astype(np.float32)       # dưới ngưỡng: mặt bị che, chỉ có ánh sáng lọt
    n = sum(np.roll(n, i, 0) for i in range(-2, 3)); n = sum(np.roll(n, i, 1) for i in range(-2, 3)); seen &= n > 5; core_ = seen.copy()   # bỏ đốm lẻ
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): core_ &= np.roll(seen, (dy, dx), (0, 1))
    out = px*seen[..., None]; w = core_.astype(np.float32); C, W = grow(out*core_[..., None], w)
    rim = seen & ~core_ & (W > 0); out[rim] = C[rim]/W[rim][:, None]; ok = seen
    for _ in range(3):
        C, W = grow(out, ok.astype(np.float32)); new = ~ok & (W > 0); out[new] = C[new]/W[new][:, None]; ok = ok | new
    return (out*ok[..., None]).astype(np.float32), ok   # nền để đen: OIDN cần vậy để khử sạch, trình xem cũng nhận ra mặt khuất nhờ vậy

def joined_copy(obs, name):
    cp = []
    for o in obs:
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); w = o.matrix_world.copy(); c.parent = None; c.data.transform(w); c.matrix_world.identity(); cp.append(c)
    bpy.context.view_layer.update(); solo(cp); bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = name
    j.data.uv_layers.active = j.data.uv_layers['Lightmap']; j.data.uv_layers['UVMap'].active_render = True
    return j

def denoise(px):
    """OIDN qua compositor."""
    n = a.size; src = os.path.join(a.out, '_raw.exr'); img = bpy.data.images.new('RAW', n, n, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'
    q = np.ones((n, n, 4), np.float32); q[..., :3] = px; img.pixels.foreach_set(q.ravel()); img.filepath_raw = src; img.file_format = 'OPEN_EXR'; img.save()
    sc2 = bpy.data.scenes.new('dn'); sc2.render.engine = 'CYCLES'; sc2.cycles.samples = 1; sc2.render.resolution_x = sc2.render.resolution_y = n; sc2.render.resolution_percentage = 100
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc2.collection.objects.link(cam); sc2.camera = cam
    ng = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); sc2.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    i = ng.nodes.new('CompositorNodeImage'); im2 = bpy.data.images.load(src); im2.colorspace_settings.name = 'Non-Color'; i.image = im2
    d = ng.nodes.new('CompositorNodeDenoise'); o = ng.nodes.new('NodeGroupOutput')
    ng.links.new(i.outputs[0], d.inputs[0]); ng.links.new(d.outputs[0], o.inputs[0])
    sc2.render.image_settings.file_format = 'OPEN_EXR'; sc2.render.image_settings.color_depth = '32'; sc2.view_settings.view_transform = 'Raw'
    sc2.render.filepath = os.path.join(a.out, '_dn.exr'); bpy.ops.render.render(write_still=True, scene=sc2.name)
    r = bpy.data.images.load(sc2.render.filepath); r.colorspace_settings.name = 'Non-Color'
    px = np.empty(n*n*4, np.float32); r.pixels.foreach_get(px); return px.reshape(n, n, 4)[..., :3]

def finish():
    """_raw.npy -> lightmap.jpg; trả về lightmapRange."""
    raw = os.path.join(a.out, '_raw.npy'); px, ok = edges(np.load(raw)); px = denoise(denoise(px))*ok[..., None]; log('khử nhiễu', px.min(), px.mean(), px.max())
    y = px @ np.array([.2126, .7152, .0722]); m = (y > .3) & (y < 2.4); c = px[m].mean(0); g = np.array([1.025, 1, .955])/(c/c[1]); px = px*(g/(g @ np.array([.2126, .7152, .0722])))   # cân bằng trắng
    rng = float(np.clip(np.percentile(px, 99.7), 1.0, 4.0)); v = np.clip(px/rng, 0, 1); v = np.where(v <= .0031308, v*12.92, 1.055*v**(1/2.4)-.055)
    from PIL import Image
    Image.fromarray((v[::-1]*255+.5).astype('uint8')).save(os.path.join(a.out, 'lightmap.jpg'), quality=95, subsampling=0)
    for f in ('_raw.exr', '_dn.exr') + (() if a.keep_raw or a.finish else ('_raw.npy',)): os.remove(os.path.join(a.out, f))
    return rng

if __name__ == '__main__' and a.finish:
    import meta; rng = finish(); meta.write(os.path.join(a.out, 'meta.json'), rng); log('xong')
elif __name__ == '__main__':
    s = sc.build(); log('dựng xong')
    allm = [o for o in bpy.data.objects if o.type == 'MESH']
    closed = [o for o in allm if o.get('bake', 'closed') == 'closed']; lots = {k: [o for o in allm if o.get('bake') == k] for k in ('open', 'keo', 'd1', 'd2', 'd3')}
    opened = sum(lots.values(), []); unwrap(closed+opened); log('trải UV', len(closed), {k: len(v) for k, v in lots.items()})
    # mỗi lượt một trạng thái: cánh mở hết (ngăn kéo đóng) | ngăn kéo mở so le | chỉ kéo từng tầng, để tầng trên không che tối tầng dưới
    pv = core._pivots; keo = {n for n, (e, _) in pv.items() if e['kind'] == 'drawer'}
    state = {'open': {n: 1 for n in pv if n not in keo and n != 'MAM'}, 'keo': {n: pv[n][0].get('all', 1) for n in keo}, **{f'd{i}': {n: 1 for n in keo if pv[n][0].get('level') == i} for i in (1, 2, 3)}}
    rng = None
    if not a.no_bake:
        import materials; materials.tune_for_render(); inox = materials._p(core.mat('inox')).inputs['Metallic']; inox.default_value = 0   # đồ inox trong tủ: nướng như mặt mờ để biết chỗ nó đứng sáng hay tối
        core.use_gpu(s); c = s.cycles; c.samples = a.samples; c.use_denoising = False; c.max_bounces = 8; c.diffuse_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = False
        img = bpy.data.images.new('LM', a.size, a.size, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'
        for m in bpy.data.materials:
            if m.node_tree: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = '_LM'; n.image = img; m.node_tree.nodes.active = n
        s.render.bake.margin = 0
        for obs, f, nm in ((closed, {}, 'A'), *((lots[k], state[k], k) for k in lots)):
            core.open_all(only=f); bpy.context.view_layer.update(); j = joined_copy(obs, nm)
            for o in obs: o.hide_render = True
            solo([j]); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=(nm == 'A'), margin=0)
            for o in obs: o.hide_render = False
            bpy.data.objects.remove(j); log('nướng', nm)
        core.open_all(0); bpy.context.view_layer.update(); inox.default_value = 1
        px = np.empty(a.size*a.size*img.channels, np.float32); img.pixels.foreach_get(px); np.save(os.path.join(a.out, '_raw.npy'), px.reshape(a.size, a.size, -1)[..., :3]); rng = finish()
        for m in bpy.data.materials:
            if m.node_tree and '_LM' in m.node_tree.nodes: m.node_tree.nodes.remove(m.node_tree.nodes['_LM'])
    # gộp theo khoá để giảm draw call
    import materials
    groups = {}
    for o in allm:
        if o.get('bake') in lots and not o.name.endswith('_back'): o['lit'] = 1      # nướng lúc mở: trình xem không cần nâng sáng thêm (lưng cánh vẫn nâng cùng mép cánh)
        k = (o.parent.name if o.parent else '', o.get('lit', 0), o.get('hide', ''), o.get('group', ''), o.get('front', ''), 'lm' if o.get('bake', 'closed') != 'none' else '', o.data.materials[0].name if o.data.materials else '', o.name if len(o.data.materials) > 1 else '')
        groups.setdefault(k, []).append(o)
    keep = []
    for k, g in groups.items():
        if len(g) > 1: solo(g); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
        else: o = g[0]
        if 'bake' in o: del o['bake']
        keep.append(o)
    solo(keep)
    for e, _ in core._pivots.values(): e.select_set(True)
    if not a.no_bake: materials.untune()
    bpy.ops.export_scene.gltf(filepath=os.path.join(a.out, 'bep.glb'), use_selection=True, export_extras=True, export_yup=True, export_apply=False, export_lights=False, export_cameras=False, export_animations=False, export_image_format='JPEG', export_image_quality=86, export_tangents=False)
    log('GLB', len(keep), 'mesh', os.path.getsize(os.path.join(a.out, 'bep.glb'))//1024, 'KB')
    import meta; mp = os.path.join(a.out, 'meta.json')
    if rng is None and os.path.exists(mp): rng = json.load(open(mp))['lightmapRange']   # --no-bake: giữ lightmap cũ
    meta.write(mp, rng); log('xong')
