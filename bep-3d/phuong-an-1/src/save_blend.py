"""python save_blend.py <file.blend>  – lưu cảnh hoàn chỉnh (đèn, vật liệu, camera) để mở bằng Blender."""
import sys, os
OUT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, core, materials, scene as sc
from cams import VIEWS
s = sc.build(); materials.tune_for_render(); s.render.engine = 'CYCLES'
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
sys.argv = ['x', '.']; import render
for n, v in VIEWS.items():
    render.camera(v); s.camera.name = 'CAM ' + v['label']; s.camera.data.name = v['label']
s.camera = bpy.data.objects['CAM Toàn cảnh']; s.render.resolution_x, s.render.resolution_y = 1920, 1200
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
