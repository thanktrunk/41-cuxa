"""python render.py <thư mục ra> [--views a,b] [--samples N] [--scale 0.5] [--open] [--scheme trang-go|go|trang] [--tag x]"""
import sys, os, argparse, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, core, scene as sc
from cams import VIEWS
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--views', default=','.join(VIEWS)); a.add_argument('--samples', type=int, default=96)
a.add_argument('--scale', type=float, default=.4); a.add_argument('--open', type=float, default=0); a.add_argument('--scheme', default='', help='id phương án màu trong meta.py: trang-go | go | trang'); a.add_argument('--tag', default='')
a.add_argument('--exposure', type=float, default=0); a.add_argument('--wb', type=float, default=5750); a.add_argument('--no-appliances', action='store_true'); a.add_argument('--no-decor', action='store_true'); a.add_argument('--look', default='')
a = a.parse_args()

def hide_rule(o, pos):
    m = re.match(r'([xyz])([<>])(-?[\d.]+)', o.get('hide', ''))
    if not m: return False
    v = pos['xyz'.index(m[1])]/1000; t = float(m[3]); return v > t if m[2] == '>' else v < t

def camera(v):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o
    c.lens = v['lens']; c.sensor_width = 36; c.clip_start = .02; c.clip_end = 100
    p, l = core.P(*v['pos']), core.P(*v['look']); o.location = p; d = l-p
    if abs(v['pos'][1]-v['look'][1]) < 700:      # giữ đường đứng thẳng: ngắm ngang, dịch ống kính
        q = d.copy(); q.z = 0; o.rotation_euler = q.to_track_quat('-Z', 'Y').to_euler(); c.shift_y = d.z/q.length*v['lens']/36
    else: o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def quality(s, samples, wb=5750, look=''):
    """Chất lượng và màu của ảnh hoàn thiện, dùng chung cho render.py và save_blend.py."""
    core.use_gpu(s); c = s.cycles; c.samples = samples; c.adaptive_threshold = .02; c.max_bounces = 10; c.diffuse_bounces = 6; c.glossy_bounces = 5; c.transmission_bounces = 10; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look or 'AgX - Medium High Contrast'
    s.view_settings.use_white_balance = True; s.view_settings.white_balance_temperature = wb; s.view_settings.white_balance_tint = 8

if __name__ == '__main__':
    import materials, meta
    sch = next((x for x in meta.SCHEMES if x['id'] == a.scheme), None)
    if sch: materials.FLAT['splash'] = (sch['splash'], *materials.FLAT['splash'][1:])
    s = sc.build(sch and sch['fronts'], decor=not a.no_decor, appliances=not a.no_appliances)
    materials.tune_for_render()
    quality(s, a.samples, a.wb, a.look)
    s.render.use_persistent_data = True
    if a.open: core.open_all(a.open)
    os.makedirs(a.out, exist_ok=True)
    for n in a.views.split(','):
        v = VIEWS[n]; camera(v); s.render.resolution_x, s.render.resolution_y = v['size']; s.render.resolution_percentage = int(a.scale*100)
        if not a.open: core.open_all(only=v.get('mo', {}))
        for o in bpy.data.objects:
            if 'hide' in o: o.visible_camera = not hide_rule(o, v['pos'])
            if 'group' in o: o.hide_render = o['group'] == v.get('hide_group')
        s.view_settings.exposure = a.exposure + v.get('ev', .35)      # trắng sáng; góc có rèm thì thấp hơn để không cháy
        s.render.filepath = os.path.join(a.out, f'{n}{a.tag}.png'); bpy.ops.render.render(write_still=True)
