# Bếp 3D

Dựng từ `khai trien bep.pdf` (mặt bằng + 2 mặt đứng). Đây là **phương án 2**: tủ dưới chuyển sang ngăn kéo có ray, góc L có hai cánh mở từ góc ra. Phần còn lại của bếp giữ đúng bản vẽ. Bản dựng đúng nguyên bản vẽ nằm trong `phuong-an-1/`.

| Mở gì | Để làm gì |
|---|---|
| `xem-3d.html` | Mở bằng Chrome trên máy tính. Xoay, kéo ngăn, mở cánh, xem kích thước, đổi tông gỗ. Không cần mạng. |
| `ban-ve-tu-duoi.pdf` | Bản vẽ A3 tỷ lệ 1:20 của tủ dưới: mặt bằng, mặt đứng, mặt cắt, bảng ngăn kéo, ghi chú cho thợ |
| `anh-render/` | 12 ảnh hoàn thiện |
| `bep.blend` | File Blender (5.3 trở lên) để sửa hoặc render lại. Khung hình 1 đến 9 trên thanh thời gian là 9 góc nhìn |
| `out/bep.glb` | Mô hình cho phần mềm 3D khác |

## Tủ dưới, phương án 2

Đường chia theo phương ngang giữ như bản vẽ, trừ nẹp 100 ở góc: nẹp này nhập vào cánh phải (450 + 100 = 550). Chiều cao mặt ngăn kéo là đề xuất mới.

| Tủ | Mặt | Để đồ |
|---|---|---|
| Góc L | hai cánh 550 và 400, cao 700, mở 155° | nồi lớn trên mâm xoay 3/4, khay và thớt dựng |
| 450 cạnh góc | 3 ngăn: 200, 205, 265 | muỗng đũa, dao; chén dĩa; hộp thực phẩm |
| 900 dưới bếp | 3 ngăn: 200, 205, 265 | vá sạn; chảo, nắp; nồi |
| 450 cạnh tủ kho | 2 ngăn: 405, 265 | dầu, nước mắm, gia vị; gạo, đồ khô |
| 900 dưới chậu | 2 ngăn: 405 (khoét chữ U), 265 | nước rửa chén, khăn; thau, rổ |
| 400 cuối nhánh chậu | 1 mặt kéo cao 700 | ba thùng rác phân loại, túi rác |

## Sửa và dựng lại

Kích thước nằm trong `src/spec.py` (tủ dưới: mục PHƯƠNG ÁN 2, dựng hình ở `src/base.py`, đồ trong tủ ở `src/contents.py`), mỗi số ghi rõ nguồn: `DRAWN` (ghi trên bản vẽ), `SCALED` (đo từ hình vẽ), `ASSUMED` (giả định, bản vẽ không nói).

```sh
./lam.sh nhap                    # 2 ảnh nháp vào nhap/; chọn góc khác: ./lam.sh nhap goc-l,ngan-chau
./lam.sh nhap-3d                 # trình xem nháp: nhap/xem-3d.html
./lam.sh hoan-thien              # làm lại tất cả: trình xem, bản vẽ A3, bep.blend, 12 ảnh
./lam.sh hoan-thien ngan-chau    # như trên nhưng chỉ render lại ảnh nêu tên
./lam.sh hoan-thien khong-anh    # như trên nhưng không render ảnh
```

Bản nháp chỉ ghi vào `nhap/` (không commit). Bản hoàn thiện làm trong thư mục tạm, xong hết mới thay file thật.

Cần [uv](https://docs.astral.sh/uv/) (tự tải Python và `bpy` 5.3.1, Pillow ở lần chạy đầu, khá lâu), Node và Chrome. Đã có sẵn Python kèm hai gói này thì đặt `BEP_PY=<đường dẫn python>`. Muốn chạy riêng từng bước thì xem các lệnh trong `lam.sh`.

`out/bep.glb` và `out/lightmap.jpg` phải lấy từ cùng một lần chạy `bake.py`.

## Nguồn

Vân gỗ và đồ trang trí: [Poly Haven](https://polyhaven.com), giấy phép CC0 (`silver_oak_veneer_01` và các mẫu trong `models/`).
Trình xem dùng [three.js](https://threejs.org) (MIT).
