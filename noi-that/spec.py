"""Kích thước thiết kế nội thất (mm). Dùng chung cho bản vẽ 2D (build.py) và phối cảnh (render_thay_do.py).
KHU THAY ĐỒ - hệ trục riêng, nhìn từ lối vào: X = 26830 - x_matbang (trái -> phải), Z = 3400 - y_matbang (0 = tường trong), Y = cao độ."""
CEIL = 2900; KICK = 80; TOP = 2200; LOFT = 2850; T = 18
# T2 (cạnh dài): treo 2 tầng, mặt trước có 3 phương án: 1 kính cường lực trượt, 2 rèm kéo, 3 cánh gỗ trượt. T1 (cạnh ngắn): trên treo đồ dài, 2 cánh gỗ trượt ray; dưới 6 ngăn kéo. Gương trên tường trái
# TRACK: 90 ở mặt trước, chứa ray cửa hoặc ray rèm, dùng chung cho cả 3 phương án. T2 sâu 680 (lòng 590) vì phía sau có cột nhô 100.
TRACK = 90; DT = 25
T2 = dict(x=(0, 1870), z=(0, 680)); T1 = dict(x=(1870, 2470), z=(680, 1600)); CORNER = dict(x=(1870, 2470), z=(0, 680))
T2_MID = 935                      # vách giữa T2a | T2b = tâm chỗ chồng cánh
RAIL_LOW, MID_SHELF, RAIL_HIGH = 1080, 1160, 2100
RAIL_Z = 335                      # móc áo 450: sau không chạm cột, trước cách cánh trong ~30
RAIL_X = 2206                     # thanh treo T1, giữa lòng 492
T1_Z = (680, 1140, 1600)          # vách đầu | giữa hai dãy ngăn kéo | vách cuối
T1_DRAWER = [80, 280, 480, 680]; T1_TOP = 698     # 3 hàng x 2 dãy ngăn kéo, nóc hệ ngăn kéo; phía trên là khoang treo
OVER = 40                         # hai cánh chồng nhau 40
T1_DOORS = [(680, 1151), (1111, 1582)]; T1_DOOR_Y = (706, 2160)
T2_DOORS = [(0, 955), (915, 1870)]; DOOR_Y = (88, 2160); FRAME = 25; GLASS = 5      # phương án 1 và 3: 2 cánh; phương án 1: khung nhôm 25, kính 5
CURTAIN_Y = (95, 2165); CURTAIN_Z = 635; CURTAIN_STACK = 200      # rèm T2: 2 tấm, khi mở gom về mỗi đầu ~200
COLUMN = dict(x=(400, 600), z=(0, 100))
MIRROR = dict(z=(740, 1440), y=(200, 2200))
HOOKS = dict(x=(120, 850), y=1700, n=6)      # thanh móc trên vách cạnh lối vào
ENTRY_X = (970, 1870); WALL_Z = (1500, 1600)
FLOOR = (T2['x'][1], WALL_Z[0]-T2['z'][1])   # 1870 x 820
RAIL_SHORT = 2*((T2_MID-9-18)+(1870-T2_MID-9))   # mm thanh treo áo ngắn (T2), không tính góc khuất
RAIL_LONG = (T1_Z[2]-18)-(T1_Z[0]+18)            # mm thanh treo dài (T1)
# BẾP: X từ tường WC (trái) sang cầu thang (phải) như mặt đứng của kiến trúc sư
RUN = 4200
BASE = [('GÓC', 0, 600), ('', 600, 700), ('D1', 700, 1150), ('D2', 1150, 1600), ('D3', 1600, 2500), ('D4', 2500, 2950), ('K1', 2950, 3400), ('TL', 3400, 4200)]
