"""Ánh sáng: cửa sổ bên trái + mảng sáng trần + đèn âm trần + LED hắt."""
import bpy, math
from mathutils import Vector
from core import P, MM

def area(name, at, look, sx, sy, watt, color=(1, 1, 1), cam=False, gloss=True, spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx*MM, sy*MM; l.energy = watt; l.color = color; l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = P(*at)
    o.rotation_euler = (P(*look)-P(*at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; o.visible_glossy = gloss
    return o

WARM = (1.0, .87, .72); SOFT = (1.0, .965, .92); DAY = (.93, .97, 1.0)

def setup(k=1.0):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.93, .96, 1, 1); bg.inputs[1].default_value = 1.6*k
    area('L_cuaso', (-2520, 1450, 2365), (0, 1250, 2200), 1500, 2300, 190*k, DAY)
    area('L_tran', (1950, 2835, 1900), (1950, 0, 1900), 3700, 1500, 30*k, SOFT, gloss=False)
    area('L_truoc', (1900, 1500, 3270), (1900, 1300, 0), 4200, 2300, 13*k, (1, .98, .95), gloss=False)
    area('L_thang', (4600, 4200, 1300), (4600, 0, 1300), 600, 1800, 30*k, DAY)
    for i, (x, z) in enumerate(((900, 1000), (2050, 1000), (3200, 1000), (900, 2300), (2050, 2300), (3200, 2300))):
        l = bpy.data.lights.new(f'L_den{i}', 'SPOT'); l.energy = 20*k; l.color = SOFT; l.spot_size = math.radians(95); l.spot_blend = .8; l.shadow_soft_size = .045
        o = bpy.data.objects.new(l.name, l); bpy.context.scene.collection.objects.link(o); o.location = P(x, 2838, z)
    for n, x0, x1 in (('1', 30, 570), ('2', 640, 1580), ('3', 2520, 2935)):
        area(f'L_led{n}', ((x0+x1)/2, 1492, 347), ((x0+x1)/2, 800, 250), x1-x0, 14, (x1-x0)/1000*3.6*k, WARM)
    area('L_led_ke', (300, 2180, 370), (300, 1500, 150), 540, 12, 1.6*k, WARM); area('L_led_ke2', (300, 1836, 370), (300, 1500, 150), 540, 12, 1.2*k, WARM)
    for y in (1828, 1498, 1158, 798, 438): area(f'L_led_kho{y}', (3190, y, 540), (3190, y-300, 350), 400, 12, 1.5*k, WARM)
    for i, y in enumerate((1455, 975, 495)): area(f'L_led_750{i}', (4605, y, 560), (4605, y-400, 300), 640, 12, 2.2*k, WARM)
    area('L_hut', (2048, 1560, 300), (2048, 800, 280), 420, 40, 2.2*k, SOFT, gloss=False)
