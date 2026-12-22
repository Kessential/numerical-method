# Phương trình vi phân với điều kiện đầu

Câu 32–39; code độc lập `interpolation/phuong_trinh_vi_phan.py`. Đầu vào tổng quát nhận JSON, hoặc gọi hàm Python với vế phải bất kỳ. `giai_ode` trả hai mảng NumPy `t`, `y`.

| Mục đích | Biến thể | Chi phí một bước, chiều $d$ |
|---|---|---|
| Cấp một, chi phí thấp | Euler hiện | một lần tính $F$ |
| Cần ổn định trên bài cứng | Euler ẩn hoặc hình thang | giải hệ Newton, khoảng $O(d^3)$ mỗi lượt |
| Độ chính xác bậc 2, 3, 4 | RK2, RK3, RK4 | 2, 3, 4 lần tính $F$ |
| Tái sử dụng giá trị $F$ trước đó | dự báo–hiệu chỉnh Adams | hai lần tính $F$ sau khởi động |

## 1. Hạ cấp và kiểm tra chung

**Input:** $U'=F(t,U)$, $U(t_0)=U_0$, $[t_0,T]$, $h>0$; hoặc phương trình $y^{(m)}=f(t,y,\ldots,y^{(m-1)})$.

**Output:** nghiệm tại mọi nút lưới hoặc thông báo bước không giải được.

**Bước 0 — Xử lý dữ liệu:** đọc JSON hoặc tham số; kiểm tra các số hữu hạn, vector đầu không rỗng, $t_0\le T$, $(T-t_0)/h$ nguyên. Kiểm tra $F$ trả đúng số thành phần và hữu hạn tại mọi lần tính. Không tự thay $h$ khi phương pháp mất ổn định.

**Bước 1 — Hạ cấp:** nếu phương trình cấp $m$, đặt $U:=(y,y',\ldots,y^{(m-1)})$, $F:=(U_1,\ldots,U_{m-1},f(t,U))$. Hệ 1–3 chiều giữ nguyên.

**Bước 2 — Khởi tạo:** $n:=(T-t_0)/h$, $t_i:=t_0+ih$; gán $U_0$; chọn biến thể dưới đây.

## 2. Euler hiện, Euler ẩn và hình thang

**Input:** dữ liệu đã kiểm tra ở mục 1; $\theta=0,1,1/2$ tương ứng ba phương pháp.

**Output:** mảng nghiệm tại mọi nút.

**Bước 0 — Xử lý dữ liệu:** thực hiện mục 1, kiểm tra lựa chọn $\theta$.

**Bước 1 — Lặp bước:** với $i=0,\ldots,n-1$, tính $F_i:=F(t_i,U_i)$, dự đoán $Z:=U_i+hF_i$.

**Bước 2 — Cập nhật:** nếu $\theta=0$, đặt $U_{i+1}:=Z$. Nếu $\theta>0$, giải

$$R(Z):=Z-U_i-h[(1-\theta)F_i+\theta F(t_{i+1},Z)]=0.$$

Newton: lập Jacobi sai phân, giải $J_R\delta=-R$, giảm độ dài bước nếu phần dư không giảm. Dừng khi phần dư tương đối theo từng thành phần không quá $10^{-11}$. Dùng ngưỡng theo từng thành phần để không làm mất nghiệm suy giảm rất nhỏ như Câu 33a.

**Bước 3 — Không hội tụ:** quá 25 lượt Newton, không tìm được bước giảm sau 14 lần chia đôi, Jacobi suy biến hoặc giá trị không hữu hạn: dừng, báo phương pháp, chỉ số và thời gian lỗi.

**Bước 4 — Kết thúc:** ghi $U_{i+1}$ và tiếp tục; trả về toàn bộ nghiệm. Euler hiện/ẩn bậc 1, hình thang bậc 2 với giả thiết trơn và ổn định thích hợp.

## 3. Runge–Kutta hiện

**Input:** dữ liệu mục 1 và bảng Butcher $(c,A,b)$. **Output:** nghiệm tại mọi nút.

**Bước 0 — Xử lý dữ liệu:** như mục 1; chọn một trong năm bảng dưới.

**Bước 1 — Nấc:** ở bước $i$, lặp $j=1,\ldots,s$:

$$k_j:=F\left(t_i+c_jh,U_i+h\sum_{\ell<j}a_{j\ell}k_\ell\right).$$

**Bước 2 — Cập nhật:** $U_{i+1}:=U_i+h\sum_jb_jk_j$.

**Bước 3 — Kết thúc:** trả về các nút; nếu xuất hiện số không hữu hạn thì báo bước lỗi.

| Bảng | $c$ | Các hàng khác rỗng của $A$ | $b$ |
|---|---|---|---|
| RK2 điểm giữa | $(0,1/2)$ | $(1/2)$ | $(0,1)$ |
| RK2 C34 | $(0,2/3)$ | $(2/3)$ | $(1/4,3/4)$ |
| RK3 Kutta | $(0,1/2,1)$ | $(1/2),(-1,2)$ | $(1/6,2/3,1/6)$ |
| RK3 C35 | $(0,1/3,2/3)$ | $(1/3),(0,2/3)$ | $(1/4,0,3/4)$ |
| RK4 | $(0,1/2,1/2,1)$ | $(1/2),(0,1/2),(0,0,1)$ | $(1/6,1/3,1/3,1/6)$ |

## 4. Dự báo–hiệu chỉnh Adams

**Input:** dữ liệu mục 1, số mốc cũ $s\in\{2,3,4,5\}$. **Output:** nghiệm tại mọi nút.

**Bước 0 — Xử lý dữ liệu:** như mục 1, kiểm tra $s$; quy ước AM$_s$ dùng $s$ mốc cũ và một mốc mới (bậc $s+1$), tránh nhầm với cách đặt tên theo bậc.

**Bước 1 — Hệ số:** tích phân cơ sở Lagrange trên $[0,1]$ tại các nút $0,-1,\ldots,1-s$ để lấy $\beta$; thêm nút $1$ ở đầu để lấy $\gamma$. Tính bằng phân số và lưu lại.

**Bước 2 — Khởi động:** dùng RK4 cho $s-1$ bước đầu. Với $s=5$, kết hợp một bước và hai nửa bước bằng Richardson để sai số tại các giá trị khởi đầu đạt $O(h^6)$.

**Bước 3 — Dự báo:** $\widehat U_{i+1}:=U_i+h\sum_{j=0}^{s-1}\beta_jF_{i-j}$.

**Bước 4 — Hiệu chỉnh:** tính $\widehat F_{i+1}:=F(t_{i+1},\widehat U_{i+1})$ rồi

$$U_{i+1}:=U_i+h\left(\gamma_0\widehat F_{i+1}+\sum_{j=0}^{s-1}\gamma_{j+1}F_{i-j}\right).$$

Tính lại $F_{i+1}:=F(t_{i+1},U_{i+1})$, cập nhật tối đa $s$ giá trị lịch sử.

**Bước 5 — Kết thúc:** trả về nghiệm. Đây là một lượt PECE, không phải giải chính xác phương trình AM ẩn. Giá trị không hữu hạn thì dừng và báo bước lỗi; bước $h$ nhỏ hơn chỉ được dùng trong một lần đối chiếu riêng, có nhãn rõ.
