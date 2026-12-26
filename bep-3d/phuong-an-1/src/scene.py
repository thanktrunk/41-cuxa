"""Ráp toàn bộ mô hình."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, core, materials, room, cabinets, lights, props

def build(scheme=None, decor=True, light=True, appliances=True):
    core.reset()
    if scheme: cabinets.FRONT.update(scheme)
    materials.setup(); room.build_all(); cabinets.build_all()
    if appliances and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'appliances.py')):
        import appliances as ap
        core.set_collection('ThietBi')
        if hasattr(ap, 'setup_extra'): ap.setup_extra()
        ap.build_all()
    if decor: props.build_all()
    if light: lights.setup()
    bpy.context.view_layer.update()
    return bpy.context.scene
