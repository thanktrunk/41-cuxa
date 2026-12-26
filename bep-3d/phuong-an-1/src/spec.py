"""Kích thước (mm) đọc từ 'khai trien bep.pdf' (ONG ARCH, TL 1/50).

Hệ trục (trùng với MẶT ĐỨNG BẾP HƯỚNG CHÍNH):
  X = chạy dọc tường bếp chính, trái -> phải trên mặt đứng (X=0 là mặt trong tường chậu rửa / trục 5;
      X=4230 là hết tủ lạnh, giáp cầu thang / trục 4). Mặt bằng PDF bị lật gương so với trục này: X = 4230 - x_matbang.
  Y = cao độ, Y=0 là sàn hoàn thiện.
  Z = từ mặt tường bếp chính (Z=0) đi ra phòng; tường đối diện ở Z=3300.
[DRAWN]  = có ghi kích thước trên bản vẽ. [SCALED] = đo theo tỷ lệ nét vẽ. [ASSUMED] = bản vẽ không ghi, tự chọn.
"""
ROOM_D = 3300          # [DRAWN] 2300 + 1000
CEIL = 2850            # [DRAWN]
WALL_T = 100           # [DRAWN]
RUN = 4230             # [DRAWN] 2950 + 1280

# --- tường / cột
SINK_WALL_FULL_Z = 1400   # [DRAWN] tường cao tới trần
SINK_WALL_LOW_Z = 2300    # [DRAWN] 1400 + 900, tường lửng
SINK_WALL_LOW_H = 1200    # [DRAWN]
COL5 = dict(x=(600, 800), z=(-100, 100))     # [SCALED] cột trục 5, nhô 100 khỏi tường
COL4 = dict(x=(3994, 4230), z=(-100, 100))   # [SCALED] cột trục 4, khuất sau tủ lạnh

# --- tủ dưới
KICK_H = 50; BASE_DOOR = (50, 750); GOLA = (750, 770); STONE = (770, 810)   # [DRAWN] 50/700/20/40
STONE_T = 20              # [SCALED] bản đá 20, mũi đá 40
BASE_D = 600; DOOR_T = 20 # [DRAWN] 580 + 20
CORNER_FILLER = (600, 700)                  # [DRAWN]
BASE_X = [700, 1150, 1600, 2050, 2500, 2950]  # [DRAWN]
HOB_DRAWER_Y = (550, 750)                   # [SCALED] mặt hộc phía trên cánh dưới bếp
SINK_Z = [600, 1000, 1450, 1900, 2300]      # [DRAWN] 400 / 900 (2 cánh) / 400

# --- tủ trên
TOP_Y = (2200, 2800); TOP_FILLER = (2800, 2850); TOP_D = 600          # [DRAWN]
TOP_X = [0, 350, 700, 1150, 1600, 2050, 2500, 2950, 3430, 3830, 4230] # [DRAWN]/[SCALED]
MID_Y = (1500, 2200); MID_D = 400                                      # [DRAWN]
OPEN_SHELF = dict(x=(0, 600), y=(1500, 2200), mid=1850)                # [DRAWN] 2 ô 350
MID_FILLER = (600, 700)
MID_DOORS = [(700, 1150, 'L'), (1150, 1600, 'R')]
HOOD_X = (1600, 2500); HOOD_CAB_Y = (1700, 2200)                       # [DRAWN] hở 200 cho máy hút mùi
MID_SINGLE = (2500, 2950, 'R')

# --- tủ cao + tủ lạnh
TALL_X = (2950, 3430); TALL_Y = (50, 1850)                             # [DRAWN]
TALL_GLASS = dict(x=(3031, 3350), y=(129, 1766))                       # [SCALED] ô kính/pano trong cánh
OVER_Y = (1850, 2200); OVER_X = [2950, 3430, 3830, 4230]               # [DRAWN] 350
FRIDGE_BAY = (3430, 4210); END_PANEL = (4210, 4230)                    # [SCALED]

# --- thiết bị (khung bao, [SCALED])
FRIDGE = dict(x=(3450, 4190), y=(0, 1776), z=(170, 870), split=1282, plinth=79,
              handle=dict(x=(3505, 3535), y=(990, 1194)), handle_side='L')
HOB = dict(x=(1724, 2365), z=(63, 544), burners=[(1894, 176), (2199, 176), (1894, 406), (2199, 406)], r=69)
HOOD = dict(x=(1631, 2466), arc_top=1633, arc_end=1527, neck_x=(1948, 2150), body_x=(1760, 2343), body_y=1574, top=1700)
SINK = dict(x=(94, 534), z=(1034, 1874), divider=1454, faucet=(53, 1453), handles=[(53, 1351), (53, 1555)])

# --- kính ốp
SPLASH_Y = (810, 1500)    # [DRAWN] 690; đoạn tường lửng tới 1200 (390)

# --- kệ 750 cạnh tủ lạnh
SHELF = dict(x=(4230, 4980), h=1500, base=50, t=30, top=40, gap=450)   # [DRAWN]; độ sâu [ASSUMED] 600

# --- cầu thang (chỉ có nét bậc 230 trên mặt bằng; cao độ là [ASSUMED])
STAIR = dict(x=(4230, 4980), z0=930, tread=230, n=6, riser=180, y0=1740, corner_y=1560)
