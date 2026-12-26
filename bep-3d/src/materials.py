"""Vật liệu theo vai trò (role). Texture gỗ: Poly Haven (CC0). Đá, sàn: tự sinh bằng numpy."""
import bpy, os, numpy as np
import core

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(os.path.dirname(HERE), 'textures')

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (1,)

# màu phẳng: role -> (màu, độ nhám, kim loại, thêm)
FLAT = {
    'white_matte':  ('#F4F3EF', .42, 0, {}),
    'white_carcass':('#EFEDE8', .55, 0, {}),
    'wall':         ('#EAE7E1', .85, 0, {}),
    'ceiling':      ('#F7F6F3', .90, 0, {}),
    'splash':       ('#CDC3B3', .04, 0, {'Coat Weight': 1.0, 'Coat Roughness': .02}),
    'gola':         ('#A89F92', .40, 0, {}),
    'steel':        ('#C9CACA', .28, 1, {}),
    'steel_dark':   ('#6E7072', .35, 1, {}),
    'chrome':       ('#E4E5E6', .08, 1, {}),
    'black_glass':  ('#0B0C0D', .05, 0, {'Coat Weight': 1.0, 'Coat Roughness': .02}),
    'cast_iron':    ('#1B1C1D', .60, 0, {}),
    'brass':        ('#C8A878', .30, 1, {}),
    'rubber':       ('#2A2A2A', .80, 0, {}),
    'fridge':       ('#D9D8D4', .32, .35, {}),
    'fridge_dark':  ('#8D8C89', .45, .3, {}),
    'baluster':     ('#F1EFEA', .40, 0, {}),
    'curtain':      ('#FBFAF7', .90, 0, {}),
    'ceramic':      ('#F2F0EB', .22, 0, {}),
    # đồ trong tủ dưới
    'walnut':       ('#8C6748', .45, 0, {}),
    'inox':         ('#AEAFAE', .30, 1, {}),
    'amber':        ('#6E421F', .12, 0, {}),
    'olive':        ('#5E6446', .15, 0, {}),
    'sand':         ('#D9CDB8', .50, 0, {}),
    'linen':        ('#C9BFAF', .95, 0, {}),
}
GLASS = {'glass_clear': ('#FFFFFF', .0), 'glass_reeded': ('#F4F7F5', .32), 'hood_glass': ('#E9F1EE', .02)}
EMIT = {'led_warm': ('#FFE2B8', 9.0), 'downlight': ('#FFF1DC', 14.0), 'section': ('#8F877B', .8), 'section_light': ('#EFE9DF', 1.25)}

def _p(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def _img(path, nc=False):
    im = bpy.data.images.load(path, check_existing=True)
    if nc: im.colorspace_settings.name = 'Non-Color'
    return im

def textured(role, diff, rough=None, normal=None, nstr=.4, rough_v=.45, extra=None):
    m = core.mat(role); nt = m.node_tree; b = _p(m)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = _img(diff); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if rough:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = _img(rough, True)
        s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough_v
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = _img(normal, True)
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = nstr
        nt.links.new(t.outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    for k, v in (extra or {}).items(): b.inputs[k].default_value = v
    return m

WOOD_ROLES = ('oak', 'oak_dark')
def setup():
    for r, (c, ro, me, ex) in FLAT.items():
        b = _p(core.mat(r)); b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me
        for k, v in ex.items(): b.inputs[k].default_value = v
    for r, (c, ro) in GLASS.items():
        b = _p(core.mat(r)); b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = ro
        b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.45
    for r, (c, s) in EMIT.items():
        b = _p(core.mat(r)); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = srgb(c); b.inputs['Emission Strength'].default_value = s
    f = lambda n: os.path.join(TEX, n)
    textured('oak', f('oak_diff.jpg'), f('oak_rough.jpg'), f('oak_nor.jpg'), .35)
    textured('marble', f('marble.jpg'), None, None, rough_v=.12, extra={'Coat Weight': .3, 'Coat Roughness': .03})
    textured('floor', f('floor.jpg'), None, None, rough_v=.28)

def tune_for_render():
    """Chỉ dùng khi render Cycles: kính cho tia bóng đi qua (để đồ sau kính đủ sáng)."""
    nt = core.mat('curtain').node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.95, .94, .92, 1); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    m1 = nt.nodes.new('ShaderNodeMixShader'); m1.inputs[0].default_value = .6; m2 = nt.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value = .30
    nt.links.new(_p(core.mat('curtain')).outputs[0], m1.inputs[1]); nt.links.new(tl.outputs[0], m1.inputs[2]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(tr.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], out.inputs['Surface'])
    for r in GLASS:
        m = core.mat(r); nt = m.node_tree; b = _p(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MAXIMUM'
        nt.links.new(lp.outputs['Is Shadow Ray'], mt.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mt.inputs[1])
        nt.links.new(mt.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])

def untune():
    """Trả lại nút Principled -> Output trước khi xuất GLB."""
    for r in (*GLASS, 'curtain'):
        nt = core.mat(r).node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(_p(core.mat(r)).outputs[0], out.inputs['Surface'])
