# Phương trình nhiệt một chiều

Câu 42; code độc lập `interpolation/phuong_trinh_nhiet.py`.

## 1. Euler ẩn và sai phân giữa

**Input:** $u_t-u_{xx}=f(t,x)$, $u(0,x)=u_0(x)$, biên Dirichlet $g_L(t),g_R(t)$; $x\in[a,b]$, $t\in[0,T]$, bước danh định $h,\tau>0$.

**Output:** toàn bộ lưới nghiệm, bước thực dùng và phần dư lớn nhất.

**Bước 0 — Xử lý dữ liệu:** kiểm tra các số hữu hạn, $a<b$, $T>0$, bước dương; các giá trị đầu, biên, nguồn cần hữu hạn. Chia đều để giữ chính xác các đầu mút, số khoảng là trần của độ dài chia bước danh định nếu không nguyên; báo bước thực. C42a dùng $N=315$, $h=\pi/315$, không tự thay $\pi$ thành $3.14$.

**Bước 1 — Khởi tạo:** $U_i^0:=u_0(x_i)$ ở nút trong; gán hai nút biên theo $g_L(0),g_R(0)$. C42b,c không tương thích tại góc $t=0$: ưu tiên biên ở hai đầu, giữ điều kiện đầu trong miền; ghi rõ không có nghiệm cổ điển liên tục thỏa cả hai dữ kiện ở góc.

**Bước 2 — Ma trận:** $r:=\tau/h^2$, lập ba đường chéo $(-r,1+2r,-r)$; phân tích Thomas **một lần**.

**Bước 3 — Tiến thời gian:** với $k=0,\ldots,K-1$, lập $b_i:=U_i^k+\tau f(t_{k+1},x_i)$; cộng $r g_L(t_{k+1})$ vào đầu và $r g_R(t_{k+1})$ vào cuối. Giải

$$-rU_{i-1}^{k+1}+(1+2r)U_i^{k+1}-rU_{i+1}^{k+1}=b_i.$$

Trong hệ này hai giá trị biên đã được chuyển sang vế phải, chỉ giải các nút trong.

**Bước 4 — Kiểm tra:** tính phần dư từng lớp, dừng và báo nếu nghiệm không hữu hạn.

**Bước 5 — Kết thúc:** trả về toàn bộ $U$, $x,t,h,\tau$ và phần dư. Chi phí $O(NK)$; kết quả đầy đủ có thể xuất bằng `--csv`.

Với dữ liệu trơn, sai số toàn cục là $O(\tau+h^2)$. Hệ số khuếch đại $[1+4r\sin^2(\theta/2)]^{-1}$ cho ổn định vô điều kiện. Lược đồ hiện cần $r\le1/2$, trong khi đề cho $r\approx100$, nên không dùng lược đồ hiện với nguyên bước của đề.
