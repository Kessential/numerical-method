# Tích phân số

Ứng với Câu 27–30. Code: `interpolation/tich_phan_so.py`. Các $n$ khoảng có bước $h=(b-a)/n$.

| Mục đích | Biến thể | Chi phí |
|---|---|---|
| Hàm số có chặn đạo hàm | mục 1 và 2, chọn thẳng $n$ từ sai số | $O(n)$ |
| Hàm số chưa có chặn đạo hàm | gấp đôi lưới, ước lượng Richardson | $O(n)$ trên lưới cuối |
| Bảng số liệu | mục 4 | $O(N)$ với bậc khối cố định |
| Hệ số Newton–Cotes | mục 3, tính hữu tỷ và lưu lại | $O(n^3)$ |

## 1. Công thức ghép

**Input:** hàm $f$, đoạn $[a,b]$, số khoảng $n\ge1$, phương pháp. **Output:** $I_h$.

**Bước 0 — Xử lý dữ liệu:** kiểm tra $a<b$ hữu hạn, $n$ nguyên dương; Simpson cần $n$ chẵn. Bất kỳ giá trị hàm nào không hữu hạn thì dừng và báo vị trí.

**Bước 1 — Chia lưới:** $h:=(b-a)/n$, $x_i:=a+ih$.

**Bước 2 — Tính tổng:**

$$M_h:=h\sum_{i=0}^{n-1}f(x_i+h/2),$$
$$T_h:=h\left(\frac{f(a)+f(b)}2+\sum_{i=1}^{n-1}f(x_i)\right),$$
$$S_h:=\frac h3\left(f(a)+f(b)+4\sum_{i\text{ lẻ}}f(x_i)+2\sum_{i\text{ chẵn},\ 0<i<n}f(x_i)\right).$$

**Bước 3 — Kết thúc:** trả về công thức được chọn. Dùng tổng bù `math.fsum`.

## 2. Chọn lưới theo sai số

**Input:** $f,a,b,\varepsilon>0$, phương pháp; chặn $M_2\ge\max|f''|$ hoặc $M_4\ge\max|f^{(4)}|$ nếu có; số lần lặp tối đa $N\ge1$.

**Output:** giá trị, sai số hoặc ước lượng, số khoảng; cờ đạt tiêu chuẩn dừng.

**Bước 0 — Xử lý dữ liệu:** như mục 1; kiểm tra $\varepsilon$ hữu hạn dương, $M_r$ hữu hạn không âm, $N$ nguyên dương.

**Bước 1 — Có chặn đạo hàm:** dùng

$$|I-M_h|\le\frac{(b-a)M_2h^2}{24},\quad |I-T_h|\le\frac{(b-a)M_2h^2}{12},\quad |I-S_h|\le\frac{(b-a)M_4h^4}{180}.$$

Chọn $n:=\lceil[(b-a)^{r+1}M_r/(C\varepsilon)]^{1/r}\rceil$; tăng tới số chẵn ít nhất $2$ cho Simpson. Tính theo mục 1, trả về giá trị và chặn tương ứng.

**Bước 2 — Không có chặn:** khởi tạo $n:=1$ (Simpson: $2$), tính $I_n$. Lặp tối đa $N$ lần: tính $I_{2n}$, $E:=|I_{2n}-I_n|/(2^r-1)$, với $r=2$ hoặc $4$; cập nhật $n:=2n$, $I_n:=I_{2n}$; nếu $E\le\varepsilon$ thì trả về, ghi rõ **ước lượng Richardson**.

**Bước 3 — Không hội tụ:** hết $N$ lần thì báo không hội tụ, trả giá trị cuối để tham khảo. Richardson chỉ có ý nghĩa trong miền sai số tiệm cận, không bảo đảm cho hàm tùy ý.

## 3. Hệ số Newton–Cotes đóng

**Input:** bậc $n\ge1$ (code giới hạn $n\le20$). **Output:** $A_0,\ldots,A_n$ dạng phân số, $I\approx h\sum_jA_jf(a+jh)$ trên $[a,a+nh]$.

**Bước 0 — Xử lý dữ liệu:** kiểm tra $n$ nguyên trong miền cho phép.

**Bước 1 — Cơ sở:** với từng $j=0,\ldots,n$, nhân các nhân tử $(t-k)/(j-k)$, $k\ne j$, để được $L_j(t)=\sum_\ell c_\ell t^\ell$.

**Bước 2 — Tích phân:** $A_j:=\sum_\ell c_\ell n^{\ell+1}/(\ell+1)$. Tính bằng phân số hữu tỷ để tránh triệt tiêu khi khai triển.

**Bước 3 — Kiểm tra:** $\sum_jA_j=n$, đối xứng $A_j=A_{n-j}$, mômen $\sum_jA_jj^q=n^{q+1}/(q+1)$ đến bậc chính xác.

**Bước 4 — Kết thúc:** trả về vector trọng số. Bậc chính xác là $n+1$ khi $n$ chẵn và $n$ khi $n$ lẻ.

## 4. Tích phân bảng dữ liệu

**Input:** bảng $x,y$, phương pháp, bậc khối Newton–Cotes. **Output:** tổng tích phân và từng khối đóng góp.

**Bước 0 — Xử lý dữ liệu:** đọc CSV/TXT/XLSX, chuẩn hóa số, loại cặp hỏng và báo dòng; gộp mốc trùng, sắp $x$ tăng. Hình thang cho phép mốc không đều; các công thức còn lại cần cách đều. Điểm giữa và Simpson cần số khoảng chẵn.

**Bước 1 — Chia khối:** hình thang dùng từng khoảng; điểm giữa dùng $[x_{2j},x_{2j+2}]$ với giá trị ở $x_{2j+1}$; Simpson dùng ba mốc liên tiếp. Newton–Cotes dùng $n+1$ mốc mỗi khối, đoạn dư dùng bậc thấp hơn và phải báo rõ.

**Bước 2 — Cộng:** tính từng đóng góp và cộng bằng `math.fsum`.

**Bước 3 — Ước lượng:** nếu lưới lấy cách một mốc giữ đúng hai đầu và cùng cách chia khối, dùng Richardson. Không đủ điều kiện thì báo không có ước lượng hai lưới cùng quy tắc. Không coi số liệu rời rạc là đủ để chặn sai số cho hàm thật.

**Bước 4 — Kết thúc:** trả về tích phân, toàn bộ khối và thông báo về sai số.
