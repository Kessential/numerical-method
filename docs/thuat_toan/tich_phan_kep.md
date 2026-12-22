# Tích phân kép trên hình chữ nhật

Câu 31; code độc lập `interpolation/tich_phan_kep.py`.

## 1. Hình thang và Simpson dạng tích

**Input:** $f(x,y)$, $[a,b]\times[c,d]$, số khoảng $n_x,n_y\ge1$, phương pháp.

**Output:** tích phân gần đúng $Q$.

**Bước 0 — Xử lý dữ liệu:** kiểm tra hai đoạn hữu hạn có độ dài dương; $n_x,n_y$ nguyên dương, cùng chẵn nếu dùng Simpson. Dừng nếu hàm không hữu hạn tại nút cần dùng.

**Bước 1 — Trọng số:** $h_x:=(b-a)/n_x$, $h_y:=(d-c)/n_y$. Hình thang dùng $w=(1/2,1,\ldots,1,1/2)$; Simpson dùng $w=(1,4,2,\ldots,4,1)/3$ ở từng chiều.

**Bước 2 — Tính từng hàng:** với $i=0,\ldots,n_x$, tính $g_i:=w_i\sum_jv_j f(a+ih_x,c+jh_y)$; không cấp phát ma trận hai chiều toàn lưới.

**Bước 3 — Kết quả:** $Q:=h_xh_y\sum_ig_i$. Bộ nhớ $O(n_y)$, thời gian $O(n_xn_y)$.

Với $M_{x,r}:=\max_D|\partial_x^rf|$, $M_{y,r}:=\max_D|\partial_y^rf|$:

$$|I-T|\le\frac{(b-a)(d-c)}{12}(h_x^2M_{x,2}+h_y^2M_{y,2}),$$
$$|I-S|\le\frac{(b-a)(d-c)}{180}(h_x^4M_{x,4}+h_y^4M_{y,4}).$$

## 2. Tự tăng lưới

**Input:** như mục 1; $\varepsilon>0$, số lần tối đa $N\ge1$.

**Output:** $Q$, ước lượng sai số và cờ đạt tiêu chuẩn dừng.

**Bước 0 — Xử lý dữ liệu:** như mục 1, thêm kiểm tra $\varepsilon$ hữu hạn dương, $N$ nguyên dương.

**Bước 1 — Khởi tạo:** $n_x:=n_y:=4$, tính $Q$ theo mục 1.

**Bước 2 — Lặp:** gấp đôi cả hai số khoảng; tính $Q_{\rm mới}$, $E:=|Q_{\rm mới}-Q|/(2^r-1)$ ($r=2$ hình thang, $r=4$ Simpson). Gán $Q:=Q_{\rm mới}$. Nếu $E\le\varepsilon$ thì trả về, ghi rõ $E$ là **ước lượng**.

**Bước 3 — Không hội tụ:** hết $N$ lần thì báo không hội tụ và trả kết quả cuối. Đề Câu 31 không cho lưới hoặc $\varepsilon$; bản áp dụng chọn ngưỡng ước lượng mặc định $10^{-6}$ và cho phép đổi bằng `--eps`.
