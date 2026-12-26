# CLAUDE.md

Hồ sơ cải tạo nhà phố 3,5 × 28,5 m: mặt bằng, nội thất (thay đồ, bếp) và bếp 3D. Mọi thứ sinh ra từ mã Python/JS rồi đưa lên GitHub Pages từ nhánh `main`, thư mục gốc.

Trả lời, chú thích trong mã và nội dung trang: tiếng Việt, ngắn gọn. Commit message: tiếng Anh.

## Riêng tư

- Repo **công khai**, push lên `main` là trang web cập nhật ngay. Chỉ commit và push khi được yêu cầu.
- `khai trien bep.pdf` và `MATBANG CAI TAO Nha Pho 13-10.pdf` (bản vẽ của kiến trúc sư) **chỉ giữ trên máy**. Không commit, không `git add -f`, không đưa ảnh chụp trang của chúng lên.
- Lịch sử từng được viết lại để gỡ hai file này. Không push hay gộp nhánh, bundle, checkpoint từ lịch sử cũ.
- Trước khi commit file nhị phân (`.blend`, PDF, ảnh), kiểm tra không dính đường dẫn máy hay thông tin cá nhân.

## Cấu trúc

| Thư mục | Nội dung | Nguồn số liệu |
|---|---|---|
| `THONG-TIN-NHA.md` | Tóm tắt hồ sơ kiến trúc sư, điểm chưa rõ, quyết định thiết kế. **Đọc trước tiên.** | sửa tay |
| `floor-plan/` | Mặt bằng 2 tầng | `plan.py` |
| `nha-3d/` | Cả nhà bằng three.js: cắt tầng, cắt dọc, đi bộ trong nhà; chi tiết ở `nha-3d/README.md` | `spec.py` (đọc thêm từ `floor-plan/plan.py`, `noi-that/spec.py`, `bep-3d/src/spec.py`) |
| `noi-that/` | Bản vẽ, phối cảnh, dự toán khu thay đồ và bếp | `spec.py`, đơn giá ở `gia.py` |
| `bep-3d/` | Mô hình bếp, ảnh render, trình xem 3D; chi tiết ở `bep-3d/README.md` | `src/spec.py` |
| `bep-3d/phuong-an-1/` | Bếp đúng bản vẽ gốc, giữ để đối chiếu, không sửa | |
| `index.html`, `trang-chu/` | Trang chủ và ảnh đại diện | sửa tay |

Không sửa tay file được sinh ra: `floor-plan/*.svg`, `floor-plan/floor-plan.html`, `noi-that/thay-do.html`, `noi-that/bep.html`, `bep-3d/xem-3d.html`, `bep-3d/out/`, `nha-3d/xem-nha.html`. Sửa nguồn rồi dựng lại.

## Dựng lại

```sh
python3 floor-plan/build.py      # svg + floor-plan.html
python3 noi-that/build.py        # thay-do.html + bep.html, kèm dự toán
node nha-3d/build.mjs <node_modules>   # xem-nha.html; chạy lại khi sửa plan.py hoặc một trong các spec.py
uv run --python 3.13 --with bpy python -B noi-that/render_thay_do.py bep-3d [scale] [samples]
```

- Các file `*-A3.pdf` không tự sinh: mở HTML bằng Chrome rồi in ra PDF khổ A3, tỷ lệ 100%.
- Bếp 3D: khi còn đang chỉnh, chạy `bep-3d/lam.sh nhap` (ảnh) hoặc `nhap-3d` (trình xem); chốt rồi mới chạy `bep-3d/lam.sh hoan-thien`. Chi tiết ở `bep-3d/README.md`. `out/bep.glb` và `out/lightmap.jpg` phải từ cùng một lần chạy `bake.py`; đổi hình học thì bake lại rồi mới build trình xem.
- `render_thay_do.py` dùng chung `core.py`, `materials.py` và texture của `bep-3d`: sửa các file đó thì kiểm tra cả khu thay đồ.

## Quy ước

- Đơn vị mm. Trái/phải tính theo hướng từ cổng đi vào.
- Mỗi thư mục có hệ trục riêng, ghi ở đầu file spec. Bếp 3D: X dọc tường bếp chính, Y lên cao, Z ra phòng.
- Ghi rõ nguồn mỗi số. Trong `bep-3d/src/spec.py`: `DRAWN` (ghi trên bản vẽ), `SCALED` (đo từ hình), `ASSUMED` (giả định). Không trình bày số giả định như số đo.
- Giá trong `gia.py` phải có nguồn, hoặc đánh dấu `*` nếu tự ước tính. Bảng dự toán trong `THONG-TIN-NHA.md` sửa tay theo.

## Quyết định thiết kế bếp

- Tông gỗ trung tính, trắng sáng.
- Tủ dưới là ngăn kéo có ray mở hết, chia theo công năng, để nhìn và lấy đồ từ trên xuống.
- Góc L: hai cánh mở từ góc ra, bản lề 155°, không trụ giữa.

## Còn lệch, chưa chốt

- `noi-that/bep.html` và dự toán vẫn theo tủ dưới cũ, chưa khớp phương án 2 trong `bep-3d/`.
- Tủ kho: `bep-3d` vẽ 480 theo bản gốc; `floor-plan` và `noi-that` dùng 450 để vừa tường 4200.
- Chưa chốt: bếp gas hay bếp từ, chỗ đặt bình gas, máy lọc nước dưới chậu, mặt trước tủ T2 khu thay đồ, model thiết bị.
