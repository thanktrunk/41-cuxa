"""Dự toán sơ bộ cho khu thay đồ + bếp. Khối lượng lấy từ spec.py, đơn giá sửa ở đây rồi chạy lại build.py.
Đơn giá: đồng, (thấp, cao), chưa VAT. nguồn: số = trang tham khảo trong NGUON, '*' = tự ước tính, cần hỏi thợ."""
import spec as D
M = 1e6; VAT = .10; DU_PHONG = .10; CAP_NHAT = '12/2026'
NGUON = [('Nội thất MK, tủ áo MFC/MDF melamine', 'https://noithatmk.vn/bao-gia-noi-that-go-cong-nghiep-2026'),
 ('Nasavi Home, tủ áo An Cường', 'https://nasavihome.com/bang-bao-gia-tu-quan-ao-go-an-cuong'),
 ('Tin Home, tủ bếp MDF melamine', 'https://noithattinhome.com/bao-gia-tu-bep-mdf-phu-melamine/'),
 ('Tổng kho đá miền Bắc, đá bàn bếp', 'https://tongkhodamienbac.com/gia-da-ban-bep/'),
 ('Tủ bếp Domino, kính ốp bếp', 'https://tubepdomino.vn/bep-kinh-cuong-luc/'),
 ('Minh Long Home, phụ kiện bếp', 'https://minhlonghome.com.vn/collections/phu-kien-tu-bep/'),
 ('Bếp Xanh, phụ kiện bếp', 'https://bepxanh.com/phu-kien-tu-bep/'),
 ('Goldmax, phụ kiện bếp', 'https://goldmax.vn/blog/bao-gia-phu-kien-tu-bep/'),
 ('AloHouse, kệ tủ khô', 'https://alohouse.vn/bao-gia-tu-bep-nhom'),
 ('Tinh tế, ngăn kéo và LED tủ áo', 'https://tinhte.vn/thread/tu-ao-canh-kinh-an-cuong-dong-theo-yeu-cau.4195008/'),
 ('Rèm Minh Đăng và Alo Rèm', 'https://remminhdang.com/bang-bao-gia-rem-vai/'),
 ('Nam Tiến Window, cánh kính tủ', 'https://namtienwindow.vn/cua-tu-canh-kinh/'),
 ('Nam Tiến Window, tủ áo cánh kính', 'http://namtienwindow.vn/canh-kinh-tu-ao/')]
t2, t1, goc = D.T2['x'][1]/1000, (D.T1['z'][1]-D.T1['z'][0])/1000, (D.CORNER['x'][1]-D.CORNER['x'][0])/1000
mat = t2+t1+goc; TU = (2.5, 3.3); KHONG_CANH = (1.9, 2.5)      # thân không cánh: tạm tính 75% tủ có cánh
# (hạng mục, khối lượng, đơn vị, thấp, cao [triệu/đơn vị], nguồn)
THAN = [
 ('Thân tủ T2 và góc, không cánh', (t2+goc)*D.TOP/1000, 'm²', *KHONG_CANH, '1, 2, *'),
 ('Tủ T1, có cửa gỗ', t1*D.TOP/1000, 'm²', *TU, '1, 2'),
 ('Bộ ray trượt, giảm chấn 2 cánh T1', 1, 'bộ', .8, 1.6, '*'),
 ('Tủ sát trần, có cánh', mat*(D.LOFT-D.TOP)/1000, 'm²', *TU, '1, 2'),
 ('Ốp vân sồi mặt sau T1, phía giường', D.T1['z'][1]/1000*D.LOFT/1000, 'm²', .5, .8, '*'),
 ('Ngăn kéo T1', 6, 'cái', .4, .5, '10, *'),
 ('Thanh treo màu đồng, giá đỡ', (D.RAIL_SHORT+D.RAIL_LONG)/1000+2*goc, 'm', .1, .2, '*'),
 ('LED trong tủ', 4.5, 'm', .3, .4, '10, *'),
 ('Nguồn LED, cảm biến, công tắc', 1, 'bộ', .5, 1.0, '*'),
 ('Gương 700 × 2000 viền đồng', 1, 'bộ', 1.2, 2.2, '*'),
 ('Thanh móc 6 móc', 1, 'bộ', .3, .6, '*'),
 ('Rèm vải lối vào', .9, 'm', .4, .65, '11')]
chinh = 2.95; canh_c = 1.7; mat_da = (chinh-.6)+2.3
kinh = 2.95*.69 + .9*.39 + 1.4*.69
dt = sum(b-a for a, b in D.T2_DOORS)*(D.DOOR_Y[1]-D.DOOR_Y[0])/1e6
PA = [('1. Kính cường lực', [('Cánh kính 5 mm, khung nhôm, ray trượt', dt, 'm²', 1.4, 2.1, '12, 13'), ('Phim an toàn', dt, 'm²', .15, .3, '*')]),
 ('2. Rèm kéo', [('Rèm voan, may và lắp', t2, 'm', .295, .59, '11'), ('Ray rèm', t2, 'm', .08, .265, '11')]),
 ('3. Cánh gỗ trượt', [('2 cánh gỗ vân sồi, có thanh chống cong', dt, 'm²', .7, 1.0, '*'), ('Bộ ray trượt, giảm chấn 2 cánh', 1, 'bộ', .8, 1.6, '*')])]
BEP = [
 ('Tủ dưới, gồm góc', chinh+canh_c, 'm', 2.8, 3.4, '3'),
 ('Tủ trên M0 đến M4', D.RUN/1000, 'm', 2.4, 3.0, '3'),
 ('Tủ sát trần S', D.RUN/1000*.6, 'm²', *TU, '1, 2'),
 ('Tủ đồ khô K1, thân và cánh', .45*1.85, 'm²', *TU, '1, 2'),
 ('Kệ hở K2 dưới thang', .75*1.5, 'm²', *KHONG_CANH, '1, *'),
 ('Mặt đá thạch anh, gồm gia công, lắp', mat_da, 'm', 1.2, 3.2, '4'),
 ('Kính ốp tường 8 mm sơn màu', kinh, 'm²', .85, 1.2, '5'),
 ('5 khay kéo tủ đồ khô', 1, 'bộ', 5.0, 6.0, '9'),
 ('Giá bát nâng hạ 900, inox 304', 1, 'bộ', 3.6, 4.9, '6'),
 ('Mâm xoay góc', 1, 'bộ', 1.9, 2.5, '7, *'),
 ('Giá kéo gia vị, ray trượt', 1, 'bộ', 1.8, 3.0, '8'),
 ('Thùng rác âm tủ', 1, 'bộ', 1.1, 2.2, '6'),
 ('Ngăn kéo thêm ở D3, D4', 4, 'cái', .4, .5, '10, *'),
 ('LED dưới tủ treo', 2.0, 'm', .3, .4, '10, *'),
 ('Nguồn LED bếp', 1, 'bộ', .3, .6, '*')]
def tong(rows): return tuple(sum(r[1]*r[i] for r in rows) for i in (3, 4))
def cong(*ts): return tuple(map(sum, zip(*ts)))
def day_du(t): return tuple(v*(1+DU_PHONG)*(1+VAT) for v in t)
n = lambda v, k=1: f'{v:.{k}f}'.replace('.', ',')
kh = lambda t, k=1: f'{n(t[0], k)} – {n(t[1], k)}'
def hang(rows): return ''.join(f'<tr><td>{a}</td><td>{int(q) if u in ("bộ", "cái") else n(q)} {u}</td><td>{n(lo, 2)} – {n(hi, 2)}</td><td>{kh((q*lo, q*hi))}</td><td>{s}</td></tr>' for a, q, u, lo, hi, s in rows)
def bang(ten, rows):
    t = tong(rows); o = f'<h2>{ten}</h2><table class="gia"><thead><tr><th>Hạng mục</th><th>Khối lượng</th><th>Đơn giá</th><th>Thành tiền</th><th>Nguồn</th></tr></thead><tbody>'
    o += hang(rows)
    return o+f'<tr class="tg"><td colspan="3">Cộng</td><td>{kh(t)}</td><td></td></tr></tbody></table>'
BP = tong(BEP); TDP = [cong(tong(THAN), tong(r)) for _, r in PA]
def sheet(ten, rows, chua, hoi, pa=()):
    so = sorted({int(x) for r in [*rows, *(r for _, p in pa for r in p)] for x in r[5].split(', ') if x != '*'}); moi = {str(k): str(i) for i, k in enumerate(so, 1)}      # đánh số lại nguồn theo từng file
    doi = lambda rs: [(*r[:5], ', '.join(moi.get(x, x) for x in r[5].split(', '))) for r in rs]; rows = doi(rows); t = tong(rows); c = day_du(t); li = lambda xs: ''.join(f'<li><b>•</b> {x}</li>' for x in xs)
    tg = f'''<h2>Tổng dự toán</h2><table class="gia"><tbody><tr><td>Cộng, chưa VAT</td><td>{kh(t)}</td></tr><tr><td>Dự phòng 10%, rồi VAT 10%</td><td>{kh(tuple(a-b for a, b in zip(c, t)))}</td></tr><tr class="tg"><td>Tổng nên chuẩn bị</td><td>{kh(c, 0)}</td></tr></tbody></table>'''
    bpa = ''
    if pa:
        ts = [cong(t, tong(p)) for _, p in pa]; td = lambda f: ''.join(f'<td>{f(i)}</td>' for i in range(len(pa)))
        tg = f'''<h2>Tổng dự toán theo phương án</h2><table class="gia"><thead><tr><th></th>{td(lambda i: pa[i][0]).replace('td>', 'th>')}</tr></thead><tbody><tr><td>Phần chung</td>{td(lambda i: kh(t))}</tr><tr><td>Mặt trước T2</td>{td(lambda i: kh(tong(pa[i][1])))}</tr><tr><td>Cộng, chưa VAT</td>{td(lambda i: kh(ts[i]))}</tr><tr><td>Dự phòng 10%, rồi VAT 10%</td>{td(lambda i: kh(tuple(a-b for a, b in zip(day_du(ts[i]), ts[i]))))}</tr><tr class="tg"><td>Tổng nên chuẩn bị</td>{td(lambda i: kh(day_du(ts[i]), 0))}</tr></tbody></table>'''
        bpa = '<h2 style="margin-top:5mm">Mặt trước tủ T2: chọn 1 trong 3</h2><table class="gia"><tbody>'+''.join(f'<tr class="pa"><td colspan="3">{a}</td><td>{kh(tong(p))}</td><td></td></tr>'+hang(doi(p)) for a, p in pa)+'</tbody></table>'
    ng = ''.join(f'<li><b>{i}</b> <a href="{NGUON[k-1][1]}">{NGUON[k-1][0]}</a></li>' for i, k in enumerate(so, 1))
    return f'''<section class="sheet" id="gia"><style>.gia td:not(:first-child),.gia th:not(:first-child){{text-align:right;white-space:nowrap}}.gia td:first-child{{font-weight:400;white-space:normal}}.gia .tg td{{font-weight:700;border-top:.4mm solid #26323a;border-bottom:0}}.gia .pa td{{font-weight:700;background:#f3f1ec}}#gia a{{color:inherit}}</style>
<h1>Dự toán sơ bộ: {ten.lower()}</h1><p class="sub">Đơn vị: triệu đồng, thấp – cao, chưa VAT. Giá niêm yết trên mạng, xem {CAP_NHAT}. Dùng để lên ngân sách và so báo giá, không phải báo giá của xưởng.</p>
<div class="row"><div style="flex:1.5">{bang('Phần chung' if pa else 'Hạng mục và đơn giá', rows)}{bpa}</div><div style="flex:1.15">{tg}<h2 style="margin-top:5mm">Chưa gồm</h2><ol class="e">{li(chua)}</ol><h2 style="margin-top:5mm">Khi hỏi giá</h2><ol class="e">{li(hoi)}</ol></div>
<div style="flex:.8"><h2>Nguồn đơn giá</h2><ol class="e">{ng}<li><b>*</b> Tự ước tính, chưa có nguồn. Thân tủ không cánh tạm tính 75% giá tủ có cánh</li></ol></div></div></section>'''
DAU, CUOI_H = 'Xin giá tách từng dòng như bảng này, ghi rõ hãng ván và phụ kiện', 'Lấy ít nhất 3 báo giá, chốt sau khi đo thực tế'
XAY, XE = 'Tháo dỡ, xây tô, chống thấm, sơn', 'Vận chuyển xa, chuyển đồ lên cao'
def sheet_td(): return sheet('Khu thay đồ', THAN, ('Đi dây điện, ổ cắm, đèn gương', XAY, XE), (DAU, 'Kính: đã gồm ray, giảm chấn, công lắp chưa; màu đồng và đơn hàng nhỏ có phụ thu không', 'Rèm: đã gồm độ nhún, công may, ray, công lắp chưa', 'Gỗ: cánh cao trên 2 m chống cong bằng cách nào, bảo hành cong vênh bao lâu', 'Tủ T1: đã gồm ray trượt và ray ngăn kéo giảm chấn chưa', CUOI_H), PA)
def sheet_bep(): return sheet('Bếp', BEP, ('Bếp nấu, máy hút mùi, chậu, vòi, tủ lạnh, lò vi sóng, máy lọc nước', 'Bàn ghế ăn', 'Đi dây điện, ổ cắm, cấp thoát nước', XAY, XE), (DAU, 'Hỏi giá đá đã gồm khoét chậu, khoét bếp, bo cạnh chưa', 'Hỏi giá kính ốp đã gồm khoét lỗ ổ điện chưa', CUOI_H))
if __name__ == '__main__':
    print('chung', kh(tong(THAN)))
    for (a, r), t in zip(PA, TDP): print(a, '| riêng', kh(tong(r)), '| cả khu', kh(t), '| đủ', kh(day_du(t), 0), '| cả bếp', kh(cong(t, BP)), '| đủ', kh(day_du(cong(t, BP)), 0))
    print('bếp', kh(BP), kh(day_du(BP), 0))
