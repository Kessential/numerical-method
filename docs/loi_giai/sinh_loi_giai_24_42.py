"""Sinh loi giai Cau 24-42 tu CHINH cac ham trong interpolation/.

python docs/loi_giai/sinh_loi_giai_24_42.py
python docs/loi_giai/sinh_loi_giai_24_42.py --cau 24 25 26 --out /tmp/dao_ham.md
python docs/loi_giai/sinh_loi_giai_24_42.py --data data --eps31 1e-7
Khong sua ban Markdown sinh ra; sua van ban/du lieu o generator va data/.
"""

import argparse
import contextlib
from fractions import Fraction
import importlib.util
import io
import math
from pathlib import Path
import re
import sys

import numpy as np


GOC=Path(__file__).resolve().parents[2]
DATA=GOC/"data"


def nap(name):
    spec=importlib.util.spec_from_file_location("pps_"+name,GOC/"interpolation"/f"{name}.py")
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module


DH,TP,TK,ODE,BIEN,NHIET=(nap(n) for n in ("dao_ham_so","tich_phan_so","tich_phan_kep",
                                        "phuong_trinh_vi_phan","bai_toan_bien","phuong_trinh_nhiet"))


def so(v):
    if v is None:
        return "—"
    if isinstance(v,Fraction):
        return str(v)
    return TP.fmt(float(v),nho=0)


def bang(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers),
                      *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def doc(file):
    with contextlib.redirect_stdout(io.StringIO()):
        x,y,notes=TP.doc_bang(DATA/file)
    return x,y,notes


def cau24():
    rows=[]
    for p in (3,4,5):
        for m in range(p+1):
            w=DH.he_so_chinh_xac(p,m)
            error=-Fraction(math.prod(m-j for j in range(p+1) if j!=m),math.factorial(p+1))
            rows.append([p,m,"$("+", ".join(map(str,w))+")$",f"${error}$"])
    return r"""## Câu 24. Công thức 4, 5, 6 điểm và sai số

Đặt $x_j=x_0+jh$, $y_j=f(x_j)$, $j=0,\ldots,p$. Tại nút $x_m$, viết

$$D_m=\frac1h\sum_{j=0}^pc_jy_j.$$

Khai triển Taylor tại $x_m$ và đồng nhất hệ số đến bậc $p$ cho hệ

$$\sum_{j=0}^pc_j(j-m)^q=\begin{cases}1,&q=1,\\0,&q=0,2,\ldots,p.\end{cases}$$

Đạo hàm đa thức Lagrange cho cùng hệ số: $c_m=\sum_{j\ne m}(m-j)^{-1}$,
$c_i=\prod_{j\ne i,m}(m-j)/\prod_{j\ne i}(i-j)$ nếu $i\ne m$.
Với $f\in C^{p+1}$ trên cửa sổ và $x_m$ là một nút nội suy, phần dư đạo hàm tại nút là

$$f'(x_m)-D_m=\frac{h^p}{(p+1)!}\prod_{j\ne m}(m-j)\,f^{(p+1)}(\xi).$$

Tất cả công thức tại các vị trí trong cửa sổ được liệt kê dưới đây. Cột cuối dùng quy ước
$D_m-f'(x_m)=C h^p f^{(p+1)}(\xi)$; muốn chặn sai số thì thay đạo hàm bằng chặn tuyệt đối $M_{p+1}$.

"""+bang(["$p$","Vị trí $m$",r"$(c_0,\ldots,c_p)$","$C$"],rows)+"\n"


def cau25():
    x,y,notes=doc("dao_ham_cau25.csv")
    values={p:DH.dao_ham_bang(x,y,p,verbose=False)[0] for p in (3,4,5)}
    rows=[[i,so(xi),*[so(values[p][i]) for p in (3,4,5)]] for i,xi in enumerate(x)]
    h=(x[-1]-x[0])/(len(x)-1)
    grid=rf"$h={so(h)}$" if np.all(np.abs(np.diff(x)-h)<=1e-6*h) else "các mốc không cách đều"
    return r"""## Câu 25. Thuật toán đạo hàm bảng và áp dụng data Câu 19

**Input:** hai vector $x,y$, số điểm $p+1$, cấp đạo hàm $k=1$.
**Output:** đạo hàm gần đúng tại mọi mốc và cửa sổ mốc đã dùng.

- **Bước 0 — Xử lý dữ liệu:** đọc số, chuẩn hóa dấu trừ và dấu phẩy; loại cặp hỏng, xử lý trùng, sắp tăng theo $x$; kiểm tra còn ít nhất $p+1$ mốc.
- **Bước 1 — Chọn cửa sổ:** tại $x_i$, kết nạp $p+1$ mốc gần nhất; hòa khoảng cách chọn mốc trái, chạm biên thì lấy lệch về phía còn mốc.
- **Bước 2 — Hệ số:** lưới đều dùng các hệ số Câu 24, chia $h$; lưới không đều giải hệ mômen chuẩn hóa của Câu 26.
- **Bước 3 — Tính:** $D_i:=\sum_jw_jy_j$ trên cửa sổ đã chọn.
- **Bước 4 — Kết thúc:** trả vector $D$; kiểm tra mômen, không coi đó là kiểm tra sai số thật của bảng.

"""+rf"Data Câu 19 có {len(x)} mốc, $x\in[{so(x[0])};{so(x[-1])}]$, {grid}. " \
        +"Bảng sau áp dụng đủ ba lựa chọn $p=3,4,5$.\n\n"+bang(["$i$","$x_i$","4 điểm","5 điểm","6 điểm"],rows)+"\n"


def cau26():
    example=DH.he_so_dao_ham([0,1,2,3],0,verbose=False)
    return r"""## Câu 26. Xác định hệ số công thức đạo hàm

**Input:** $p+1$ mốc phân biệt $x_j$, điểm $\bar x$, cấp $1\le k\le p$.
**Output:** $w_j$ sao cho $f^{(k)}(\bar x)\approx\sum_jw_jf(x_j)$.

- **Bước 0 — Xử lý dữ liệu:** kiểm tra mốc hữu hạn, phân biệt, đủ số điểm; $\bar x$ hữu hạn và $k$ hợp lệ.
- **Bước 1 — Chuẩn hóa:** $s:=\max_j|x_j-\bar x|$, $z_j:=(x_j-\bar x)/s$; lập $V_{qj}:=z_j^q$, $q,j=0,\ldots,p$.
- **Bước 2 — Vế phải:** khởi tạo $b=(0,\ldots,0)$, đặt $b_k:=k!$.
- **Bước 3 — Giải:** giải $Vc=b$; $w_j:=c_j/s^k$.
- **Bước 4 — Kết thúc:** tính $\|Vc-b\|_\infty$ rồi trả $w$.

Đây là hệ nhận được bằng đồng nhất Taylor, nên công thức đúng với mọi đa thức bậc không quá $p$.
Chuẩn hóa giảm sự chênh thang giữa các hàng mômen.

"""+r"Ví dụ nút $(0,1,2,3)$, $\bar x=0$, $k=1$ cho $w=("+", ".join(so(v) for v in example["trong_so"])+")$.\n"


def _gauss(f,a,b,n=128):
    x,w=np.polynomial.legendre.leggauss(n)
    return (b-a)/2*float(w@np.array([f((a+b)/2+(b-a)/2*z) for z in x]))


def cau27():
    rows=[]
    bounds=[]
    names={"diem_giua":"Điểm giữa","hinh_thang":"Hình thang","simpson":"Simpson"}
    for key,(f,a,b,eps,m2,m4) in TP.bai_27().items():
        reference=_gauss(f,a,b)
        bounds.append([key,so(m2),so(m4),so(reference)])
        for method in names:
            result=TP.tich_phan_sai_so(f,a,b,eps,method,m4 if method=="simpson" else m2,verbose=False)
            if abs(result["gia_tri"]-reference)>result["sai_so"]+2e-12:
                raise ValueError(f"C27{key}: sai so vuot chan ly thuyet")
            rows.append([key,names[method],result["n"],so(result["gia_tri"]),so(result["sai_so"]),so(eps)])
    return r"""## Câu 27. Tích phân hàm số với sai số cho trước

Đọc đúng các biểu thức của đề:
$f_a=e^{-x^2}$ trên $[0,2]$; $f_b=(1+x^2)^{-1}$ trên $[1,3]$;
$f_c=[\ln(\ln(2x))]^{-1}$ trên $[2,5]$;
$f_d=(x^2+3x+1)^{-1/2}$ trên $[1,3]$.

Với $L=b-a$, $h=L/n$:

$$M_n=h\sum_{i=0}^{n-1}f(a+(i+1/2)h),\qquad |I-M_n|\le\frac{LM_2h^2}{24},$$
$$T_n=h\left(\frac{f(a)+f(b)}2+\sum_{i=1}^{n-1}f(a+ih)\right),\qquad |I-T_n|\le\frac{LM_2h^2}{12},$$
$$S_n=\frac h3\left(f(a)+f(b)+4\sum_{i\ \mathrm{lẻ}}f(a+ih)+2\sum_{0<i<n,\ i\ \mathrm{chẵn}}f(a+ih)\right),\quad |I-S_n|\le\frac{LM_4h^4}{180}.$$

Chọn $n$ nhỏ nhất theo các bất đẳng thức trên với các chặn bảo thủ dưới đây; Simpson làm tròn lên số chẵn.
Các chặn không lấy bằng cách dò cực đại trên một lưới hữu hạn.

- Ý a: $f''=(4x^2-2)e^{-x^2}$, $f^{(4)}=(16x^4-48x^2+12)e^{-x^2}$; xét các điểm tới hạn cho $M_2=2,M_4=12$.
- Ý b: từ $f''=(6x^2-2)/(1+x^2)^3$ và $f^{(4)}=(24-240x^2+120x^4)/(1+x^2)^5$, dùng $x\ge1$ suy ra các chặn $2,30$ là đủ.
- Ý c: đặt $u=\ln(2x)$, $v=\ln u$. Các $|v^{(j)}|$ và $1/v$ giảm trên đoạn nên chặn $|f''|,|f^{(4)}|$ bằng giá trị biểu thức đạo hàm tại $x=2$. Cụ thể
  $f''=2v'^2/v^3-v''/v^2$,
  $f^{(4)}=24v'^4/v^5-36v'^2v''/v^4+(6v''^2+8v'v''')/v^3-v^{(4)}/v^2$.
- Ý d: đặt $Q=x^2+3x+1\ge5$, $Q'\le9$; công thức đạo hàm cho $M_2=2,M_4=40$ là chặn đủ.

"""+bang(["Ý","$M_2$","$M_4$","Giá trị đối chiếu"],bounds)+"\n\n"+bang(
        ["Ý","Phương pháp","$n$","$I_n$","Chặn $|I-I_n|$",r"$\varepsilon$"],rows)+r"""

Giá trị đối chiếu tính riêng bằng Gauss–Legendre 128 điểm; ý a,b,d còn có thể đối chiếu qua erf, arctan và nguyên hàm logarit. Việc thỏa sai số dựa vào chặn đạo hàm, không dựa vào giá trị đối chiếu.
"""


def cau28():
    rows=[]
    for file,label in [("tich_phan_cau19.csv","C19"),("tich_phan_cau11.csv","C11"),("tich_phan_gk20251.csv","GK20251 Đề 1")]:
        x,y,_=doc(file)
        for part,end in (("a",40),("b",60)):
            if len(x)<=end:
                raise ValueError(f"{file} khong du {end+1} moc")
            xs,ys=x[:end+1],y[:end+1]
            if part=="b":
                if np.any(xs<0):
                    raise ValueError("C28b: sqrt(x) can x>=0")
                ys=xs*ys+np.sqrt(xs)
            for method,degree in [("diem_giua",4),("hinh_thang",4),("simpson",4),*(('newton_cotes',n) for n in (4,5,6))]:
                result=TP.tich_phan_bang(xs,ys,method,degree,verbose=False)
                error=TP.sai_so_bang(xs,ys,method,degree)
                name={"diem_giua":"Điểm giữa","hinh_thang":"Hình thang","simpson":"Simpson"}.get(method,f"NC{degree}")
                if result["hon_hop"]:
                    name+=" + khối dư bậc thấp"
                rows.append([label,part,f"$[{so(xs[0])};{so(xs[-1])}]$",name,so(result["gia_tri"]),so(error)])
    return r"""## Câu 28. Tích phân các bảng số liệu

Ý a dùng 41 mốc $x_0,\ldots,x_{40}$; ý b dùng 61 mốc $x_0,\ldots,x_{60}$ và đổi tung độ thành
$g_i=x_i y_i+\sqrt{x_i}$ (**có căn bậc hai**, không phải $x_i$). Tính tương tự cho data C11 và data GK20251 Đề 1 đang có trong project.

Với lưới gốc bước $h$, hình thang dùng mọi cặp mốc kế tiếp. Điểm giữa dùng khối độ dài $2h$, giá trị giữa là $y_{2j+1}$; Simpson dùng từng bộ ba mốc. Newton–Cotes bậc 4,5,6 ghép các khối tương ứng; không bỏ đoạn dư.

$$I_{\rm NC}\approx h\sum_{\text{khối}}\sum_{j=0}^{n}A_j y_{L+j},\qquad A_j=\int_0^n\prod_{k\ne j}\frac{t-k}{j-k}\,dt.$$

Với hai lưới cùng quy tắc, ghi $E_R=|I_h-I_{2h}|/(2^r-1)$, $r=2$ cho điểm giữa/hình thang, $4$ cho Simpson; Newton–Cotes có $r=n+2$ khi $n$ chẵn, $n+1$ khi $n$ lẻ.
Nếu có đoạn dư hoặc lưới thô không chia khối đúng, không dùng bậc đó để gán sai số: ký hiệu “—”. Đây chỉ là ước lượng; bảng số liệu không đủ để có chặn chắc chắn cho hàm thật.

"""+bang(["Nguồn","Ý","Đoạn","Công thức","Tích phân","$E_R$"],rows)+"\n"


def cau29():
    return r"""## Câu 29. Thuật toán tích phân xác định

### a) Cho hàm số và độ chính xác

**Input:** $f,a,b,\varepsilon>0$, phương pháp, chặn đạo hàm nếu có, số lần tối đa $N$.
**Output:** tích phân gần đúng, chặn hoặc ước lượng sai số và trạng thái dừng.

- **Bước 0 — Xử lý dữ liệu:** $a<b$ hữu hạn, $\varepsilon>0$, $N\ge1$; hàm hữu hạn tại các điểm cần dùng; chặn đạo hàm không âm.
- **Bước 1 — Có chặn:** dùng $E\le(b-a)M_rh^r/C$ với $(r,C)=(2,24),(2,12),(4,180)$ tương ứng điểm giữa, hình thang, Simpson; chọn $n=\lceil[((b-a)^{r+1}M_r)/(C\varepsilon)]^{1/r}\rceil$, sửa chẵn cho Simpson rồi tính tổng.
- **Bước 2 — Không có chặn:** khởi tạo $n=1$ (Simpson: 2); tính $I_n$. Lặp: tính $I_{2n}$, $E=|I_{2n}-I_n|/(2^r-1)$, cập nhật $n:=2n$; nếu $E\le\varepsilon$ thì trả về, ghi “ước lượng”.
- **Bước 3 — Không hội tụ:** hết $N$ lần thì báo không hội tụ và trả số cuối để tham khảo.

### b) Cho bảng số liệu

**Input:** $x_i,y_i$, phương pháp, bậc Newton–Cotes nếu dùng.
**Output:** tích phân trên $[x_0,x_n]$, đóng góp từng khối và ước lượng nếu đủ điều kiện.

- **Bước 0 — Xử lý dữ liệu:** loại cặp không hợp lệ, xử lý trùng và sắp $x$ tăng; kiểm tra đủ điểm. Hình thang cho mốc bất kỳ; điểm giữa, Simpson, Newton–Cotes cần mốc cách đều.
- **Bước 1 — Chia khối:** hình thang dùng từng khoảng, điểm giữa/Simpson dùng khối hai khoảng; Newton–Cotes dùng $n$ khoảng mỗi khối, báo rõ khối cuối nếu bậc thấp hơn.
- **Bước 2 — Cộng:** tính tổng các đóng góp theo công thức tương ứng.
- **Bước 3 — Sai số:** lấy cách một mốc để tạo lưới thô nếu giữ đúng hai đầu và cùng quy tắc, khi đó ước lượng Richardson; không đủ điều kiện thì báo không xác định được từ hai lưới.
- **Bước 4 — Kết thúc:** trả kết quả. Muốn có chặn nghiêm ngặt cần thêm giả thiết về đạo hàm hoặc mô hình sai số dữ liệu.
"""


def cau30():
    rows=[]
    for n in (4,5,6):
        w=TP.he_so_newton_cotes(n)
        exact=n+1 if n%2==0 else n
        q=exact+1
        c=(sum(wj*j**q for j,wj in enumerate(w))-Fraction(n**(q+1),q+1))/math.factorial(q)
        rows.append([n,"$("+", ".join(map(str,w))+")$",exact,str(c)])
    return r"""## Câu 30. Hệ số Newton–Cotes

**Input:** bậc $n\ge1$ của đa thức nội suy, $h=(b-a)/n$.
**Output:** vector $A$ sao cho $I\approx h\sum_jA_jf(a+jh)$.

- **Bước 0 — Xử lý dữ liệu:** kiểm tra $n$ nguyên dương; code giới hạn đến 20 để tránh lạm dụng công thức bậc cao kém điều kiện.
- **Bước 1 — Đa thức cơ sở:** với mỗi $j=0,\ldots,n$, khởi tạo $L_j=1$; lần lượt nhân $(t-k)/(j-k)$ với $k\ne j$ để thu các hệ số $c_\ell$.
- **Bước 2 — Tích phân:** $A_j:=\sum_\ell c_\ell n^{\ell+1}/(\ell+1)$; mọi phép tính dùng phân số.
- **Bước 3 — Kiểm tra:** $A_j=A_{n-j}$, $\sum_jA_j=n$, $\sum_jA_jj^q=n^{q+1}/(q+1)$ đến bậc chính xác.
- **Bước 4 — Kết thúc:** trả $A$. Nếu dùng quy ước $I\approx(b-a)\sum H_jy_j$ thì $H_j=A_j/n$.

"""+bang(["$n$",r"$(A_0,\ldots,A_n)$","Bậc chính xác","Hệ số Taylor đầu của $Q-I$"],rows)+r"""

Cột cuối nhân $h^{q+1}f^{(q)}$ với $q$ bằng bậc chính xác cộng 1; sai số ghép có bậc $n+2$ khi $n$ chẵn, $n+1$ khi $n$ lẻ, với giả thiết đủ trơn.
"""


def cau31(eps):
    rows=[]
    for key,(f,a,b,c,d) in TK.BAI_31.items():
        if key=="a":
            reference=_gauss(lambda x:math.exp(x*x)*(math.sin(x+5)-math.sin(x+2)),a,b)
        else:
            reference=_gauss(lambda x:math.asinh(3/x)-math.asinh(1/x)+x*(math.sqrt(x*x+9)-math.sqrt(x*x+1)),a,b)
        for method in ("hinh_thang","simpson"):
            result=TK.tich_phan_thich_nghi(f,a,b,c,d,eps,method,verbose=False)
            if not result["hoi_tu"]:
                raise ValueError("C31 khong hoi tu voi N mac dinh")
            rows.append([key,"Hình thang" if method=="hinh_thang" else "Simpson",result["nx"],result["ny"],
                         so(result["gia_tri"]),so(result["sai_so"]),so(abs(result["gia_tri"]-reference))])
    return r"""## Câu 31. Tích phân kép

Đặt $h_x=(b-a)/n_x$, $h_y=(d-c)/n_y$. Từ áp dụng liên tiếp công thức một chiều:

$$Q=h_xh_y\sum_{i=0}^{n_x}\sum_{j=0}^{n_y}w_i v_j f(a+ih_x,c+jh_y).$$

Hình thang dùng trọng số $(1/2,1,\ldots,1,1/2)$ mỗi chiều. Simpson cần hai số khoảng chẵn, trọng số $(1,4,2,\ldots,4,1)/3$.
Đặt $M_{x,r}=\max_D|\partial_x^rf|$, $M_{y,r}=\max_D|\partial_y^rf|$:

$$|I-T|\le\frac{(b-a)(d-c)}{12}(h_x^2M_{x,2}+h_y^2M_{y,2}),$$
$$|I-S|\le\frac{(b-a)(d-c)}{180}(h_x^4M_{x,4}+h_y^4M_{y,4}).$$

Để thấy các chặn, tách sai số thành $(I_x-Q_x)I_yf+Q_x(I_y-Q_y)f$; trọng số hai quy tắc dương, tổng đúng bằng độ dài đoạn, rồi áp dụng chặn một chiều cho từng hạng.

Áp dụng với $f_a=e^{x^2}\cos(x+y)$ trên $[0,1]\times[2,5]$ và
$f_b=(1+xy)/\sqrt{x^2+y^2}$ trên $[0,1]\times[1,3]$ (**mẫu có căn**).
Đề không cho bước hoặc độ chính xác; ở đây gấp đôi cả hai chiều đến ngưỡng ước lượng Richardson
"""+rf"$\varepsilon={so(eps)}$."+"\n\n"+bang(["Ý","Phương pháp","$n_x$","$n_y$","$Q$","$E_R$","Lệch đối chiếu"],rows)+r"""

Đối chiếu độc lập bằng tích phân theo $y$ trước: ý a có tích phân trong $e^{x^2}[\sin(x+5)-\sin(x+2)]$; ý b có nguyên hàm theo $y$ là $\operatorname{arsinh}(y/x)+x\sqrt{x^2+y^2}$ với $x>0$, liên tục theo giới hạn ở $x=0$. Tích phân một chiều còn lại tính Gauss–Legendre 128 điểm để kiểm tra.
"""


def _do_cau(c):
    if 32<=c<=39:
        report=ODE.tao_bao_cao(c)
    elif c in (40,41):
        report=BIEN.tao_bao_cao(c)
    else:
        report=NHIET.tao_bao_cao(c)
    # Ha mot cap de ghep vao tai lieu; giu cac bang va cong thuc sinh tu ham giai.
    report=re.sub(r"(?m)^(#{1,5}) ",lambda m:m.group(1)+"# ",report)
    report=report.replace("`python phuong_trinh_vi_phan.py", "`python interpolation/phuong_trinh_vi_phan.py")
    return report


def main():
    global DATA
    parser=argparse.ArgumentParser(description="Sinh loi giai cac cau con lai 24-42")
    parser.add_argument("--cau",type=int,nargs="+",choices=range(24,43))
    parser.add_argument("--data",type=Path,default=DATA)
    parser.add_argument("--eps31",type=float,default=1e-6)
    parser.add_argument("--out",type=Path,default=Path(__file__).with_name("loi_giai_cau24_42.md"))
    args=parser.parse_args()
    DATA=args.data.resolve()
    cases=sorted(set(args.cau or range(24,43)))
    functions={24:cau24,25:cau25,26:cau26,27:cau27,28:cau28,29:cau29,30:cau30,31:lambda:cau31(args.eps31)}
    lines=["# LỜI GIẢI BÀI TẬP PHƯƠNG PHÁP SỐ — CÂU 24–42", "",
           "Sinh từ các hàm tổng quát trong `interpolation/`; số liệu bảng ở `data/`. Không sửa trực tiếp bản sinh.", "",
           "Đối chiếu đề gốc `BaitapPPS_2026 (1).pdf`: C28b có căn √x; C31b có căn √(x²+y²). "
           "C41 bổ sung giả thiết biên thuần nhất tương ứng C40; C42a giữ π bằng bước thực π/315. "
           "C42b,c không tương thích dữ kiện tại góc t=0, ưu tiên biên tại các nút đầu mút.", ""]
    try:
        for c in cases:
            print(f"Dang giai Cau {c}...",flush=True)
            lines.append(functions[c]() if c in functions else _do_cau(c))
        content="\n\n".join(lines).rstrip()+"\n"
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(content,encoding="utf-8")
    except (ValueError,OSError,ArithmeticError) as exc:
        parser.exit(2,f"Loi: chua ghi loi giai: {exc}\n")
    print(f"Da ghi {args.out}; {len(cases)} cau.")


if __name__=="__main__":
    main()
