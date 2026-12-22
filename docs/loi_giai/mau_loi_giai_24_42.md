# LỜI GIẢI CÂU 24–42 (xếp theo bài học)

**Quy ước.** `:=` là gán; "lỗi" là báo lỗi và dừng thuật toán. Trong mỗi bài, thuật toán viết trước, câu áp dụng gọi lại bằng tên. Bảng số liệu Câu 25 ghi 2 chỉ số đầu, 1 giữa, 2 cuối; các câu khác ghi 3 chỉ số đầu và 3 chỉ số cuối; kết quả vẫn tính trên toàn bộ dữ liệu. Số tính ra làm tròn 6 chữ số thập phân (Câu 27, 28 ghi thêm theo $\varepsilon$); $\lvert v\rvert<10^{-4}$ ghi dạng $a\cdot10^k$.

---

# BÀI 1. ĐẠO HÀM VÀ TÍCH PHÂN SỐ (CÂU 24–30)

**Thứ tự chữa:** 26 → 24 → 25 (đạo hàm); 29a → 27 (tích phân hàm số); 30 → 29b → 28 (tích phân bảng số liệu).

## Câu 26. Hệ số của công thức $p+1$ điểm

**Thuật toán HeSoDaoHam$(p,m)$**

**Input:** số nguyên $p$, chỉ số mốc $m$.
**Output:** vector $A=[A_0,A_1,\dots,A_p]$ của $f'(x_{k+m})\approx\dfrac1h\sum_{i=0}^{p}A_i\,y_{k+i}$ (mốc cách đều bước $h$).

1. Nếu $p<1$ hoặc $m\notin\{0,1,\dots,p\}$: lỗi.
2. Lặp $i=0,\dots,p$:
   - nếu $i=m$: $A_i:=\displaystyle\sum_{j=0,\,j\ne m}^{p}\frac1{m-j}$;
   - ngược lại: $A_i:=\dfrac{\prod_{j=0,\,j\ne i,\,j\ne m}^{p}(m-j)}{\prod_{j=0,\,j\ne i}^{p}(i-j)}$.
3. Trả về $A$.

Với $Y=[Y_0,\dots,Y_p]$, $Y_i=y_{k+i}$:

$$\boxed{f'(x_{k+m})\approx\frac1h\,A\,Y^T}$$

## Câu 24. Công thức $p+1$ điểm và sai số, $p=3;4;5$

Đặt $x=x_k+th$, nội suy Lagrange trên $x_k,\dots,x_{k+p}$:

$$f(x)\approx\sum_{i=0}^pL_i(t)\,y_{k+i},\quad L_i(t)=\prod_{j\ne i}\frac{t-j}{i-j}$$

$$\Longrightarrow\ f'(x_{k+m})\approx\frac1h\sum_{i=0}^pL_i'(m)\,y_{k+i},\qquad L_i'(m)=A_i\ \text{(Câu 26)}.$$

Sai số, từ $f-P=\dfrac{f^{(p+1)}(\xi)}{(p+1)!}\prod_j(x-x_{k+j})$ lấy đạo hàm tại mốc $x_{k+m}$:

$$R=f'(x_{k+m})-\frac1hAY^T=\frac{h^p}{(p+1)!}\prod_{j\ne m}(m-j)\,f^{(p+1)}(\xi)=(-1)^{p-m}\frac{m!\,(p-m)!}{(p+1)!}\,h^p f^{(p+1)}(\xi).$$

Gọi HeSoDaoHam$(p,m)$ với $m=0,\dots,p$:

<<c24>>

## Câu 25. Đạo hàm tại các mốc của bảng dữ liệu

**Thuật toán DaoHamBang$(x,y,p)$**

**Input:** vector $x,y$ ($n+1$ mốc cách đều), số nguyên $p$.
**Output:** vector $D=[D_0,\dots,D_n]$, $D_i\approx f'(x_i)$.

1. Sắp các mốc tăng theo $x$; $h:=\dfrac{x_n-x_0}n$. Nếu $p<1$, $n<p$ hoặc có $i$ để $\lvert x_{i+1}-x_i-h\rvert>10^{-6}h$: lỗi.
2. Lặp $m=0,\dots,p$: $A^{(m)}:=$ HeSoDaoHam$(p,m)$.
3. Lặp $i=0,\dots,n$:
   - $k:=\min\{\max\{i-\lceil p/2\rceil,\,0\},\,n-p\}$, $m:=i-k$;
   - $Y:=[y_k,\dots,y_{k+p}]$, $D_i:=\dfrac1hA^{(m)}Y^T$.
4. Trả về $D$.

**Áp dụng** (`data Câu 19.xlsx`): <<c25_dl>>

<<c25>>

## Câu 29a. Tích phân của hàm số cho trước $f,a,b,\varepsilon$

Sai số với $h=\dfrac{b-a}n$, $M_r=\max_{[a,b]}\lvert f^{(r)}\rvert$: $\lvert I-I_n\rvert\le\dfrac{(b-a)M_r}{C}h^r$, trong đó $(r,C)$ là $(2,24)$ với điểm giữa, $(2,12)$ với hình thang, $(4,180)$ với Simpson.

**Thuật toán CongThucGhep$(f,a,b,n,PP)$**

**Input:** hàm $f$; đoạn $[a,b]$; số khoảng $n$; phương pháp $PP$.
**Output:** giá trị gần đúng $I_n$.

1. Nếu $a\ge b$ hoặc $n<1$: lỗi. Nếu $PP$ là Simpson và $n$ lẻ: lỗi.
2. $h:=\dfrac{b-a}n$.
3. Tính theo $PP$:
   - điểm giữa: $S:=0$; lặp $i=0,\dots,n-1$: $S:=S+f\big(a+(i+\frac12)h\big)$; $I_n:=hS$;
   - hình thang: $S:=\frac{f(a)+f(b)}2$; lặp $i=1,\dots,n-1$: $S:=S+f(a+ih)$; $I_n:=hS$;
   - Simpson: $S:=f(a)+f(b)$; lặp $i=1,\dots,n-1$: nếu $i$ lẻ thì $S:=S+4f(a+ih)$, ngược lại $S:=S+2f(a+ih)$; $I_n:=\frac h3S$.
4. Trả về $I_n$.

**Thuật toán TichPhanHam$(f,a,b,\varepsilon,PP)$**

**Input:** $f,a,b,\varepsilon$; phương pháp $PP$; $M_r$ (nếu biết); số lần lặp tối đa $N$.
**Output:** $I$, $\Delta I$.

1. Nếu $a\ge b$, $\varepsilon\le0$ hoặc $N<1$: lỗi.
2. Chọn $(r,C)$: điểm giữa $(2,24)$; hình thang $(2,12)$; Simpson $(4,180)$.
3. Nếu biết $M_r$:
   - $n:=\max\left\{1,\ \left\lceil\sqrt[r]{\dfrac{(b-a)^{r+1}M_r}{C\varepsilon}}\right\rceil\right\}$; nếu $PP$ là Simpson và $n$ lẻ thì $n:=n+1$;
   - $h:=\dfrac{b-a}n$, $I:=$ CongThucGhep$(f,a,b,n,PP)$, $\Delta I:=\dfrac{(b-a)M_r}{C}h^r$; trả về $I$, $\Delta I$.
4. Nếu không biết $M_r$ (lưới phủ):
   - $n:=1$ (Simpson: $n:=2$), $I:=$ CongThucGhep$(f,a,b,n,PP)$;
   - lặp $l=1,\dots,N$: $J:=$ CongThucGhep$(f,a,b,2n,PP)$, $\Delta I:=\dfrac{\lvert J-I\rvert}{2^r-1}$, $n:=2n$, $I:=J$; nếu $\Delta I\le\varepsilon$ thì trả về $I$, $\Delta I$.
5. Báo "Không hội tụ".

## Câu 27. Tích phân hàm số

Gọi TichPhanHam$(f,a,b,\varepsilon,PP)$ với $M_2$, $M_4$:

<<c27>>

## Câu 30. Hệ số Newton–Cotes

**Thuật toán HeSoNewtonCotes$(n)$**

**Input:** bậc $n$ của đa thức xấp xỉ.
**Output:** $A=[A_0,\dots,A_n]$ của $\displaystyle\int_a^bf\,dx\approx h\sum_{i=0}^nA_iy_i$, $h=\dfrac{b-a}n$, $y_i=f(a+ih)$.

1. Nếu $n<1$: lỗi.
2. Lặp $i=0,\dots,n$:
   - $Q(t):=1$; lặp $j=0,\dots,n$, $j\ne i$: $Q(t):=Q(t)\cdot\dfrac{t-j}{i-j}$;
   - với $Q(t)=\sum_lq_lt^l$: $A_i:=\displaystyle\int_0^nQ(t)\,dt=\sum_{l=0}^nq_l\frac{n^{l+1}}{l+1}$.
3. Trả về $A$.

<<c30>>

## Câu 29b. Tích phân của bảng số liệu $(x_i,y_i)$, $i=\overline{0,n}$

**Thuật toán TichPhanBang$(x,y,PP)$**

**Input:** vector $x,y$; phương pháp $PP$ (Newton–Cotes kèm bậc $\nu$).
**Output:** $I$, $\Delta I$.

1. Sắp các mốc tăng theo $x$; $h:=\dfrac{x_n-x_0}n$; không cách đều: lỗi.
2. Chọn số khoảng một khối $s$, hệ số $A$, bậc $r$ theo $PP$:
   - điểm giữa: $s=2$, $A=[0,2,0]$, $r=2$;
   - hình thang: $s=1$, $A=[\frac12,\frac12]$, $r=2$;
   - Simpson: $s=2$, $A=[\frac13,\frac43,\frac13]$, $r=4$;
   - Newton–Cotes: $s=\nu$, $A=$ HeSoNewtonCotes$(\nu)$, $r=\nu+2$ ($\nu$ chẵn) hoặc $\nu+1$ ($\nu$ lẻ).
3. Nếu $n$ không chia hết cho $s$: Newton–Cotes dùng bậc $n\bmod\nu$ cho khối cuối; phương pháp khác: lỗi.
4. $I:=0$; lặp $c=0,s,2s,\dots$: $I_c:=h\sum_{j=0}^sA_j\,y_{c+j}$, $I:=I+I_c$.
5. Nếu $n$ chia hết cho $2s$: tính $J$ cùng công thức trên các mốc $x_0,x_2,x_4,\dots$, $\Delta I:=\dfrac{\lvert I-J\rvert}{2^r-1}$. Ngược lại: $\Delta I:=\lvert I-I'\rvert$, $I'$ là Newton–Cotes bậc khác trên cùng các mốc.
6. Trả về $I$, $\Delta I$ ($\Delta I$ là ước lượng).

## Câu 28. Tích phân bảng dữ liệu

Gọi TichPhanBang$(x,g,PP)$: ý a lấy $g_i=y_i$, $i=\overline{0,40}$; ý b lấy $g_i=x_iy_i+\sqrt{x_i}$, $i=\overline{0,60}$. Đặt $S_l=\sum_{i\text{ lẻ}}g_i$, $S_c=\sum_{i\text{ chẵn},\,0<i<n}g_i$:

$$I_{\text{đg}}=2hS_l,\qquad I_{\text{ht}}=\frac h2(g_0+g_n+2S_l+2S_c),\qquad I_{\text{Sim}}=\frac h3(g_0+g_n+4S_l+2S_c),\qquad I_{NC}=\sum_cI_c.$$

<<c28>>

---

# BÀI 2. TÍCH PHÂN KÉP (CÂU 31)

## Câu 31. Tích phân kép trên hình chữ nhật

Với $h_x=\frac{b-a}{n_x}$, $h_y=\frac{d-c}{n_y}$, áp dụng công thức một chiều theo $y$ rồi theo $x$:

$$\iint_Df\,dxdy\approx Q=h_xh_y\sum_{i=0}^{n_x}\sum_{j=0}^{n_y}w_iv_j\,f(x_i,y_j).$$

Hình thang: $w,v=(\frac12,1,\dots,1,\frac12)$; Simpson ($n_x,n_y$ chẵn): $w,v=\frac13(1,4,2,4,\dots,2,4,1)$. Sai số ($M_{x,r}=\max_D\lvert\partial_x^rf\rvert$, $M_{y,r}=\max_D\lvert\partial_y^rf\rvert$):

$$\lvert I-Q_{ht}\rvert\le\frac{(b-a)(d-c)}{12}\big(h_x^2M_{x,2}+h_y^2M_{y,2}\big),\qquad\lvert I-Q_{Sim}\rvert\le\frac{(b-a)(d-c)}{180}\big(h_x^4M_{x,4}+h_y^4M_{y,4}\big).$$

**Thuật toán TichPhanKep$(f,a,b,c,d,\varepsilon,PP)$**

**Input:** $f$; $a,b,c,d$; $\varepsilon$; $PP$; số lần lặp tối đa $N$. **Output:** $Q$, $\Delta Q$.

1. Nếu $a\ge b$, $c\ge d$, $\varepsilon\le0$ hoặc $N<1$: lỗi. $r:=2$ (hình thang) hoặc $4$ (Simpson); $n:=4$.
2. $Q(n)$: lặp $i=0,\dots,n$: $G_i:=h_y\sum_{j=0}^nv_jf(x_i,y_j)$; $Q:=h_x\sum_{i=0}^nw_iG_i$.
3. Lặp $l=1,\dots,N$: $J:=Q(2n)$, $\Delta Q:=\dfrac{\lvert J-Q\rvert}{2^r-1}$, $n:=2n$, $Q:=J$; nếu $\Delta Q\le\varepsilon$: trả về $Q$, $\Delta Q$.
4. Báo "Không hội tụ".

**Áp dụng** (đề không cho $\varepsilon$, chọn $\varepsilon=10^{-6}$):

<<c31>>

---

# BÀI 3. EULER HIỆN, EULER ẨN, HÌNH THANG (CÂU 32–33)

## Câu 32. Euler hiện, Euler ẩn, hình thang

### a) Tốc độ hội tụ

Giả sử $F$ Lipschitz theo $y$ với hằng số $L$, $M_r=\max\lvert y^{(r)}\rvert$, $e_i=y(t_i)-y_i$, $e_0=0$.

**Euler ẩn.** Khai triển Taylor tại $t_{i+1}$: $y(t_{i+1})=y(t_i)+hF(t_{i+1},y(t_{i+1}))-\frac{h^2}2y''(\xi)$. Trừ công thức số, với $hL<1$:

$$(1-hL)\lvert e_{i+1}\rvert\le\lvert e_i\rvert+\frac{h^2}2M_2\ \Longrightarrow\ \lvert e_n\rvert\le\frac{hM_2}{2L}\Big[\frac1{(1-hL)^n}-1\Big]\le\frac{hM_2}{2L}\Big[e^{\frac{L(T-t_0)}{1-hL}}-1\Big]=O(h).$$

**Hình thang.** Sai số công thức hình thang một bước là $-\frac{h^3}{12}y'''(\xi)$. Với $hL<2$, $q=\dfrac{1+hL/2}{1-hL/2}$:

$$\Big(1-\frac{hL}2\Big)\lvert e_{i+1}\rvert\le\Big(1+\frac{hL}2\Big)\lvert e_i\rvert+\frac{h^3}{12}M_3\ \Longrightarrow\ \lvert e_n\rvert\le\frac{h^2M_3}{12L}(q^n-1)\le\frac{h^2M_3}{12L}\Big[e^{\frac{L(T-t_0)}{1-hL/2}}-1\Big]=O(h^2).$$

Vậy Euler ẩn hội tụ cấp 1, hình thang hội tụ cấp 2.

### b) Miền ổn định tuyệt đối

Với $y'=\lambda y$, $z=h\lambda$, $y_{i+1}=R(z)y_i$, miền ổn định là $\lvert R(z)\rvert<1$:

- Euler ẩn: $R(z)=\dfrac1{1-z}$, miền $\lvert z-1\rvert>1$ (ngoài hình tròn tâm $1$ bán kính $1$).
- Hình thang: $R(z)=\dfrac{1+z/2}{1-z/2}$; $\lvert1+\frac z2\rvert^2-\lvert1-\frac z2\rvert^2=2\operatorname{Re}z$ nên miền là $\operatorname{Re}z<0$.

Cả hai chứa nửa mặt phẳng trái nên ổn định tuyệt đối với mọi $h$ khi $\operatorname{Re}\lambda<0$.

### c) Thuật toán

Viết chung $U'=F(t,U)$, $U(t_0)=U_0$:

- Bài toán 1: $U=(x,y,z)$, $F=(f,g,\eta)$.
- Bài toán 2: $U=(u_0,\dots,u_k)=(y,y',\dots,y^{(k)})$, $F=(u_1,\dots,u_k,f(t,u_0,\dots,u_k))$.

**Thuật toán GiaiODE$(F,t_0,T,U_0,h,\theta)$** ($\theta=0$: Euler hiện; $\theta=1$: Euler ẩn; $\theta=\frac12$: hình thang)

**Input:** $F,t_0,T,U_0,h,\theta$; $\varepsilon$, $N_{\max}$ cho Newton.
**Output:** $U_i\approx U(t_i)$, $t_i=t_0+ih$, $i=\overline{0,n}$.

1. Nếu $h\le0$, $T<t_0$ hoặc $\frac{T-t_0}h$ không nguyên: lỗi. $n:=\frac{T-t_0}h$.
2. Lặp $i=0,\dots,n-1$:
   - $K:=F(t_i,U_i)$, $Z:=U_i+hK$;
   - nếu $\theta\ne0$: lặp tối đa $N_{\max}$ lần (Newton): $R:=Z-U_i-h[(1-\theta)K+\theta F(t_{i+1},Z)]$; nếu $\lVert R\rVert\le\varepsilon$ thì dừng lặp; giải $\big(E-h\theta\frac{\partial F}{\partial U}(t_{i+1},Z)\big)\delta=-R$, $Z:=Z+\delta$ (chia đôi $\delta$ nếu $\lVert R\rVert$ không giảm). Không đạt: báo "Không hội tụ tại bước $i+1$", dừng;
   - $U_{i+1}:=Z$.
3. Trả về $U_0,\dots,U_n$.

## Câu 33. Áp dụng Euler hiện, Euler ẩn, hình thang

Gọi GiaiODE$(F,t_0,T,U_0,h,\theta)$ với $\theta=0;1;\frac12$.

<<c33>>

---

# BÀI 4. RUNGE–KUTTA (CÂU 34–37)

**Thứ tự chữa:** 37 (thuật toán) → 34 → 35 → 36 (áp dụng).

## Câu 37. Thuật toán Runge–Kutta

**Thuật toán RungeKutta$(F,t_0,T,U_0,h,\alpha,\beta,c)$** (đưa bài toán 1, 2 về $U'=F(t,U)$ như Câu 32c)

**Input:** $F,t_0,T,U_0,h$; bộ hệ số $s$ nấc $(\alpha,\beta,c)$. **Output:** $U_0,\dots,U_n$.

1. Nếu $h\le0$, $T<t_0$ hoặc $\frac{T-t_0}h$ không nguyên: lỗi. $n:=\frac{T-t_0}h$.
2. Lặp $i=0,\dots,n-1$:
   - lặp $j=1,\dots,s$: $k_j:=F\big(t_i+\alpha_jh,\ U_i+h\sum_{l<j}\beta_{jl}k_l\big)$;
   - $U_{i+1}:=U_i+h\sum_{j=1}^sc_jk_j$.
3. Trả về $U_0,\dots,U_n$.

| Công thức | $\alpha$ | $\beta$ (theo hàng $j\ge2$) | $c$ |
|---|---|---|---|
| RK2 điểm giữa | $(0;\frac12)$ | $(\frac12)$ | $(0;1)$ |
| RK2 Câu 34 | $(0;\frac23)$ | $(\frac23)$ | $(\frac14;\frac34)$ |
| RK3 | $(0;\frac12;1)$ | $(\frac12),\ (-1;2)$ | $(\frac16;\frac23;\frac16)$ |
| RK3 Câu 35 | $(0;\frac13;\frac23)$ | $(\frac13),\ (0;\frac23)$ | $(\frac14;0;\frac34)$ |
| RK4 | $(0;\frac12;\frac12;1)$ | $(\frac12),\ (0;\frac12),\ (0;0;1)$ | $(\frac16;\frac13;\frac13;\frac16)$ |

## Câu 34. RK2 với $\alpha_2=\frac23$

**a)** $y_{i+1}=y_i+h(c_1k_1+c_2k_2)$, $k_1=F(t_i,y_i)$, $k_2=F(t_i+\alpha_2h,y_i+\beta_{21}hk_1)$. Đồng nhất Taylor đến $h^2$: $c_1+c_2=1$, $c_2\alpha_2=\frac12$, $\beta_{21}=\alpha_2$. Với $\alpha_2=\frac23$: $c_2=\frac34$, $c_1=\frac14$:

$$\boxed{y_{i+1}=y_i+\frac h4(k_1+3k_2),\quad k_1=F(t_i,y_i),\quad k_2=F\big(t_i+\tfrac23h,\,y_i+\tfrac23hk_1\big)}$$

**b)** Sai số cắt một bước $O(h^3)$. Hàm gia số $\Phi=\frac14k_1+\frac34k_2$ Lipschitz với $L_\Phi=L+\frac{hL^2}2$, nên $\lvert e_n\rvert\le\dfrac{Ch^2}{L_\Phi}\big(e^{L_\Phi(T-t_0)}-1\big)$: công thức hội tụ, cấp 2.

**c)** $R(z)=1+z+\frac{z^2}2$; miền ổn định $\big\{z:\lvert1+z+\frac{z^2}2\rvert<1\big\}$, trên trục thực là $(-2;0)$.

**d)** Gọi RungeKutta với bộ RK2 Câu 34 cho bài 33c:

<<c34>>

## Câu 35. RK3 với $\alpha_2=\frac13$, $\alpha_3=\frac23$

**a)** Đồng nhất Taylor đến $h^3$:

$$c_1+c_2+c_3=1,\quad c_2\alpha_2+c_3\alpha_3=\tfrac12,\quad c_2\alpha_2^2+c_3\alpha_3^2=\tfrac13,\quad c_3\beta_{32}\alpha_2=\tfrac16,\quad\beta_{21}=\alpha_2,\ \beta_{31}+\beta_{32}=\alpha_3.$$

Suy ra $c=(\frac14;0;\frac34)$, $\beta_{21}=\frac13$, $\beta_{32}=\frac23$, $\beta_{31}=0$:

$$\boxed{y_{i+1}=y_i+\frac h4(k_1+3k_3),\ k_1=F(t_i,y_i),\ k_2=F\big(t_i+\tfrac h3,y_i+\tfrac h3k_1\big),\ k_3=F\big(t_i+\tfrac{2h}3,y_i+\tfrac{2h}3k_2\big)}$$

**b)** Sai số cắt một bước $O(h^4)$; $L_\Phi=L+\frac{hL^2}2+\frac{h^2L^3}6$, nên $\lvert e_n\rvert\le\dfrac{Ch^3}{L_\Phi}\big(e^{L_\Phi(T-t_0)}-1\big)$: công thức hội tụ, cấp 3.

**c)** $R(z)=1+z+\frac{z^2}2+\frac{z^3}6$; miền ổn định $\{z:\lvert R(z)\rvert<1\}$, trên trục thực là $(-2.512745;0)$.

**d)** Gọi RungeKutta với bộ RK3 Câu 35 cho bài 33e:

<<c35>>

## Câu 36. Áp dụng RK3, RK4

Gọi RungeKutta với bộ RK3, RK4 (đề bài như Câu 33).

<<c36>>

---

# BÀI 5. DỰ BÁO–HIỆU CHỈNH ADAMS (CÂU 38–39)

## Câu 38. Dự báo–hiệu chỉnh ABs–AMs, $s=\overline{2,5}$

Từ $U(t_{i+1})=U(t_i)+\int_{t_i}^{t_{i+1}}F\,dt$, thay $F$ bằng đa thức nội suy, đặt $t=t_i+\tau h$: AB$s$ dùng các nút $\tau_j=-j$ ($j=\overline{0,s-1}$), AM$s$ dùng các nút $\tau_j=1-j$ ($j=\overline{0,s}$).

**Thuật toán HeSoAdams$(\tau)$**

**Input:** các nút $\tau_0,\dots,\tau_q$ phân biệt. **Output:** $w=[w_0,\dots,w_q]$.

1. Nếu có hai nút trùng nhau: lỗi.
2. Lặp $j=0,\dots,q$: $w_j:=\displaystyle\int_0^1\prod_{l\ne j}\frac{\tau-\tau_l}{\tau_j-\tau_l}\,d\tau$ (nhân đa thức rồi tích phân như Câu 30).
3. Trả về $w$.

$\beta:=$ HeSoAdams$(0,-1,\dots,1-s)$ cho AB$s$; $\gamma:=$ HeSoAdams$(1,0,\dots,1-s)$ cho AM$s$:

<<c38>>

**Thuật toán DuBaoHieuChinh$(F,t_0,T,U_0,h,s)$** (đưa bài toán 1, 2 về $U'=F(t,U)$ như Câu 32c)

**Input:** $F,t_0,T,U_0,h$, $s\in\{2,3,4,5\}$. **Output:** $U_0,\dots,U_n$.

1. Nếu $s\notin\{2,3,4,5\}$, $h\le0$, $T<t_0$ hoặc $\frac{T-t_0}h$ không nguyên: lỗi. $n:=\frac{T-t_0}h$. Tính $\beta,\gamma$.
2. Khởi động: tính $U_1,\dots,U_{s-1}$ bằng RK4 ($s=5$: ngoại suy $U:=U^{(h/2)}+\frac{U^{(h/2)}-U^{(h)}}{15}$); $F_i:=F(t_i,U_i)$.
3. Lặp $i=s-1,\dots,n-1$:
   - dự báo: $U^*:=U_i+h\sum_{j=0}^{s-1}\beta_jF_{i-j}$;
   - hiệu chỉnh: $U_{i+1}:=U_i+h\big[\gamma_0F(t_{i+1},U^*)+\sum_{j=1}^{s}\gamma_jF_{i+1-j}\big]$;
   - $F_{i+1}:=F(t_{i+1},U_{i+1})$.
4. Trả về $U_0,\dots,U_n$. (Dự báo cấp $s$, sau hiệu chỉnh cấp $s+1$.)

## Câu 39. Áp dụng ABs–AMs

Gọi DuBaoHieuChinh với $s=2,3,4,5$ (đề bài như Câu 33).

<<c39>>

---

# BÀI 6. BÀI TOÁN BIÊN, GIÁ TRỊ RIÊNG, PHƯƠNG TRÌNH NHIỆT (CÂU 40–42)

## Câu 40. Bài toán biên $[pu']'-qu=-f$, $h=0.1$

**Thuật toán BaiToanBien$(p,q,f,a,b,h,bien)$**

**Input:** $p,q,f,a,b,h$; biên $\alpha_Lu(a)+\beta_Lu'(a)=\gamma_L$, $\alpha_Ru(b)+\beta_Ru'(b)=\gamma_R$.
**Output:** $u_i\approx u(x_i)$, $x_i=a+ih$, $i=\overline{0,N}$.

1. Nếu $h\le0$, $\frac{b-a}h$ không nguyên, $N<2$ hoặc $(\alpha,\beta)=(0,0)$ ở một đầu: lỗi. $N:=\frac{b-a}h$; lặp $i=0,\dots,N-1$: $s_i:=\dfrac{p(x_i+h/2)}h$.
2. Lặp $i=1,\dots,N-1$: $A_i:=-s_{i-1}$, $B_i:=s_{i-1}+s_i+hq_i$, $C_i:=-s_i$, $G_i:=hf_i$.
3. Biên trái: nếu $\beta_L=0$ thì $B_0:=1$, $C_0:=0$, $G_0:=\dfrac{\gamma_L}{\alpha_L}$; ngược lại $B_0:=s_0+\dfrac h2q_0-\dfrac{p_0\alpha_L}{\beta_L}$, $C_0:=-s_0$, $G_0:=\dfrac h2f_0-\dfrac{p_0\gamma_L}{\beta_L}$.
4. Biên phải: nếu $\beta_R=0$ thì $A_N:=0$, $B_N:=1$, $G_N:=\dfrac{\gamma_R}{\alpha_R}$; ngược lại $A_N:=-s_{N-1}$, $B_N:=s_{N-1}+\dfrac h2q_N+\dfrac{p_N\alpha_R}{\beta_R}$, $G_N:=\dfrac h2f_N+\dfrac{p_N\gamma_R}{\beta_R}$.
5. Giải hệ $A_iu_{i-1}+B_iu_i+C_iu_{i+1}=G_i$ bằng truy đuổi:
   - $P_0:=-\dfrac{C_0}{B_0}$, $Q_0:=\dfrac{G_0}{B_0}$; lặp $i=1,\dots,N$: $P_i:=\dfrac{-C_i}{B_i+A_iP_{i-1}}$, $Q_i:=\dfrac{G_i-A_iQ_{i-1}}{B_i+A_iP_{i-1}}$ ($C_N=0$; mẫu bằng $0$: lỗi);
   - $u_N:=Q_N$; lặp $i=N-1,\dots,0$: $u_i:=P_iu_{i+1}+Q_i$.
6. Trả về $u$.

<<c40>>

## Câu 41. Giá trị riêng $[pu']'-qu=\lambda ru$, $h=0.1$

**Thuật toán GiaTriRieng$(p,q,r,a,b,h,bien)$**

**Input:** như Câu 40 với $f=0$, biên thuần nhất ($\gamma_L=\gamma_R=0$); $r>0$. **Output:** các $\lambda_k$ và vector riêng $u^{(k)}$.

1. Lập ma trận ba đường chéo $A$ theo bước 0–3 Câu 40 ($Au=-\lambda Mu$); $M=\operatorname{diag}(\omega_ir_i)$, $\omega_i=h$ ở nút trong, $\frac h2$ ở đầu mút. Đầu mút có $\beta=0$: bỏ nút đó.
2. $B:=M^{-1/2}AM^{-1/2}$ (đối xứng, ba đường chéo $d_i$, $e_i$).
3. Tìm các giá trị riêng $\mu$ của $B$ bằng chia đôi trên khoảng Gershgorin $[\min(d_i-\rho_i),\max(d_i+\rho_i)]$, $\rho_i=\lvert e_{i-1}\rvert+\lvert e_i\rvert$; số $\mu$ nhỏ hơn $z$ bằng số phần tử âm của dãy $\sigma_0:=d_0-z$, $\sigma_i:=d_i-z-\dfrac{e_{i-1}^2}{\sigma_{i-1}}$.
4. Với mỗi $\mu$: lặp nghịch đảo $(B-\mu E)v_{new}=v$, chuẩn hoá $v$; $u:=M^{-1/2}v$.
5. Trả về $\lambda=-\mu$ xếp giảm dần và các $u$.

**Áp dụng.** Đề không cho biên riêng của Câu 41; lấy đoạn và dạng biên của từng ý Câu 40 với vế phải bằng $0$, được $6\times3$ bài. $r_a=1+\cos^2x$, $r_b=x^2+x+1$, $r_c=\ln(x^2+3)$.

<<c41>>

## Câu 42. Phương trình nhiệt $u_t-u_{xx}=f(t,x)$

**Thuật toán NhietAn$(f,u_0,g_L,g_R,a,b,T,h,\tau)$**

**Input:** $f$, điều kiện đầu $u_0(x)$, biên $g_L(t),g_R(t)$; $a,b,T,h,\tau$. **Output:** $U_i^k\approx u(t_k,x_i)$.

1. Nếu $h\le0$, $\tau\le0$, $a\ge b$ hoặc $T\le0$: lỗi. $N:=\lceil\frac{b-a}h\rceil$, $h:=\frac{b-a}N$; $K:=\lceil\frac T\tau\rceil$, $\tau:=\frac TK$; $\sigma:=\dfrac\tau{h^2}$.
2. Lặp $i=1,\dots,N-1$: $U_i^0:=u_0(x_i)$; $U_0^0:=g_L(0)$, $U_N^0:=g_R(0)$.
3. Lặp $k=0,\dots,K-1$:
   - $U_0^{k+1}:=g_L(t_{k+1})$, $U_N^{k+1}:=g_R(t_{k+1})$;
   - giải bằng truy đuổi (bước 4 Câu 40) hệ, $i=\overline{1,N-1}$:

$$-\sigma U_{i-1}^{k+1}+(1+2\sigma)U_i^{k+1}-\sigma U_{i+1}^{k+1}=U_i^k+\tau f(t_{k+1},x_i).$$

4. Trả về $U$.

Lược đồ ẩn ổn định vô điều kiện, sai số $O(\tau+h^2)$. Lược đồ hiện cần $\sigma\le\frac12$ mà ở đây $\sigma\approx100$ nên không dùng.

<<c42>>
