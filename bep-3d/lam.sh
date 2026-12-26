#!/bin/bash
# Dựng lại bếp 3D sau khi sửa thiết kế.
#   ./lam.sh nhap [góc,góc]        ảnh nháp cỡ nhỏ vào nhap/ (mặc định: toan-canh,ngan-keo)
#   ./lam.sh nhap-3d               trình xem nháp: nhap/xem-3d.html
#   ./lam.sh hoan-thien            toàn bộ: trình xem, bản vẽ A3, bep.blend, 12 ảnh
#   ./lam.sh hoan-thien góc,góc    như trên nhưng chỉ render lại các ảnh nêu tên
#   ./lam.sh hoan-thien khong-anh  như trên nhưng không render ảnh
# Góc: toan-canh goc-l ngan-keo ngan-chau chinh-dien goc-chau tu-lanh can-canh tu-tren
# Chỉ có ở bản hoàn thiện: toan-canh-mo-tu toan-canh-go toan-canh-trang
set -euo pipefail
cd "$(dirname "$0")"
ANH=(toan-canh toan-canh-mo-tu goc-l ngan-keo ngan-chau chinh-dien goc-chau tu-lanh can-canh tu-tren toan-canh-go toan-canh-trang)   # thứ tự = số đầu tên file
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
loi() { echo "LỖI: $*" >&2; exit 1; }
buoc() { echo "[$((SECONDS/60))p$((SECONDS%60))s] $*"; }
# BEP_PY: Python khác đã có sẵn gói bpy và pillow; mặc định để uv tự lo
py() { if [ -n "${BEP_PY:-}" ]; then "$BEP_PY" -B "$@"; else uv run -q --no-project --python 3.13 --with bpy==5.3.1 --with pillow==13.0.0 python -B "$@"; fi; }
# chạy im lặng, hỏng thì in phần cuối nhật ký
chay() { local ten=$1; shift; "$@" > "$LOG/$ten.log" 2>&1 || { tail -25 "$LOG/$ten.log" >&2; loi "bước $ten hỏng"; }; }
goi() { # goi <thư mục đầu vào> <file ra>
  [ -d viewer/node_modules/three ] || chay npm npm ci --prefix viewer --no-audit --no-fund
  chay trinh-xem node viewer/build.mjs "$1" viewer/node_modules "$2"
}
kiem() { local a t; for a in ${1//,/ }; do t=0; for g in "${@:2}"; do [ "$a" = "$g" ] && t=1; done; [ $t = 1 ] || loi "không có góc '$a'. Chọn trong: ${*:2}"; done; }
render() { # render <thư mục ra> <tên ảnh> <tỷ lệ> <số mẫu>
  local v=$2 them=()
  case $2 in
    toan-canh-mo-tu) v=toan-canh; them=(--open 1 --tag=-mo-tu);;
    toan-canh-go) v=toan-canh; them=(--scheme go --tag=-go);;
    toan-canh-trang) v=toan-canh; them=(--scheme trang --tag=-trang);;
  esac
  chay "anh-$2" py src/render.py "$1" --views "$v" --scale "$3" --samples "$4" ${them[@]+"${them[@]}"}
  [ -s "$1/$2.png" ] || loi "không thấy ảnh $2"
}

lenh=${1:-}; chon=${2:-}
[ $# -le 2 ] || loi "các góc viết liền, cách nhau bằng dấu phẩy, không có dấu cách"
case $lenh in nhap|nhap-3d|hoan-thien) ;; *) sed -n '2,9p' "$0" | cut -c3-; exit 1;; esac
TMP=$(mktemp -d); LOG=$TMP/log; mkdir -p "$LOG"; trap 'rm -rf "$TMP"' EXIT

case $lenh in
nhap)
  chon=${chon:-toan-canh,ngan-keo}; kiem "$chon" "${ANH[@]:0:1}" "${ANH[@]:2:8}"
  mkdir -p nhap; chay anh py src/render.py "$TMP/anh" --views "$chon" --scale .5 --samples 32
  for a in ${chon//,/ }; do mv "$TMP/anh/$a.png" nhap/; echo "nhap/$a.png"; done;;
nhap-3d)
  [ -z "$chon" ] || loi "nhap-3d không nhận thêm góc"
  buoc "Tính ánh sáng bản nháp"; chay anh-sang py src/bake.py "$TMP/out" --size 4096 --samples 24
  mkdir -p nhap; goi "$TMP/out" "$TMP/xem-3d.html"; mv "$TMP/xem-3d.html" nhap/; echo "nhap/xem-3d.html";;
hoan-thien)
  case $chon in '') ds=("${ANH[@]}");; khong-anh) ds=();; *) kiem "$chon" "${ANH[@]}"; IFS=, read -ra ds <<< "$chon";; esac
  # làm hết trong thư mục tạm, xong tất cả mới thay file thật: hỏng giữa chừng thì bản cũ còn nguyên
  buoc "Tính ánh sáng"; chay anh-sang py src/bake.py "$TMP/out" --size 4096 --samples 160
  buoc "Trình xem, bản vẽ, file Blender"; goi "$TMP/out" "$TMP/xem-3d.html"
  chay blend py src/save_blend.py "$TMP/bep.blend"; chay ban-ve py src/drawing.py "$TMP/ban-ve.html"
  if [ -x "$CHROME" ]; then
    chay pdf "$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir="$TMP/chrome" --no-pdf-header-footer --print-to-pdf="$TMP/ban-ve-tu-duoi.pdf" "file://$TMP/ban-ve.html"
    [ -s "$TMP/ban-ve-tu-duoi.pdf" ] || loi "Chrome không in được bản vẽ"
  else echo "CHÚ Ý: không thấy Chrome, bản vẽ PDF giữ bản cũ"; fi
  n=0; for a in ${ds[@]+"${ds[@]}"}; do n=$((n+1)); buoc "Ảnh $n/${#ds[@]}: $a"; render "$TMP/anh" "$a" 1 160; done
  mkdir -p out anh-render
  for f in bep.glb lightmap.jpg meta.json; do [ -s "$TMP/out/$f" ] || loi "thiếu $f"; done
  mv "$TMP/out/bep.glb" "$TMP/out/lightmap.jpg" "$TMP/out/meta.json" out/; mv "$TMP/xem-3d.html" "$TMP/bep.blend" .
  [ ! -s "$TMP/ban-ve-tu-duoi.pdf" ] || mv "$TMP/ban-ve-tu-duoi.pdf" .
  for i in "${!ANH[@]}"; do a=${ANH[$i]}; [ ! -s "$TMP/anh/$a.png" ] || mv "$TMP/anh/$a.png" "anh-render/$(printf %02d $((i+1)))-$a.png"; done
  buoc "Xong";;
esac
