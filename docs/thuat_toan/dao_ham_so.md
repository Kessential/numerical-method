# Đạo hàm số

Ứng với Câu 24–26. Code độc lập: `interpolation/dao_ham_so.py`.

| Mục đích | Biến thể | Chi phí |
|---|---|---|
| Công thức 4, 5, 6 điểm tại các mốc cách đều | hệ số hữu tỷ từ đạo hàm cơ sở Lagrange | $O(p^2)$ |
| Hệ số tại mốc bất kỳ | hệ mômen chuẩn hóa, mục 1 | $O(p^3)$ |
| Đạo hàm tại mọi mốc của bảng | mục 2, tái sử dụng hệ số trên lưới đều | $O(Np)$ sau khi có hệ số |

## 1. Hệ số công thức $p+1$ điểm

**Input:** các mốc $x_0,ldots,x_p$ phân biệt; điểm $ar x$; cấp $1\le k\le p$.

**Output:** vector NumPy $w$, $f^{(k)}(\bar x)\approx\sum_jw_jy_j$; phần dư hệ mômen.

**Bước 0 — Xử lý dữ liệu:** chuẩn hóa dấu trừ và dấu phẩy thập phân; loại cặp rỗng, chữ, NaN, vô cùng và báo dòng gốc. Mốc trùng cùng giá trị giữ một; khác ít lấy trung bình, chênh lớn khi đọc file giữ đầu và báo. Sắp tăng theo $x$. Kiểm tra còn ít nhất $k+1$ mốc và tham số hữu hạn.

**Bước 1 — Chuẩn hóa:** $s:=\max_j|x_j-\bar x|$, $z_j:=(x_j-\bar x)/s$. Khởi tạo $V_{qj}:=z_j^q$, $q,j=0,\ldots,p$; $b_k:=k!$, các thành phần khác bằng $0$.

**Bước 2 — Giải:** giải $Vc=b$; đặt $w_j:=c_j/s^k$.

**Bước 3 — Kiểm tra:** tính $\|Vc-b\|_\infty$. Hạng sai số đầu xét bằng mômen $\sum_jw_j(x_j-\bar x)^q/q!$, $q>p$; không gọi mômen này là chặn sai số khi chưa có giả thiết đạo hàm.

**Bước 4 — Kết thúc:** trả về $w$ và phần dư. Riêng $k=1$, $\bar x=x_m$, sai số chính xác dạng dư nội suy là

$$f'(x_m)-\sum_jw_jy_j=\frac{f^{(p+1)}(\xi)}{(p+1)!}\prod_{j\ne m}(x_m-x_j).$$

## 2. Đạo hàm tại các mốc trong bảng

**Input:** hai vector $x,y$ tăng dần theo $x$; $p\ge1$; $1\le k\le p$; số mốc ít nhất $p+1$.

**Output:** vector đạo hàm $D$ và chỉ số cửa sổ dùng tại từng mốc.

**Bước 0 — Xử lý dữ liệu:** thực hiện Bước 0 mục 1; kiểm tra kích thước hai vector bằng nhau, đủ mốc, $x$ tăng nghiêm ngặt. Kiểm tra cách đều với ngưỡng $10^{-6}h$.

**Bước 1 — Chọn mốc:** tại $x_i$, tìm vị trí chèn nhị phân rồi mở rộng sang mốc gần hơn đến đủ $p+1$ mốc; hòa khoảng cách chọn bên trái. Ghi $L_i,R_i$.

**Bước 2 — Hệ số:** lưới đều dùng lại bộ hệ số trên nút chuẩn $0,\ldots,p$ tại vị trí $i-L_i$, chia $h^k$; mốc bất kỳ gọi mục 1 cho cửa sổ đã chọn.

**Bước 3 — Tính:** $D_i:=\sum_{j=L_i}^{R_i}w_jy_j$. In đủ bảng các mốc.

**Bước 4 — Kết thúc:** trả về $D$ và các cửa sổ. Bảng số liệu không cho đạo hàm đúng nên chỉ kiểm tra mômen, không tự khẳng định sai số thực.
