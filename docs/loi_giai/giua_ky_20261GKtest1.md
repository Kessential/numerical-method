# LỜI GIẢI ĐỀ GIỮA KỲ MI3042 — 20261GKtest1

Ta có bảng dữ liệu gồm $N=81$ mốc cách đều $x_i=1+0.15\,i$ ($i=\overline{0,80}$, $x_i\in[1;\,13]$, bước lưới $h=0.15$) và các giá trị cho trước $\bar x=6$.

> *▹ Gợi ý ghi: không chép bảng số liệu.*

**a.** Bảng dữ liệu (sheet “MSE test1”) gồm $N=81$ mốc $x\in[1;\,13]$. Các giá trị $y_i$ đều âm; khi $x$ tăng, $y$ đi từ $-4.681$ về gần $-5.101173$ rồi gần như không đổi (dao động quanh giá trị này). Để dự đoán dạng hàm, ta tìm hàm thực nghiệm theo các dạng thường gặp bằng phương pháp bình phương tối thiểu và so sánh sai số trung bình phương $\sigma=\sqrt{\frac1n\sum_{i=1}^{n}\big(y_i-g(x_i)\big)^2}$:

| | $\text{Dạng hàm}$ | $\text{Số tham số}$ | $\sigma$ |
|:---:|:---|:---:|---:|
| $1$ | $y=a+bx+\frac{c}{x}$ | $3$ | $0.053507$ |
| $2$ | $y=a+\frac{b}{x^{2}}$ | $2$ | $0.053565$ |
| $3$ | $y=a\,e^{\frac{b}{x^{2}}}$ | $2$ | $0.053582$ |
| $4$ | $y=a\,e^{bx+\frac{c}{x}}$ | $3$ | $0.053615$ |
| $5$ | $y=a\,e^{bx^{2}+\frac{c}{x}}$ | $3$ | $0.054157$ |
| $6$ | $y=a+\frac{b}{x}$ | $2$ | $0.058283$ |
| $7$ | $y=a\,e^{\frac{b}{x}}$ | $2$ | $0.058548$ |
| $8$ | $y=ax^{2}+bx+c$ | $3$ | $0.065788$ |
| $9$ | $y=a\,e^{bx+cx^{2}}$ | $3$ | $0.065989$ |
| $10$ | $y=a+b\ln x$ | $2$ | $0.070151$ |
| $11$ | $y=a\,x^b$ | $2$ | $0.070366$ |
| $12$ | $y=ax+b$ | $2$ | $0.079617$ |
| $13$ | $y=a\,e^{bx}$ | $2$ | $0.079707$ |
| $14$ | $y=ax^{2}+b\cos x+c$ | $3$ | $0.083544$ |
| $15$ | $y=ax+\frac{b}{x}$ | $2$ | $1.0289$ |

Dạng $y=a+\frac{b}{x^{2}}$ có $\sigma$ chỉ chênh không quá $2\%$ so với dạng tốt nhất ($\sigma=0.053507$) và ít tham số nhất trong các dạng đó, nên dự đoán hàm thực nghiệm có dạng $y=a+\frac{b}{x^{2}}$.

> *▹ Gợi ý ghi: bảng so sánh chỉ cần chép 3–4 dạng có $\sigma$ nhỏ nhất và dạng được chọn.*

Hàm cần tìm tuyến tính theo các tham số $a$, $b$ với hệ hàm cơ sở $\varphi_{0}(x)=1$, $\varphi_{1}(x)=\frac{1}{x^{2}}$:

$$
y=a\varphi_{0}(x)+b\varphi_{1}(x).
$$

Đặt hàm tổng bình phương sai lệch:

$$
S(a,b)=\sum_{i=1}^{n}\Big(a+\frac{b}{x_i^{2}}-y_i\Big)^2\to\min.
$$

Từ điều kiện cực trị $\dfrac{\partial S}{\partial a}=0$, $\dfrac{\partial S}{\partial b}=0$, ta thu được hệ phương trình $(\Phi^T\Phi)\theta=\Phi^Ty$:

$$
\begin{bmatrix}n&\sum\frac{1}{x_i^{2}}\\\sum\frac{1}{x_i^{2}}&\sum\frac{1}{x_i^{4}}\end{bmatrix}\begin{bmatrix}a\\b\end{bmatrix}=\begin{bmatrix}\sum y_i\\\sum\frac{y_i}{x_i^{2}}\end{bmatrix}
$$

Trên $n=81$ mốc ta có các tính toán:

$$
\begin{aligned}
\sum\frac{1}{x_i^{2}}&=6.681683, & \sum\frac{1}{x_i^{4}}&=2.770682, & \sum y_i&=-410.8437,\\
\sum\frac{y_i}{x_i^{2}}&=-32.93419.
\end{aligned}
$$

> *▹ Gợi ý ghi: ghi đủ các tổng (đều dùng trong hệ chuẩn), không lập bảng từng điểm.*

Thay vào hệ phương trình chuẩn:

$$
\begin{bmatrix}81&6.681683\\6.681683&2.770682\end{bmatrix}\begin{bmatrix}a\\b\end{bmatrix}=\begin{bmatrix}-410.8437\\-32.93419\end{bmatrix}.
$$

Giải hệ phương trình trên ta được:

$$
a=-5.107685,\qquad b=0.430847.
$$

Vậy hàm thực nghiệm cần tìm là:

$$
y=g(x)=-5.107685+\frac{0.430847}{x^{2}}.
$$

Sai số trung bình phương của hàm thực nghiệm:

$$
\sigma=\sqrt{\frac1n\sum_{i=1}^{n}\big(y_i-g(x_i)\big)^2}=0.053565.
$$

**b.**

**Thuật toán: Nội suy Bessel tính $f(\bar x)$, $f'(\bar x)$ trên lưới mốc cách đều**

- **Input:** bảng $N$ mốc cách đều $X_i=X_0+ih$, $Y_i$ ($i=0,\dots,N-1$); điểm $\bar x$; số mốc chẵn $m=2s$.
- **Output:** đa thức $P_n(u)$ ($n=m-1$, $u=t-\frac12$); $f(\bar x)\approx P_n(\bar u)$, $f'(\bar x)\approx\frac1h P_n'(\bar u)$.
- **B0:** **Kiểm tra:** nếu mốc không cách đều, $m$ lẻ, $m<2$ hoặc $m>N$ thì báo lỗi, dừng thuật toán.
- **B1:** **Trích xuất mốc:** $p:=\big\lfloor\frac{\bar x-X_0}{h}\big\rfloor$ ($X_p\le\bar x<X_{p+1}$); nếu $p-s+1<0$ hoặc $p+s>N-1$ thì dịch $p$ vào trong bảng.<br> Đặt $x_i:=X_{p+i}$, $y_i:=Y_{p+i}$, $i=-(s-1),\dots,s$ (tâm $x_0=X_p$, $x_1=X_{p+1}$).
- **B2:** **Bảng sai phân:** $\Delta^0y_i:=y_i$; lặp lồng $k=1,\dots,n$; $i=-(s-1),\dots,s-k$: tính $\Delta^ky_i:=\Delta^{k-1}y_{i+1}-\Delta^{k-1}y_i$.
- **B3:** **Hệ số:** lặp $j=0,\dots,s-1$:<br>&emsp;&emsp; $c_{2j}:=\dfrac{\Delta^{2j}y_{-j}+\Delta^{2j}y_{-j+1}}{2\,(2j)!}$, $c_{2j+1}:=\dfrac{\Delta^{2j+1}y_{-j}}{(2j+1)!}$.
- **B4:** **Bảng nhân:** $\Omega_0:=1$, $\Omega_1:=u$; lặp $k=2,\dots,n$:<br>&emsp;&emsp; nếu $k=2j$ chẵn thì $\Omega_k:=\Omega_{k-2}\big(u^2-(j-\frac12)^2\big)$;<br>&emsp;&emsp; nếu $k$ lẻ thì $\Omega_k:=u\,\Omega_{k-1}$.<br> Khai triển mỗi $\Omega_k$ theo luỹ thừa của $u$; $P_n(u):=\sum_{k=0}^{n}c_k\Omega_k(u)$ (nhân hàng $k$ với $c_k$ rồi cộng theo cột).
- **B5:** **Giá trị, đạo hàm:** $\bar u:=\frac{\bar x-x_0}{h}-\frac12$; chia Horner $P_n$ cho $(u-\bar u)$ hai lần được $P_n(\bar u)$, $P_n'(\bar u)$.<br> Dừng thuật toán, trả về $P_n$, $f(\bar x)\approx P_n(\bar u)$, $f'(\bar x)\approx\frac1hP_n'(\bar u)$.

> *▹ Gợi ý ghi: đề yêu cầu viết thuật toán: ghi đủ B0–B5.*

Mốc gần $\bar x=6$ nhất là $x_{33}=5.95$ (với bước $h=0.15$). Điểm $\bar x$ nằm trong khoảng trung tâm $[x_{33},x_{34}]=[5.95;\,6.1]$. Chọn $x_0=5.95$, $x_1=6.1$ và trích xuất $8$ mốc đối xứng ứng với chỉ số gốc $i\in\{30,\dots,37\}$ (đánh số lại $-3..4$):

| $i$ | $-3$ | $-2$ | $-1$ | $0$ | $1$ | $2$ | $3$ | $4$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $\text{chỉ số gốc}$ | $30$ | $31$ | $32$ | $33$ | $34$ | $35$ | $36$ | $37$ |
| $x_i$ | $5.5$ | $5.65$ | $5.8$ | $5.95$ | $6.1$ | $6.25$ | $6.4$ | $6.55$ |
| $y_i$ | $12.5225$ | $12.9267$ | $13.3383$ | $13.7575$ | $14.1844$ | $14.619$ | $15.0615$ | $15.5121$ |

Bảng sai phân trung tâm:

| $i$ | $x_i$ | $y_i$ | $\Delta y_i$ | $\Delta^{2}y_i$ | $\Delta^{3}y_i$ | $\Delta^{4}y_i$ | $\Delta^{5}y_i$ | $\Delta^{6}y_i$ | $\Delta^{7}y_i$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-3$ | $5.5$ | $12.5225$ | $0.4042$ | $0.0074$ | $0.0002$ | $-0.0001$ | $0.0000$ | $\boxed{0.0003}$ | $\boxed{-0.0008}$ |
| $-2$ | $5.65$ | $12.9267$ | $0.4116$ | $0.0076$ | $0.0001$ | $\boxed{-0.0001}$ | $\boxed{0.0003}$ | $\boxed{-0.0005}$ | |
| $-1$ | $5.8$ | $13.3383$ | $0.4192$ | $\boxed{0.0077}$ | $\boxed{0.0000}$ | $\boxed{0.0002}$ | $-0.0002$ | | |
| $0$ | $5.95$ | $\boxed{13.7575}$ | $\boxed{0.4269}$ | $\boxed{0.0077}$ | $0.0002$ | $0.0000$ | | | |
| $1$ | $6.1$ | $\boxed{14.1844}$ | $0.4346$ | $0.0079$ | $0.0002$ | | | | |
| $2$ | $6.25$ | $14.6190$ | $0.4425$ | $0.0081$ | | | | | |
| $3$ | $6.4$ | $15.0615$ | $0.4506$ | | | | | | |
| $4$ | $6.55$ | $15.5121$ | | | | | | | |

> *▹ Gợi ý ghi: ghi đủ bảng, khoanh các ô dùng trong công thức.*

Đặt $t=\dfrac{x-5.95}{0.15}$ và biến đối xứng $u=t-\dfrac12=\dfrac{x-6.025}{0.15}$. Công thức nội suy Bessel bậc $7$ theo biến $u$ là:

$$
\begin{aligned}
P_{7}(u) &= \dfrac{y_{0} + y_{1}}{2} +\Delta y_{0}\,u +\dfrac{\Delta^{2}y_{-1} + \Delta^{2}y_{0}}{2\cdot2!}(u^2-\tfrac{1}{4}) \\
&\quad +\dfrac{\Delta^{3}y_{-1}}{3!}u(u^2-\tfrac{1}{4}) +\dfrac{\Delta^{4}y_{-2} + \Delta^{4}y_{-1}}{2\cdot4!}(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4}) +\cdots \\
 &= \dfrac{13.7575+14.1844}{2} +0.4269u +\dfrac{0.0077+0.0077}{2\cdot2!}(u^2-\tfrac{1}{4}) \\
&\quad +\dfrac{0.0000}{3!}u(u^2-\tfrac{1}{4}) +\dfrac{-0.0001+0.0002}{2\cdot4!}(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4}) +\cdots \\
 &= 13.97095 +0.4269u +0.00385(u^2-\tfrac{1}{4}) +0u(u^2-\tfrac{1}{4}) +2.083333\cdot10^{-6}\,(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4}) +\cdots
\end{aligned}
$$

Vector hệ số theo thứ tự các cơ sở là

$$
c = \bigl(13.97095;\ 0.4269;\ 0.00385;\ 0;\ 2.083333\cdot10^{-6};\ 2.5\cdot10^{-6};\ -1.388889\cdot10^{-7};\ -1.587302\cdot10^{-7}\bigr)
$$

Khai triển các tích cơ sở theo luỹ thừa của $u$ ta có bảng nhân:

| | $u^{7}$ | $u^{6}$ | $u^{5}$ | $u^{4}$ | $u^{3}$ | $u^{2}$ | $u$ | $1$ |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| $1$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $1$ |
| $u$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $1$ | $0$ |
| $(u^2-\tfrac{1}{4})$ | $0$ | $0$ | $0$ | $0$ | $0$ | $1$ | $0$ | $-0.25$ |
| $u(u^2-\tfrac{1}{4})$ | $0$ | $0$ | $0$ | $0$ | $1$ | $0$ | $-0.25$ | $0$ |
| $(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4})$ | $0$ | $0$ | $0$ | $1$ | $0$ | $-2.5$ | $0$ | $0.5625$ |
| $u(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4})$ | $0$ | $0$ | $1$ | $0$ | $-2.5$ | $0$ | $0.5625$ | $0$ |
| $(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4})(u^2-\tfrac{25}{4})$ | $0$ | $1$ | $0$ | $-8.75$ | $0$ | $16.1875$ | $0$ | $-3.515625$ |
| $u(u^2-\tfrac{1}{4})(u^2-\tfrac{9}{4})(u^2-\tfrac{25}{4})$ | $1$ | $0$ | $-8.75$ | $0$ | $16.1875$ | $0$ | $-3.515625$ | $0$ |

> *▹ Gợi ý ghi: các ô $0$ phía trên có thể để trống.*

Nhân từng hàng của bảng nhân với hệ số $c_k$ tương ứng rồi cộng theo cột, ta được dạng chính tắc:

$$
\begin{aligned}
P_{7}(u) &= -1.587302\cdot10^{-7}\,u^{7} - 1.388889\cdot10^{-7}\,u^{6} + 3.888889\cdot10^{-6}\,u^{5} \\
&\quad + 3.298611\cdot10^{-6}\,u^{4} - 8.819444\cdot10^{-6}\,u^{3} + 0.003843u^{2} + 0.426902u + 13.969989
\end{aligned}
$$

Tại $\bar x=6$, ta có $\bar t=\dfrac{6-5.95}{0.15}=\dfrac{1}{3}\approx0.333333\ \Longrightarrow\ \bar u=\bar t-\frac12=-\dfrac{1}{6}\approx-0.166667$. Tính $P_7(\bar u)$ và $P_7'(\bar u)$ bằng sơ đồ Horner chia lặp:

$$
f(6)\approx P_7(\bar u)=13.898946,\qquad \frac{dP_7}{du}\bigg|_{u=\bar u}=0.42562.
$$

Đạo hàm theo biến gốc $x$:

$$
f'(6)\approx\frac{1}{h}\,\frac{dP_7}{du}\bigg|_{u=\bar u}=\frac{0.42562}{0.15}=2.837469.
$$
