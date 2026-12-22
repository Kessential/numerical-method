# Dữ liệu Câu 24–42

Các bảng CSV dùng dấu `;`, mỗi dòng có hai cột `x;y`, chỉ số toán học bắt đầu từ 0 sau hàng tiêu đề.

| File | Nguồn / mục đích |
|---|---|
| `dao_ham_cau25.csv` | Cột A,B, sheet đầu của `data Câu 19.xlsx`, giữ 141 cặp số; dùng cho C25 |
| `tich_phan_cau19.csv` | Cùng bảng C19; C28a lấy 41 mốc đầu, C28b lấy 61 mốc đầu |
| `tich_phan_cau11.csv` | Cột A,B, sheet đầu của `data Câu 11.xlsx`, 141 cặp số; bỏ ô tham số ngoài bảng |
| `tich_phan_gk20251.csv` | Cột A,B, sheet đầu của `de_20251/20251GKtest1.xlsx`, 104 cặp số |
| `dao_ham_ban.csv`, `tich_phan_ban.csv` | Mốc đảo thứ tự, dấu trừ Unicode, dấu phẩy thập phân, trùng gần nhau, NaN, vô cùng và chữ |
| `ode_vd.json` | Hệ tổng quát $y'=v$, $v'=-y$, điều kiện đầu $(1,-1)$; RK4 |
| `bien_vd.json` | $-u''=2$ trên $[0,1]$, Dirichlet bằng 0; nghiệm đúng $u=x(1-x)$ |
| `nhiet_vd.json` | Phương trình nhiệt trên $[0,1]$ với $u_0=\sin(\pi x)$, biên 0 |
| `tich_phan_kep_vd.json` | $f=xy$ trên $[0,1]\times[0,2]$, tích phân đúng bằng 1 |
| `*_ban.json` | Kiểm tra tham số sai, bước không dương, $p$ không dương hoặc hàm không xác định |

Các biểu thức JSON chỉ nhận phép toán số học, các hàm `sin`, `cos`, `tan`, `exp`, `log`/`ln`, `sqrt`, `abs` và các biến đã khai báo. Không dùng thuộc tính, import hay chỉ số Python trong biểu thức.

Trong JSON bài toán biên, `trai` và `phai` có dạng `[alpha,beta,gamma]` cho điều kiện `alpha*u + beta*u' = gamma`, đạo hàm theo chiều x tăng ở cả hai đầu. Bài toán giá trị riêng phải cho `gamma=0`.

Các file gốc XLSX được giữ nguyên. CSV ghi số với 12 chữ số có nghĩa, đủ giữ các số liệu đề; kiểm thử đối chiếu trực tiếp lại bảng XLSX.
