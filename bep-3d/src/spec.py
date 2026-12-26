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
SINK_Z = [600, 1000, 1450, 1900, 2300]      # [DRAWN] 400 / 900 / 400
BASE_X = [600, 1150, 1600, 2500, 2950]      # [DRAWN] 550 (bản vẽ: nẹp 100 + cánh 450) / 450 / 900 / 450

# --- PHƯƠNG ÁN 2: tủ dưới toàn ngăn kéo, góc L hai cánh mở từ góc ra. Đường chia theo phương ngang giữ như bản vẽ;
#     chiều cao mặt ngăn kéo là đề xuất mới, đường 550 trùng hộc kéo dưới bếp của bản vẽ.
FINGER = 30                                 # khe tay nắm âm chữ C giữa hai tầng (khe dưới đá giữ 20 như bản vẽ)
Y_LOW = (50, 315); Y_UP = (Y_LOW[1]+FINGER, 750); Y_MID = (Y_UP[0], 550); Y_TOP = (550, 750); Y_ALL = BASE_DOOR
GOLA_C = (15, 28); GOLA_L = 733             # nẹp chữ C cao 73: khuất sau mặt dưới 15, sau mặt trên 28; mép dưới nẹp chữ L
RUNNER = 500                                # ray âm mở hết, chiều dài danh nghĩa (thùng tủ sâu lọt lòng 552-572)
BOX_SIDE = {'M': 90, 'K': 128, 'C': 177, 'F': 241}   # chiều cao thành hộp ngăn kéo thông dụng
# id, nhánh, khoảng (X hoặc Z), mặt (Y), thành hộp, tầng (1 dưới, 3 trên), nhãn, công dụng
DRAWERS = [
    ('soan_3', 'chinh', (1150, 1600), Y_TOP, 'M', 3, 'Ngăn 450 trên', 'muỗng đũa, dao'),
    ('soan_2', 'chinh', (1150, 1600), Y_MID, 'K', 2, 'Ngăn 450 giữa', 'chén, dĩa'),
    ('soan_1', 'chinh', (1150, 1600), Y_LOW, 'C', 1, 'Ngăn 450 dưới', 'hộp đựng thực phẩm'),
    ('bep_3', 'chinh', (1600, 2500), Y_TOP, 'M', 3, 'Ngăn 900 trên', 'vá, sạn, đồ nấu'),
    ('bep_2', 'chinh', (1600, 2500), Y_MID, 'K', 2, 'Ngăn 900 giữa', 'chảo, nắp vung'),
    ('bep_1', 'chinh', (1600, 2500), Y_LOW, 'C', 1, 'Ngăn 900 dưới', 'nồi dùng hằng ngày'),
    ('giavi_2', 'chinh', (2500, 2950), Y_UP, 'F', 2, 'Ngăn 450 cao', 'dầu, nước mắm, gia vị'),
    ('giavi_1', 'chinh', (2500, 2950), Y_LOW, 'C', 1, 'Ngăn 450 dưới', 'gạo, đồ khô'),
    ('chau_2', 'chau', (1000, 1900), Y_UP, 'K', 2, 'Ngăn chữ U dưới chậu', 'nước rửa chén, khăn, miếng rửa'),
    ('chau_1', 'chau', (1000, 1900), Y_LOW, 'C', 1, 'Ngăn 900 dưới chậu', 'thau, rổ, đồ lau dọn'),
    ('rac_1', 'chau', (1900, 2300), Y_ALL, 'C', 1, 'Tủ rác kéo 400', 'ba thùng phân loại, túi rác'),
]
CORNER = dict(right=(600, 1150), left=(600, 1000), open=155, ajar=90)  # cánh phải 550, cánh trái 400; bản lề góc rộng
CORNER_NEAR = dict(soan='R', bep='R', chau='L')                         # ngăn kéo bị cánh góc phải / trái chắn khi cánh mở quá 90 độ (đã thử va chạm)
CAROUSEL = dict(c=(490, 540), r=410, tiers=(92, 408))                  # mâm xoay 3/4, cỡ 820 bán sẵn, chừa cột
TRAY_SLOT = 922                                                        # vách ngăn dựng khay, thớt trong tủ góc
HOB_SHIELD = 700                                                       # tấm cách nhiệt: chừa thân bếp gas sâu tới 90 + hở 10
SINK_CUT = dict(x=(80, 370), z=(1195, 1715))                           # khoét chữ U tránh xi phông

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
