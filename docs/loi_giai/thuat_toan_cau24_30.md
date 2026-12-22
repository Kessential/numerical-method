# THUẬT TOÁN BÀI 1: ĐẠO HÀM VÀ TÍCH PHÂN SỐ (CÂU 24–30)

`:=` là gán; "lỗi" là báo lỗi và dừng thuật toán. Thuật toán nào gọi thuật toán khác thì gọi bằng tên. Lời giải áp dụng: `loi_giai_bai_tap.pdf`.

| STT | Thuật toán | Câu | Áp dụng |
|---|---|---|---|
| 1 | HeSoDaoHam | 26 | Câu 24: HeSoDaoHam$(p,m)$ với $p=3;4;5$, $m=\overline{0,p}$. Câu 25: gọi trong DaoHamBang. |
| 2 | DaoHamBang | 25 | Câu 25: DaoHamBang$(x,y,p)$ với `data Câu 19.xlsx`, $p=3;4;5$. |
| 3 | CongThucGhep | 29a | Câu 27: gọi trong TichPhanHam. |
| 4 | TichPhanHam | 29a | Câu 27: TichPhanHam$(f,a,b,\varepsilon,PP)$ với $PP$ là điểm giữa, hình thang, Simpson; ý a, b, c, d. |
| 5 | HeSoNewtonCotes | 30 | Câu 28: gọi trong TichPhanBang với $n=4;5;6$. |
| 6 | TichPhanBang | 29b | Câu 28: TichPhanBang$(x,g,PP)$; ý a: $g_i=y_i$, $i=\overline{0,40}$; ý b: $g_i=x_iy_i+\sqrt{x_i}$, $i=\overline{0,60}$; $PP$ là điểm giữa, hình thang, Simpson, Newton–Cotes $\nu=4;5;6$; dữ liệu Câu 19, Câu 11, GK20251. |

---

## ĐẠO HÀM SỐ

### 1. HeSoDaoHam (Câu 26)

**Thuật toán HeSoDaoHam$(p,m)$**

**Input:** số nguyên $p$, chỉ số mốc $m$.  
**Output:** vector $A=[A_0,A_1,\dots,A_p]$ của $f'(x_{k+m})\approx\dfrac1h\sum_{i=0}^{p}A_i\,y_{k+i}$ (mốc cách đều bước $h$).

- **Bước 0 (xử lý dữ liệu):** Nếu $p<1$ hoặc $m\notin\{0,1,\dots,p\}$: lỗi.
- **Bước 1:** Lặp $i=0,\dots,p$:
  - nếu $i=m$: $A_i:=\displaystyle\sum_{j=0,\,j\ne m}^{p}\frac1{m-j}$;
  - ngược lại: $A_i:=\dfrac{\prod_{j=0,\,j\ne i,\,j\ne m}^{p}(m-j)}{\prod_{j=0,\,j\ne i}^{p}(i-j)}$.
- **Bước 2:** Trả về $A$.

**Công thức dùng kết quả:** $f'(x_{k+m})\approx\frac1hAY^T$, $Y=[y_k,\dots,y_{k+p}]$; sai số $R=(-1)^{p-m}\frac{m!\,(p-m)!}{(p+1)!}h^pf^{(p+1)}(\xi)$.

**Áp dụng:** Câu 24: HeSoDaoHam$(p,m)$ với $p=3;4;5$, $m=\overline{0,p}$. Câu 25: gọi trong DaoHamBang.

### 2. DaoHamBang (Câu 25)

**Thuật toán DaoHamBang$(x,y,p)$**

**Input:** vector $x,y$ ($n+1$ mốc cách đều), số nguyên $p$.  
**Output:** vector $D=[D_0,\dots,D_n]$, $D_i\approx f'(x_i)$.

- **Bước 0 (xử lý dữ liệu):** Sắp các mốc tăng theo $x$; $h:=\dfrac{x_n-x_0}n$. Nếu $p<1$, $n<p$ hoặc có $i$ để $\lvert x_{i+1}-x_i-h\rvert>10^{-6}h$: lỗi.
- **Bước 1:** Lặp $m=0,\dots,p$: $A^{(m)}:=$ HeSoDaoHam$(p,m)$.
- **Bước 2:** Lặp $i=0,\dots,n$:
  - $k:=\min\{\max\{i-\lceil p/2\rceil,\,0\},\,n-p\}$, $m:=i-k$;
  - $Y:=[y_k,\dots,y_{k+p}]$, $D_i:=\dfrac1hA^{(m)}Y^T$.
- **Bước 3:** Trả về $D$.

**Áp dụng:** Câu 25: DaoHamBang$(x,y,p)$ với `data Câu 19.xlsx`, $p=3;4;5$.

---

## TÍCH PHÂN CỦA HÀM SỐ

### 3. CongThucGhep (Câu 29a)

**Thuật toán CongThucGhep$(f,a,b,n,PP)$**

**Input:** hàm $f$; đoạn $[a,b]$; số khoảng $n$; phương pháp $PP$.  
**Output:** giá trị gần đúng $I_n$.

- **Bước 0 (xử lý dữ liệu):** Nếu $a\ge b$ hoặc $n<1$: lỗi. Nếu $PP$ là Simpson và $n$ lẻ: lỗi.
- **Bước 1:** $h:=\dfrac{b-a}n$.
- **Bước 2:** Tính theo $PP$:
  - điểm giữa: $S:=0$; lặp $i=0,\dots,n-1$: $S:=S+f\big(a+(i+\frac12)h\big)$; $I_n:=hS$;
  - hình thang: $S:=\frac{f(a)+f(b)}2$; lặp $i=1,\dots,n-1$: $S:=S+f(a+ih)$; $I_n:=hS$;
  - Simpson: $S:=f(a)+f(b)$; lặp $i=1,\dots,n-1$: nếu $i$ lẻ thì $S:=S+4f(a+ih)$, ngược lại $S:=S+2f(a+ih)$; $I_n:=\frac h3S$.
- **Bước 3:** Trả về $I_n$.

**Áp dụng:** Câu 27: gọi trong TichPhanHam.

### 4. TichPhanHam (Câu 29a)

**Thuật toán TichPhanHam$(f,a,b,\varepsilon,PP)$**

**Input:** $f,a,b,\varepsilon$; phương pháp $PP$; $M_r$ (nếu biết); số lần lặp tối đa $N$.  
**Output:** $I$, $\Delta I$.

- **Bước 0 (xử lý dữ liệu):** Nếu $a\ge b$, $\varepsilon\le0$ hoặc $N<1$: lỗi.
- **Bước 1:** Chọn $(r,C)$: điểm giữa $(2,24)$; hình thang $(2,12)$; Simpson $(4,180)$.
- **Bước 2:** Nếu biết $M_r$:
  - $n:=\max\left\{1,\ \left\lceil\sqrt[r]{\dfrac{(b-a)^{r+1}M_r}{C\varepsilon}}\right\rceil\right\}$; nếu $PP$ là Simpson và $n$ lẻ thì $n:=n+1$;
  - $h:=\dfrac{b-a}n$, $I:=$ CongThucGhep$(f,a,b,n,PP)$, $\Delta I:=\dfrac{(b-a)M_r}{C}h^r$; trả về $I$, $\Delta I$.
- **Bước 3:** Nếu không biết $M_r$ (lưới phủ):
  - $n:=1$ (Simpson: $n:=2$), $I:=$ CongThucGhep$(f,a,b,n,PP)$;
  - lặp $l=1,\dots,N$: $J:=$ CongThucGhep$(f,a,b,2n,PP)$, $\Delta I:=\dfrac{\lvert J-I\rvert}{2^r-1}$, $n:=2n$, $I:=J$; nếu $\Delta I\le\varepsilon$ thì trả về $I$, $\Delta I$.
- **Bước 4:** Báo "Không hội tụ".

**Sai số:** $\lvert I-I_n\rvert\le\frac{(b-a)M_r}{C}h^r$, $M_r=\max_{[a,b]}\lvert f^{(r)}\rvert$.

**Áp dụng:** Câu 27: TichPhanHam$(f,a,b,\varepsilon,PP)$ với $PP$ là điểm giữa, hình thang, Simpson; ý a, b, c, d.

---

## TÍCH PHÂN CỦA BẢNG SỐ LIỆU

### 5. HeSoNewtonCotes (Câu 30)

**Thuật toán HeSoNewtonCotes$(n)$**

**Input:** bậc $n$ của đa thức xấp xỉ.  
**Output:** $A=[A_0,\dots,A_n]$ của $\displaystyle\int_a^bf\,dx\approx h\sum_{i=0}^nA_iy_i$, $h=\dfrac{b-a}n$, $y_i=f(a+ih)$.

- **Bước 0 (xử lý dữ liệu):** Nếu $n<1$: lỗi.
- **Bước 1:** Lặp $i=0,\dots,n$:
  - $Q(t):=1$; lặp $j=0,\dots,n$, $j\ne i$: $Q(t):=Q(t)\cdot\dfrac{t-j}{i-j}$;
  - với $Q(t)=\sum_lq_lt^l$: $A_i:=\displaystyle\int_0^nQ(t)\,dt=\sum_{l=0}^nq_l\frac{n^{l+1}}{l+1}$.
- **Bước 2:** Trả về $A$.

**Công thức dùng kết quả:** $\int_a^bf\,dx\approx h\,AY^T$, $Y=[y_0,\dots,y_n]$.

**Áp dụng:** Câu 28: gọi trong TichPhanBang với $n=4;5;6$.

### 6. TichPhanBang (Câu 29b)

**Thuật toán TichPhanBang$(x,y,PP)$**

**Input:** vector $x,y$; phương pháp $PP$ (Newton–Cotes kèm bậc $\nu$).  
**Output:** $I$, $\Delta I$.

- **Bước 0 (xử lý dữ liệu):** Sắp các mốc tăng theo $x$; $h:=\dfrac{x_n-x_0}n$; không cách đều: lỗi.
- **Bước 1:** Chọn số khoảng một khối $s$, hệ số $A$, bậc $r$ theo $PP$:
  - điểm giữa: $s=2$, $A=[0,2,0]$, $r=2$;
  - hình thang: $s=1$, $A=[\frac12,\frac12]$, $r=2$;
  - Simpson: $s=2$, $A=[\frac13,\frac43,\frac13]$, $r=4$;
  - Newton–Cotes: $s=\nu$, $A=$ HeSoNewtonCotes$(\nu)$, $r=\nu+2$ ($\nu$ chẵn) hoặc $\nu+1$ ($\nu$ lẻ).
- **Bước 2:** Nếu $n$ không chia hết cho $s$: Newton–Cotes dùng bậc $n\bmod\nu$ cho khối cuối; phương pháp khác: lỗi.
- **Bước 3:** $I:=0$; lặp $c=0,s,2s,\dots$: $I_c:=h\sum_{j=0}^sA_j\,y_{c+j}$, $I:=I+I_c$.
- **Bước 4:** Nếu $n$ chia hết cho $2s$: tính $J$ cùng công thức trên các mốc $x_0,x_2,x_4,\dots$, $\Delta I:=\dfrac{\lvert I-J\rvert}{2^r-1}$. Ngược lại: $\Delta I:=\lvert I-I'\rvert$, $I'$ là Newton–Cotes bậc khác trên cùng các mốc.
- **Bước 5:** Trả về $I$, $\Delta I$ ($\Delta I$ là ước lượng).

**Áp dụng:** Câu 28: TichPhanBang$(x,g,PP)$; ý a: $g_i=y_i$, $i=\overline{0,40}$; ý b: $g_i=x_iy_i+\sqrt{x_i}$, $i=\overline{0,60}$; $PP$ là điểm giữa, hình thang, Simpson, Newton–Cotes $\nu=4;5;6$; dữ liệu Câu 19, Câu 11, GK20251.
