"""Góc nhìn (mm, hệ trục spec). lens tính theo cảm biến 36 mm. mo = {nút: tỷ lệ mở} đặt sẵn cho góc nhìn đó."""
KEO = lambda **o: {f'KEO_{k}': v for k, v in o.items()}
VIEWS = {
    'toan-canh':  dict(label='Toàn cảnh', pos=(2780, 1400, 5150), look=(1800, 1290, 0), lens=26, size=(1920, 1200), shift=0),
    'goc-l':      dict(label='Góc L mở', pos=(1700, 1330, 2060), look=(430, 420, 420), lens=26, size=(1600, 1200), ev=.2, mo=dict(GOC_phai=1, GOC_trai=1)),
    'ngan-keo':   dict(label='Ngăn kéo bếp', pos=(2050, 2250, 2050), look=(1900, 520, 760), lens=30, size=(1920, 1200), ev=.1, mo=KEO(soan_1=1, soan_2=.62, soan_3=.3, bep_1=1, bep_2=.62, bep_3=.3, giavi_1=1, giavi_2=.62)),
    'ngan-chau':  dict(label='Ngăn kéo chậu', pos=(1800, 2380, 1760), look=(640, 480, 1560), lens=28, size=(1920, 1200), ev=.1, mo=KEO(chau_1=1, chau_2=.62, rac_1=1)),
    'chinh-dien': dict(label='Chính diện', pos=(2115, 1425, 6200), look=(2115, 1425, 0), lens=42, size=(1920, 1200)),
    'goc-chau':   dict(label='Góc chậu rửa', pos=(2750, 1500, 2950), look=(250, 1080, 900), lens=24, size=(1920, 1200), ev=.05),
    'tu-lanh':    dict(label='Tủ lạnh, tủ kho', pos=(1750, 1400, 4500), look=(3420, 1200, 300), lens=28, size=(1920, 1200)),
    'can-canh':   dict(label='Bếp nấu', pos=(2900, 1330, 1750), look=(1750, 1080, 100), lens=30, size=(1600, 1200)),
    'tu-tren':    dict(label='Từ trên xuống', pos=(4000, 7000, 7300), look=(1700, 900, 1080), lens=38, size=(1920, 1200), hide_group='stair', ev=.1),   # ẩn cầu thang để thấy kệ bên dưới
}
