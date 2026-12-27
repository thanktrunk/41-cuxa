# Cả nhà 3D

Dựng bằng three.js từ số liệu mặt bằng và mặt cắt. Mở `xem-nha.html` bằng Chrome, không cần mạng, dưới 1 MB. Mục đích là đọc không gian và góp ý bố cục; ảnh gần giống thật thì render bằng Blender sau khi chốt.

## Sửa và dựng lại

| Tệp | Nội dung |
|---|---|
| `spec.py` | Cao độ, mái, ô cửa, thang, đồ đạc. Mỗi số ghi `DRAWN`, `SCALED` hoặc `ASSUMED`. Kích thước ngang đọc từ `floor-plan/plan.py`, tủ từ `noi-that/spec.py` và `bep-3d/src/spec.py` |
| `src/house.js` | Tường, sàn, trần, mái, thang, cửa |
| `src/furniture.js` | Đồ đạc, bếp, khu thay đồ |
| `src/shade.js` | Vật liệu, bóng góc |
| `src/walk.js` | Đi bộ, va chạm |
| `src/tour.js` | Lộ trình tham quan tự động; đổi tường, đồ đạc thì gõ `__nha.checkTour()` trong console để dò chỗ đi xuyên vật cản |
| `src/main.js` | Góc nhìn, mặt cắt, giao diện |

Cần Node có `three` 0.188, `esbuild` và `@fontsource-variable/archivo`:

```sh
node nha-3d/build.mjs <thư mục node_modules>
```

Trục: X từ cổng vào trong, Y lên cao, Z từ tường trái sang phải.

## Đang giả định

Danh sách cho người xem nằm trong nút "Giả định" của trang (`index.html`); sửa `spec.py` thì sửa luôn danh sách đó. Chưa dựng: khối hộp nằm trên trần gần trục 6 ở mặt cắt (bản vẽ không ghi tên), nét đứt có vẻ là mái cũ, nhà hai bên.

- Tủ kho cạnh tủ lạnh rộng 450 theo `noi-that`, không phải 480 như `bep-3d`, để vừa tường 4200.
- Bàn ăn đặt sát tường trái theo `noi-that`, khác mặt bằng gốc.
