"""python save_blend.py <file.blend>  – lưu cảnh hoàn chỉnh (đèn, vật liệu, camera) để mở bằng Blender."""
import sys, os, shutil, tempfile
OUT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, core, materials, scene as sc
from cams import VIEWS
s = sc.build(); materials.tune_for_render(); s.render.engine = 'CYCLES'
sys.argv = ['x', '.']; import render
render.quality(s, 160); s.view_settings.exposure = .35; s.render.resolution_x, s.render.resolution_y = 1920, 1200
# mỗi khung hình trên thanh thời gian là một góc nhìn: camera, tường được ẩn, cánh và ngăn kéo đang mở
s.frame_start, s.frame_end = 1, len(VIEWS); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'
for f, v in enumerate(VIEWS.values(), 1):
    render.camera(v); s.camera.name = 'CAM ' + v['label']; s.camera.data.name = v['label']; s.timeline_markers.new(v['label'], frame=f).camera = s.camera
    core.open_all(only=v.get('mo', {}))
    for e, _ in core._pivots.values():
        for k in ('location', 'rotation_euler'): e.keyframe_insert(k, frame=f)
    for o in bpy.data.objects:
        if 'hide' in o: o.visible_camera = not render.hide_rule(o, v['pos']); o.keyframe_insert('visible_camera', frame=f)
        if 'group' in o: o.hide_render = o['group'] == v.get('hide_group'); o.keyframe_insert('hide_render', frame=f)
s.frame_set(1)
bpy.ops.file.pack_all()
# đường dẫn ảnh ghi tương đối và lưu qua thư mục tạm: file không mang theo đường dẫn của máy đã dựng
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for im in bpy.data.images:
    for o in (im, *im.packed_files):
        if o.filepath: o.filepath = '//'+os.path.relpath(bpy.path.abspath(o.filepath), ROOT)
for sp in (sp for sc_ in bpy.data.screens for ar in sc_.areas for sp in ar.spaces if sp.type == 'FILE_BROWSER' and sp.params): sp.params.directory = b'//'
with tempfile.TemporaryDirectory() as d:
    t = os.path.join(d, 'bep.blend'); bpy.ops.wm.save_as_mainfile(filepath=t, compress=True, relative_remap=False); shutil.move(t, OUT)
