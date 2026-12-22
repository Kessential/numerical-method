# Bài toán biên và giá trị riêng

Câu 40–41; code độc lập `interpolation/bai_toan_bien.py`. Điều kiện biên viết $\alpha u+\beta u'=\gamma$, đạo hàm theo hướng $x$ tăng ở cả hai đầu.

## 1. Bài toán biên sai phân bảo toàn

**Input:** $p,q,f$, $[a,b]$, $h$, hai điều kiện biên. **Output:** nghiệm $U_i$ và phần dư hệ đại số.

**Bước 0 — Xử lý dữ liệu:** các số hữu hạn, $a<b$, $h>0$, $(b-a)/h$ nguyên và ít nhất 2 khoảng; $p$ dương trên các nút cần lấy mẫu; $q,f$ hữu hạn; mỗi điều kiện biên có $(\alpha,\beta)\ne(0,0)$.

**Bước 1 — Lưới và thông lượng:** $x_i:=a+ih$, $s_i:=p(x_i+h/2)/h$, $i=0,\ldots,N-1$.

**Bước 2 — Hàng trong:** cho phương trình tương đương $-(pu')'+qu=f$:

$$-s_{i-1}U_{i-1}+(s_{i-1}+s_i+hq_i)U_i-s_iU_{i+1}=hf_i.$$

**Bước 3 — Hàng biên:** Dirichlet ($\beta=0$) thì thế giá trị đã biết và loại ẩn biên. Còn lại dùng nửa ô biên:

$$\left(s_0+\tfrac h2q_0-\frac{p_0\alpha_L}{\beta_L}\right)U_0-s_0U_1=\tfrac h2f_0-\frac{p_0\gamma_L}{\beta_L},$$
$$-s_{N-1}U_{N-1}+\left(s_{N-1}+\tfrac h2q_N+\frac{p_N\alpha_R}{\beta_R}\right)U_N=\tfrac h2f_N+\frac{p_N\gamma_R}{\beta_R}.$$

**Bước 4 — Giải:** khử ba đường chéo có chọn chốt giữa hai hàng kề nhau, lưu thêm một đường chéo trên khi đổi hàng; thế lùi. Chi phí $O(N)$, không lập ma trận đặc.

**Bước 5 — Kiểm tra:** khôi phục các nút Dirichlet, tính $\max|AU-b|$; trả về nghiệm và phần dư. Hệ suy biến hoặc nghiệm không hữu hạn thì báo lỗi.

## 2. Bài toán giá trị riêng

**Input:** $p,q,r$, đoạn, $h$, hai điều kiện biên **thuần nhất**, số cặp cần tìm.

**Output:** các $\lambda_k$ của $(pu')'-qu=\lambda ru$, vector riêng chuẩn hóa và phần dư.

**Bước 0 — Xử lý dữ liệu:** như mục 1; $r_i>0$, $\gamma_L=\gamma_R=0$; số cặp từ $1$ đến số ẩn. Đề C41 thiếu điều kiện biên: phần áp dụng giả thiết giữ toán tử biên từng ý C40 và đưa vế phải về $0$, xét đủ $6\times3$ tổ hợp. Đây là giả thiết bổ sung, không phải dữ kiện nguyên văn.

**Bước 1 — Ma trận:** lập $A$ đối xứng ba đường chéo theo mục 1 với $f=0$, $M_{ii}:=\omega_i r_i$, $\omega_i=h$ ở nút trong và $h/2$ ở đầu chưa bị loại.

**Bước 2 — Chuẩn hóa:** $B:=M^{-1/2}AM^{-1/2}$; $\lambda=-\mu$ với $\mu$ là giá trị riêng của $B$.

**Bước 3 — Chia đôi Sturm:** dùng các đĩa Gershgorin để chặn phổ; ở ngưỡng $z$ tính $d_0:=B_{00}-z$, $d_i:=B_{ii}-z-B_{i,i-1}^2/d_{i-1}$. Số chốt âm xác định số giá trị riêng dưới ngưỡng. Chia đôi tới độ chính xác máy.

**Bước 4 — Vector riêng:** lặp nghịch đảo có dịch, trực giao hóa với các vector đã tìm, chuẩn hóa. Dừng khi phần dư trên toán tử đã chuẩn hóa nhỏ; tối đa 16 lượt, không đạt thì báo không hội tụ.

**Bước 5 — Trả biến:** $U:=M^{-1/2}v$, khôi phục nút Dirichlet bằng $0$, chuẩn $U^TMU=1$. Trả phổ theo thứ tự $\lambda$ giảm dần, phần dư $\max|AU+\lambda MU|$.
