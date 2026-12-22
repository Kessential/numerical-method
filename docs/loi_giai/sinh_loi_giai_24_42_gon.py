"""Sinh loi giai Cau 24-42 xep theo bai hoc: van ban o mau_loi_giai_24_42.md, so lieu tu interpolation/ va data/.

python docs/loi_giai/sinh_loi_giai_24_42_gon.py   ->  loi_giai_cau24_42_gon.md (loi giai) va
                                                      thuat_toan_cau24_30.md (chi thuat toan cua bai 1)
python docs/loi_giai/sinh_loi_giai.py tex         ->  loi_giai_bai_tap.tex / .pdf tong hop Cau 3-42 (goi tex_phan() o day)
Khong sua file sinh ra; sua van ban o mau_loi_giai_24_42.md.
"""

import math
from fractions import Fraction
from pathlib import Path
import re
import sys

import numpy as np

THU_MUC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC))
from sinh_loi_giai_24_42 import BIEN, DH, NHIET, ODE, TK, TP, _gauss, doc  # noqa: E402


# ===== CAC HAM CONG CU =====

def so(v, nd=6):
    """So LaTeX: toi da nd chu so thap phan, |v|<1e-4 hoac >=1e8 ghi a.10^k; v=0 ghi 0."""
    if isinstance(v, Fraction):
        if v.denominator == 1:
            return str(v.numerator)
        return ("-" if v < 0 else "") + rf"\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"
    v = float(v)
    if v == 0:
        return "0"
    if abs(v) < 1e-4 or abs(v) >= 1e8:
        m, e = f"{v:.6e}".split("e")
        m = m.rstrip("0").rstrip(".")
        return rf"{m}\cdot10^{{{int(e)}}}"
    s = f"{v:.{nd}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def d(v, nd=6):
    return f"${so(v, nd)}$"


def vec(u, nd=6):
    return "$" + (so(u[0], nd) if len(u) == 1 else "(" + ";\\ ".join(so(v, nd) for v in u) + ")") + "$"


def bang(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers),
                      *("| " + " | ".join(map(str, r)) + " |" for r in rows)])


def dau_cuoi(n):
    """3 chi so dau, 3 chi so cuoi cua 0..n."""
    return [0, 1, 2, n - 2, n - 1, n]


def gop_phan_so(w):
    """Vector phan so -> (mau chung, cac tu nguyen)."""
    mau = math.lcm(*(x.denominator for x in w))
    return mau, [int(x * mau) for x in w]


def he_so_gop(w):
    mau, tu = gop_phan_so(w)
    uoc = math.gcd(*tu)
    if uoc > 1:
        return rf"\frac{{{uoc}}}{{{mau}}}[" + ",\\ ".join(str(t // uoc) for t in tu) + "]"
    return rf"\frac1{{{mau}}}[" + ",\\ ".join(map(str, tu)) + "]"


def to_hop(tu, chi_so):
    """Tong cac tu*y_{chi so}, bo he so 0 va he so 1."""
    s = ""
    for t, i in zip(tu, chi_so):
        if t == 0:
            continue
        dau = "-" if t < 0 else ("+" if s else "")
        s += dau + ("" if abs(t) == 1 else str(abs(t))) + f"y_{{{i}}}"
    return s


# ===== DAO HAM =====

def c24():
    out = []
    for p in (3, 4, 5):
        rows = []
        for m in range(p + 1):
            r = Fraction((-1) ** (p - m) * math.factorial(m) * math.factorial(p - m), math.factorial(p + 1))
            tich = Fraction(math.prod(m - j for j in range(p + 1) if j != m), math.factorial(p + 1))
            assert r == tich
            w = DH.he_so_chinh_xac(p, m)
            # Kiem tra mo men: dung voi da thuc bac <= p.
            assert all(sum(c * (j - m) ** q for j, c in enumerate(w)) == (q == 1) for q in range(p + 1))
            rows.append([m, f"${he_so_gop(w)}$", rf"${so(r)}\,h^{p}f^{{({p + 1})}}(\xi)$"])
        out.append(f"**$p={p}$ ({p + 1} điểm)**\n\n" + bang(["$m$", "$A$", "$R$"], rows))
    return "\n\n".join(out)


def c25_bang():
    x, y, _ = doc("dao_ham_cau25.csv")
    n = len(x) - 1
    return x, y, n, (x[-1] - x[0]) / n


def c25_dl():
    x, y, n, h = c25_bang()
    return (rf"$n+1={n + 1}$ mốc cách đều $x_i={so(x[0])}+{so(h)}\,i$, $h={so(h)}$. "
            rf"Chọn $i=0,\,1,\,{n // 2},\,{n - 1},\,{n}$. Các $y$ cần dùng:")


def c25():
    x, y, n, h = c25_bang()
    chon = [0, 1, n // 2, n - 1, n]
    can = sorted({j for p in (3, 4, 5) for i in chon
                  for j in range(min(max(i - -(-p // 2), 0), n - p), min(max(i - -(-p // 2), 0), n - p) + p + 1)})
    nhom, cu = [], None
    for j in can:
        if cu is None or j != cu + 1:
            nhom.append([])
        nhom[-1].append(j)
        cu = j
    out = []
    for g in nhom:
        out.append(bang(["$i$", *map(str, g)], [["$x_i$", *(d(x[j], 10) for j in g)],
                                                ["$y_i$", *(d(y[j], 10) for j in g)]]))
    kq = {}
    for p in (3, 4, 5):
        dong, rows = [], []
        for i in chon:
            k = min(max(i - -(-p // 2), 0), n - p)
            m = i - k
            w = DH.he_so_chinh_xac(p, m)
            gia_tri = float(sum(float(c) * y[k + j] for j, c in enumerate(w)) / h)
            # Doi chieu: dao ham da thuc noi suy tai t=m (numpy), khong dung chon_moc vi hoa khoang cach bi lam tron.
            c = np.linalg.solve(np.vander(np.arange(p + 1.0) - m, increasing=True), y[k:k + p + 1])
            assert abs(gia_tri - c[1] / h) < 1e-9, (p, i, gia_tri, c[1] / h)
            kq[p, i] = gia_tri
            mau, tu = gop_phan_so(w)
            dong.append(rf"D_{{{i}}}=f'({so(x[i])})&\approx\frac1{{{mau}h}}\big({to_hop(tu, range(k, k + p + 1))}\big)"
                        rf"={so(gia_tri)}&&(k={k},\ m={m})")
        out.append(f"**$p={p}$ ({p + 1} điểm)**\n\n$$\\begin{{aligned}}\n" + "\\\\\n".join(dong) + "\n\\end{aligned}$$")
    out.append("**Kết quả**\n\n" + bang(["$i$", "$x_i$", "$y_i$", "$f'(x_i)$, $p=3$", "$p=4$", "$p=5$"],
                                       [[i, d(x[i]), d(y[i], 10), *(d(kq[p, i]) for p in (3, 4, 5))] for i in chon]))
    return "\n\n".join(out)


# ===== TICH PHAN =====

def c30():
    rows = []
    for n in (4, 5, 6):
        w = TP.he_so_newton_cotes(n)
        q = (n + 1 if n % 2 == 0 else n) + 1
        c = (Fraction(n ** (q + 1), q + 1) - sum(a * j ** q for j, a in enumerate(w))) / math.factorial(q)
        rows.append([n, f"${he_so_gop(w)}$", rf"${so(c)}\,h^{q + 1}f^{{({q})}}(\xi)$"])
    return bang(["$n$", "$A$", r"$R=\int f-hAY^T$ (một khối)"], rows)


TEN = {"diem_giua": "Điểm giữa", "hinh_thang": "Hình thang", "simpson": "Simpson"}


def _bai27():
    goc = TP.bai_27()
    q = 5.0
    return {
        "a": (r"\int_0^2e^{-x^2}dx", r"10^{-5}", 2.0, 12.0, 6,
              r"$f''=(4x^2-2)e^{-x^2}$, $f^{(4)}=(16x^4-48x^2+12)e^{-x^2}$, đều đạt $\max\lvert\cdot\rvert$ tại $x=0$"),
        "b": (r"\int_1^3\frac{dx}{1+x^2}", r"10^{-6}", 0.5, 3.0, 8,
              r"$f''=\dfrac{2(3x^2-1)}{(1+x^2)^3}$, $f^{(4)}=\dfrac{24(5x^4-10x^2+1)}{(1+x^2)^5}$, đều đạt $\max\lvert\cdot\rvert$ tại $x=1$"),
        "c": (r"\int_2^5\frac{dx}{\ln(\ln(2x))}", r"10^{-7}", goc["c"][4], goc["c"][5], 9,
              r"$v=\ln(\ln 2x)$: $f''=\dfrac{2v'^2}{v^3}-\dfrac{v''}{v^2}$, $f^{(4)}=\dfrac{24v'^4}{v^5}-\dfrac{36v'^2v''}{v^4}+\dfrac{6v''^2+8v'v'''}{v^3}-\dfrac{v^{(4)}}{v^2}$, đều đạt $\max\lvert\cdot\rvert$ tại $x=2$"),
        "d": (r"\int_1^3\frac{dx}{\sqrt{x^2+3x+1}}", r"0.5\cdot10^{-5}",
              2 * q ** -1.5 + 3.75 * q ** -2.5, 24 * q ** -2.5 + 150 * q ** -3.5 + 164.0625 * q ** -4.5, 7,
              r"$Q=x^2+3x+1$: $f''=2Q^{-3/2}+\frac{15}4Q^{-5/2}$, $f^{(4)}=24Q^{-5/2}+150Q^{-7/2}+\frac{2625}{16}Q^{-9/2}$, giảm trên $[1,3]$ nên $\max$ tại $x=1$ ($Q=5$)"),
    }


def c27():
    out = []
    for y, (tex, eps_tex, m2, m4, nd, ly_do) in _bai27().items():
        f, a, b, eps, _, _ = TP.bai_27()[y]
        dung = _gauss(f, a, b)
        rows = []
        for pp in TEN:
            M = m4 if pp == "simpson" else m2
            # Lam tron len ~1e-12 de chan khong hut do sai so may.
            r = TP.tich_phan_sai_so(f, a, b, eps, pp, M * (1 + 1e-12), verbose=False)
            assert abs(r["gia_tri"] - dung) <= r["sai_so"] + 1e-12 and r["sai_so"] <= eps * (1 + 1e-9), (y, pp)
            n = r["n"]
            h = (b - a) / n
            nut = [a + (i + .5) * h for i in range(n)] if pp == "diem_giua" else [a + i * h for i in range(n + 1)]
            gt = [f(nut[i]) for i in dau_cuoi(len(nut) - 1)]
            rows.append([TEN[pp], n, d(h), vec(gt[:3]), vec(gt[3:]), f"${r['gia_tri']:.{nd}f}$", d(r["sai_so"])])
        out.append(rf"**{y})** $\displaystyle {tex}$, $\varepsilon={eps_tex}$. {ly_do}: $M_2={so(m2)}$, $M_4={so(m4)}$." + "\n\n"
                   + bang(["Phương pháp", "$n$", "$h$", "3 giá trị $f$ đầu", "3 giá trị $f$ cuối", "$I_n$", r"$\Delta I$"], rows))
    out.append(r"(Điểm giữa: các giá trị $f$ lấy tại $x_i+\frac h2$.)")
    return "\n\n".join(out)


def c28():
    out = []
    for file, nhan in (("tich_phan_cau19.csv", "data Câu 19"), ("tich_phan_cau11.csv", "data Câu 11"),
                       ("tich_phan_gk20251.csv", "data GK20251 (Đề 1)")):
        x, y, _ = doc(file)
        for y_ten, cuoi in (("a", 40), ("b", 60)):
            xs, g = x[:cuoi + 1], y[:cuoi + 1]
            if y_ten == "b":
                g = xs * g + np.sqrt(xs)
            h = (xs[-1] - xs[0]) / cuoi
            cs = dau_cuoi(cuoi)
            sl, sc = math.fsum(g[1:cuoi:2]), math.fsum(g[2:cuoi:2])
            kq = {pp: TP.tich_phan_bang(xs, g, pp, verbose=False)["gia_tri"] for pp in TEN}
            assert abs(kq["diem_giua"] - 2 * h * sl) < 1e-9
            assert abs(kq["hinh_thang"] - h / 2 * (g[0] + g[-1] + 2 * sl + 2 * sc)) < 1e-9
            assert abs(kq["simpson"] - h / 3 * (g[0] + g[-1] + 4 * sl + 2 * sc)) < 1e-9
            nc = {v: TP.tich_phan_bang(xs, g, "newton_cotes", v, verbose=False) for v in (4, 5, 6)}
            rows = [[TEN[pp], "", "", f"${kq[pp]:.7f}$", d(TP.sai_so_bang(xs, g, pp))] for pp in TEN]
            for v, r in nc.items():
                e = TP.sai_so_bang(xs, g, "newton_cotes", v)
                khoi = [b[3] for b in r["khoi"]]
                ghi = f"{len(khoi)} khối"
                if r["hon_hop"]:
                    ghi = f"{len(khoi) - 1} khối bậc {v} + 1 khối bậc {r['khoi'][-1][2]}"
                if e is None:
                    khac = 6 if v == 4 else 4
                    e_tex = d(abs(r["gia_tri"] - nc[khac]["gia_tri"])) + rf" ($\lvert I_{{NC{v}}}-I_{{NC{khac}}}\rvert$)"
                else:
                    e_tex = d(e)
                rows.append([f"NC $n={v}$ ({ghi})", vec(khoi[:3]), vec(khoi[-3:]), f"${r['gia_tri']:.7f}$", e_tex])
            tich = r"\int_{x_0}^{x_{40}}f\,dx" if y_ten == "a" else r"\int_{x_0}^{x_{60}}\big[xf(x)+\sqrt x\big]dx"
            out.append(
                rf"**{nhan}, ý {y_ten})** $\displaystyle {tich}$ trên $[{so(xs[0])};{so(xs[-1])}]$, $n={cuoi}$, $h={so(h)}$." + "\n\n"
                + bang(["$i$", *map(str, cs)], [["$x_i$", *(d(xs[i]) for i in cs)], ["$g_i$", *(d(g[i], 7) for i in cs)]])
                + "\n\n" + rf"$g_0+g_{{{cuoi}}}={so(g[0] + g[-1])}$, $S_l={so(sl)}$, $S_c={so(sc)}$." + "\n\n"
                + bang(["Công thức", "3 khối đầu $I_c$", "3 khối cuối $I_c$", "$I$", r"$\Delta I$"], rows))
    return "\n\n".join(out)


def c31():
    out = []
    for y, tex in (("a", r"\iint_De^{x^2}\cos(x+y)\,dxdy,\ D=[0,1]\times[2,5]"),
                   ("b", r"\iint_D\frac{1+xy}{\sqrt{x^2+y^2}}\,dxdy,\ D=[0,1]\times[1,3]")):
        f, a, b, c, dd = TK.BAI_31[y]
        rows = []
        for pp in ("hinh_thang", "simpson"):
            r = TK.tich_phan_thich_nghi(f, a, b, c, dd, 1e-6, pp, verbose=False)
            assert r["hoi_tu"]
            n = r["nx"]
            w = TK._trong_so(n, pp)
            X, Y = np.linspace(a, b, n + 1), np.linspace(c, dd, n + 1)
            G = np.array([(dd - c) / n * float(w @ f(xi, Y)) for xi in X])
            assert abs((b - a) / n * float(w @ G) - r["gia_tri"]) < 1e-10
            cs = dau_cuoi(n)
            rows.append([TEN[pp], f"${n}$", vec(G[cs[:3]]), vec(G[cs[3:]]), f"${r['gia_tri']:.7f}$", d(r["sai_so"])])
        out.append(rf"**{y})** $\displaystyle {tex}$" + "\n\n"
                   + bang(["Phương pháp", "$n_x=n_y$", "$G_0,G_1,G_2$", "$G_{n-2},G_{n-1},G_n$", "$Q$", r"$\Delta Q$"], rows))
    return "\n\n".join(out)


# ===== PHUONG TRINH VI PHAN =====

DE33 = {
    "a": r"$y'=-2y$, $y(0)=1$, $t\in[0,100]$",
    "b": r"$y'=ty^3\sin(t+y)$, $y(0)=-0.2$, $t\in[0,10]$",
    "c": r"$y''=(t+y)\cos(1+y')$, $y(0)=1$, $y'(0)=-1$, $t\in[0,20]$",
    "d": r"$y'''=\dfrac{(1+ty')\sin(1+yy')}{1+y^2+(y'')^2}$, $y(0)=1$, $y'(0)=0.5$, $y''(0)=-1$, $t\in[0,10]$",
    "e": r"$x'=0.5x(1-x)-0.15xy$, $y'=-0.3y+0.2xy$, $x(0)=0.7$, $y(0)=0.5$, $t\in[0,2000]$",
    "f": r"$x'=0.4x\big(1-\frac x{20}\big)+0.4y-0.3xz$, $y'=0.7y\big(1-\frac y{25}\big)-0.4y-0.4yz$, $z'=-0.3z+0.35(x+y)z$, "
         r"$x(0)=12$, $y(0)=18$, $z(0)=8$, $t\in[0,1500]$",
}
HA_CAP = {
    "a": r"$U=(y)$, $F=(-2y)$",
    "b": r"$U=(y)$, $F=(ty^3\sin(t+y))$",
    "c": r"$U=(y,v)$, $v=y'$, $F=\big(v,\ (t+y)\cos(1+v)\big)$",
    "d": r"$U=(y,v,w)$, $v=y'$, $w=y''$, $F=\Big(v,\ w,\ \dfrac{(1+tv)\sin(1+yv)}{1+y^2+w^2}\Big)$",
    "e": r"$U=(x,y)$",
    "f": r"$U=(x,y,z)$",
}
TEN_ODE = {"euler_hien": "Euler hiện", "euler_an": "Euler ẩn", "hinh_thang": "Hình thang",
           "rk2_c34": "RK2 Câu 34", "rk3_c35": "RK3 Câu 35", "rk3": "RK3", "rk4": "RK4",
           **{f"ab{s}_am{s}": f"AB{s}–AM{s}" for s in range(2, 6)}}


def chay(y, pp, h=None):
    """(nghiem tinh duoc, buoc loi hoac None): khong tu thay h khi phuong phap dung som."""
    b = ODE.BAI_CAU_33[y]
    h = b.h if h is None else h
    try:
        return ODE.giai_he(b.f, 0, b.T, b.y0, h, pp), None
    except ValueError as exc:
        buoc = int(re.search(r"tại bước (\d+)", str(exc)).group(1))
        return ODE.giai_he(b.f, 0, (buoc - 1) * h, b.y0, h, pp), buoc


def bang_ode(y, pps, h=None):
    b = ODE.BAI_CAU_33[y]
    hh = b.h if h is None else h
    n = round(b.T / hh)
    kq = {pp: chay(y, pp, h) for pp in pps}
    rows = []
    for i in dau_cuoi(n):
        rows.append([i, d(i * hh), *(vec(kq[pp][0][i][1]) if i < len(kq[pp][0]) else "—" for pp in pps)])
    text = bang(["$i$", "$t_i$", *(TEN_ODE[pp] for pp in pps)], rows)
    loi = [(pp, r, s) for pp, (r, s) in kq.items() if s is not None]
    if loi:
        text += "\n\n" + " ".join(
            rf"{TEN_ODE[pp]}: không tính được bước ${s}$ (giá trị cuối $y_{{{s - 1}}}={so(r[-1][1][0])}$ tại $t={so((s - 1) * hh)}$)." for pp, r, s in loi)
    return text


def khoi_ode(pps, de=True):
    out = []
    for y in "abcdef":
        b = ODE.BAI_CAU_33[y]
        n = round(b.T / b.h)
        dau = rf"**33{y})** {DE33[y]}, $h={so(b.h)}$, $n={n}$. {HA_CAP[y]}." if de else rf"**33{y})** $h={so(b.h)}$, $n={n}$."
        nhom = [pps] if len(pps) < 4 or len(b.y0) < 2 else [pps[:2], pps[2:]]
        out.append(dau + "\n\n" + "\n\n".join(bang_ode(y, g) for g in nhom))
        if y == "a":
            out.append(rf"Nghiệm đúng $y=e^{{-2t}}$: $y(100)={so(math.exp(-200))}$.")
        if y == "b":
            out.append(r"$h=0.1$ quá lớn: gần $t=10$ nghiệm bám nhánh $t+y\approx2\pi$, $\frac{\partial F}{\partial y}\approx ty^3\approx-510$ nên $h\lambda\approx-51$ (bài toán cứng). Tính lại với $h=0.001$:")
            out.append(bang_ode("b", pps, 0.001))
        if y == "c" and "ab5_am5" in pps:
            r = chay("c", "ab5_am5", 0.05)[0][-1][1]
            r2 = chay("c", "ab4_am4")[0][-1][1]
            out.append(rf"AB5–AM5 với $h=0.1$ mất ổn định ở ý này; với $h=0.05$ được $U(20)\approx({so(r[0])};\ {so(r[1])})$, "
                       rf"khớp AB4–AM4 $({so(r2[0])};\ {so(r2[1])})$.")
    return "\n\n".join(out)


def c33():
    return khoi_ode(("euler_hien", "euler_an", "hinh_thang"))


def c34():
    return bang_ode("c", ("rk2_c34",))


def c35():
    return bang_ode("e", ("rk3_c35",))


def c36():
    return khoi_ode(("rk3", "rk4"), False)


def c38():
    rows = []
    for s in range(2, 6):
        b, g = ODE.he_so_adams(s)
        rows.append([s, f"${he_so_gop(b)}$", f"${he_so_gop(g)}$"])
    return bang(["$s$", r"$\beta$ (AB$s$: $F_i,F_{i-1},\dots$)", r"$\gamma$ (AM$s$: $F_{i+1},F_i,\dots$)"], rows)


def c39():
    return khoi_ode(tuple(f"ab{s}_am{s}" for s in range(2, 6)), False)


# ===== BIEN, RIENG, NHIET =====

def _he_day_du(m, h):
    """He ba duong cheo ca hai nut bien, dung cong thuc buoc 1-4 Cau 40."""
    N = round((m.b - m.a) / h)
    x = [m.a + i * h for i in range(N)] + [m.b]
    s = [m.p(m.a + (i + .5) * h) / h for i in range(N)]
    A, B, C, G = [0.0] * (N + 1), [0.0] * (N + 1), [0.0] * (N + 1), [0.0] * (N + 1)
    for i in range(1, N):
        A[i], B[i], C[i], G[i] = -s[i - 1], s[i - 1] + s[i] + h * m.q(x[i]), -s[i], h * m.f(x[i])
    L, R = m.trai, m.phai
    if L.beta == 0:
        B[0], G[0] = 1.0, L.gamma / L.alpha
    else:
        B[0] = s[0] + h / 2 * m.q(x[0]) - m.p(x[0]) * L.alpha / L.beta
        C[0], G[0] = -s[0], h / 2 * m.f(x[0]) - m.p(x[0]) * L.gamma / L.beta
    if R.beta == 0:
        B[N], G[N] = 1.0, R.gamma / R.alpha
    else:
        A[N] = -s[N - 1]
        B[N] = s[N - 1] + h / 2 * m.q(x[N]) + m.p(x[N]) * R.alpha / R.beta
        G[N] = h / 2 * m.f(x[N]) + m.p(x[N]) * R.gamma / R.beta
    P, Q = [-C[0] / B[0]], [G[0] / B[0]]
    for i in range(1, N + 1):
        mau = B[i] + A[i] * P[-1]
        P.append(-C[i] / mau)
        Q.append((G[i] - A[i] * Q[-1]) / mau)
    u = [0.0] * (N + 1)
    u[N] = Q[N]
    for i in range(N - 1, -1, -1):
        u[i] = P[i] * u[i + 1] + Q[i]
    return x, A, B, C, G, u


def c40():
    out = []
    for m in BIEN.CAC_BAI_C40:
        p, q, f, bien = m.cong_thuc
        x, A, B, C, G, u = _he_day_du(m, 0.1)
        kq = BIEN.giai_bai_toan_bien(m.p, m.q, m.f, m.a, m.b, 0.1, m.trai, m.phai)
        assert max(abs(kq.u - np.array(u))) < 1e-9, m.nhan
        N = len(x) - 1
        rows = [[i, d(x[i]), d(A[i]) if i else "", d(B[i]), d(C[i]) if i < N else "", d(G[i]), d(u[i])] for i in dau_cuoi(N)]
        out.append(rf"**{m.nhan})** $p={p}$, $q={q}$, $f={f}$, ${bien}$; $N={N}$." + "\n\n"
                   + bang(["$i$", "$x_i$", "$A_i$", "$B_i$", "$C_i$", "$G_i$", "$u_i$"], rows))
    return "\n\n".join(out)


def c41():
    tri, vt = [], []
    for m in BIEN.CAC_BAI_C40:
        for nhan, _, r in BIEN.CAC_TRONG_SO_C41:
            kq = BIEN.giai_gia_tri_rieng(m.p, m.q, r, m.a, m.b, 0.1, m.trai.thuan_nhat(), m.phai.thuan_nhat())
            l = [c.gia_tri for c in kq.cac_cap]
            assert max(c.sai_so_he for c in kq.cac_cap) < 1e-9
            tri.append([f"40{m.nhan}, $r_{nhan}$", len(l), *(d(v) for v in (*l[:3], *l[-3:]))])
            u = kq.cac_cap[0].ham_rieng
            vt.append([f"40{m.nhan}, $r_{nhan}$", *(d(u[i]) for i in dau_cuoi(len(u) - 1))])
    return ("Giá trị riêng (3 đầu, 3 cuối, $K$ là số giá trị riêng):\n\n"
            + bang(["Bài", "$K$", r"$\lambda_1$", r"$\lambda_2$", r"$\lambda_3$", r"$\lambda_{K-2}$", r"$\lambda_{K-1}$", r"$\lambda_K$"], tri)
            + "\n\nVector riêng $u^{(1)}$ ứng với $\\lambda_1$ (chuẩn hoá $u^TMu=1$) tại 3 mốc đầu, 3 mốc cuối:\n\n"
            + bang(["Bài", "$u_0$", "$u_1$", "$u_2$", "$u_{N-2}$", "$u_{N-1}$", "$u_N$"], vt))


def c42():
    de = {
        "a": r"$f=0$, $u(0,x)=\sin x$, $u(t,0)=u(t,\pi)=0$, $t\in[0,2]$; chia $[0,\pi]$ thành $N=315$ khoảng",
        "b": r"$f=tx^2$, $u(0,x)=x$, $u(t,0)=u(t,2)=t^2$, $t\in[0,2]$",
        "c": r"$f=t\sin(t+x)$, $u(0,x)=0$, $u(t,0)=u(t,2)=2t+1$, $t\in[0,2]$",
    }
    out = []
    for y in "abc":
        kq = NHIET.giai_cau_42(y)
        N, K = len(kq.x) - 1, len(kq.t) - 1
        ci, ck = dau_cuoi(N), dau_cuoi(K)
        rows = [[k, d(kq.t[k]), *(d(kq.u[k][i]) for i in ci)] for k in ck]
        out.append(rf"**{y})** {de[y]}; $h={so(kq.h)}$, $\tau={so(kq.tau)}$, $N={N}$, $K={K}$." + "\n\n"
                   + bang(["$k$", "$t_k$", *(rf"$i={i}$, $x={so(kq.x[i])}$" for i in ci)], rows))
        if y == "a":
            e = np.abs(kq.u - np.exp(-kq.t)[:, None] * np.sin(kq.x)[None, :])
            out.append(rf"Nghiệm đúng $u=e^{{-t}}\sin x$; sai lệch lớn nhất trên lưới: ${so(float(e.max()))}$.")
        if y == "b":
            out.append(r"Ở góc $(t,x)=(0,2)$ điều kiện đầu cho $2$, điều kiện biên cho $0$: lấy theo biên.")
        if y == "c":
            out.append(r"Ở hai góc $t=0$ điều kiện đầu cho $0$, điều kiện biên cho $1$: lấy theo biên.")
    return "\n\n".join(out)


# ===== GHEP: MARKDOWN, TEX, FILE THUAT TOAN =====

def noi_dung():
    """Mau da thay <<khoa>> (danh sach so o thuat toan con nguyen 1. 2. ...)."""
    mau = (THU_MUC / "mau_loi_giai_24_42.md").read_text(encoding="utf-8")
    for khoa in re.findall(r"<<(\w+)>>", mau):
        print(f"  dang sinh {khoa}...", flush=True)
        mau = mau.replace(f"<<{khoa}>>", globals()[khoa]())
    return mau


def nhan_buoc(k):
    return "Bước 0 (xử lý dữ liệu):" if k == 0 else f"Bước {k}:"


def md_dep(md):
    """Buoc 1. 2. ... cua thuat toan -> **Buoc 0:** ...; Input / Output moi muc mot dong."""
    md = re.sub(r"(?m)^(\d+)\. ", lambda m: f"- **{nhan_buoc(int(m.group(1)) - 1)}** ", md)
    md = re.sub(r"(?m)^   - ", "  - ", md)
    return re.sub(r" ?\n?(\*\*Output:\*\*)", r"  \n\1", md)


def tach_thuat_toan(phan):
    """Cac khoi thuat toan (tu '**Thuật toán' toi het danh sach buoc) trong mot doan mau."""
    khoi, dang = [], None
    dong = phan.split("\n")
    for i, l in enumerate(dong):
        if l.startswith("**Thuật toán"):
            dang = []
            khoi.append(dang)
        elif dang is not None:
            # Sau danh sach buoc, doan van khong phai buoc / cong thuc / Input la het khoi.
            la_buoc = re.match(r"\d+\. |   - |\$\$|\*\*Input|\*\*Output", l)
            if l and not la_buoc:
                dang = None
        if dang is not None:
            dang.append(l)
    return ["\n".join(k).strip() for k in khoi]


AP_DUNG_BAI_1 = {
    "HeSoDaoHam": ("26", r"Câu 24: HeSoDaoHam$(p,m)$ với $p=3;4;5$, $m=\overline{0,p}$. Câu 25: gọi trong DaoHamBang.",
                   r"$f'(x_{k+m})\approx\frac1hAY^T$, $Y=[y_k,\dots,y_{k+p}]$; sai số $R=(-1)^{p-m}\frac{m!\,(p-m)!}{(p+1)!}h^pf^{(p+1)}(\xi)$."),
    "DaoHamBang": ("25", r"Câu 25: DaoHamBang$(x,y,p)$ với `data Câu 19.xlsx`, $p=3;4;5$.", ""),
    "CongThucGhep": ("29a", r"Câu 27: gọi trong TichPhanHam.", ""),
    "TichPhanHam": ("29a", r"Câu 27: TichPhanHam$(f,a,b,\varepsilon,PP)$ với $PP$ là điểm giữa, hình thang, Simpson; ý a, b, c, d.",
                    r"Sai số: $\lvert I-I_n\rvert\le\frac{(b-a)M_r}{C}h^r$, $M_r=\max_{[a,b]}\lvert f^{(r)}\rvert$."),
    "HeSoNewtonCotes": ("30", r"Câu 28: gọi trong TichPhanBang với $n=4;5;6$.", r"$\int_a^bf\,dx\approx h\,AY^T$, $Y=[y_0,\dots,y_n]$."),
    "TichPhanBang": ("29b", r"Câu 28: TichPhanBang$(x,g,PP)$; ý a: $g_i=y_i$, $i=\overline{0,40}$; ý b: $g_i=x_iy_i+\sqrt{x_i}$, $i=\overline{0,60}$; "
                     r"$PP$ là điểm giữa, hình thang, Simpson, Newton–Cotes $\nu=4;5;6$; dữ liệu Câu 19, Câu 11, GK20251.", ""),
}


def file_thuat_toan_bai_1():
    mau = (THU_MUC / "mau_loi_giai_24_42.md").read_text(encoding="utf-8")
    bai = mau[mau.index("# BÀI 1."):mau.index("# BÀI 2.")]
    khoi = {re.match(r"\*\*Thuật toán (\w+)", k).group(1): k for k in tach_thuat_toan(bai)}
    assert list(khoi) == list(AP_DUNG_BAI_1), list(khoi)
    out = ["# THUẬT TOÁN BÀI 1: ĐẠO HÀM VÀ TÍCH PHÂN SỐ (CÂU 24–30)",
           "`:=` là gán; \"lỗi\" là báo lỗi và dừng thuật toán. Thuật toán nào gọi thuật toán khác thì gọi bằng tên. "
           "Lời giải áp dụng: `loi_giai_bai_tap.pdf`.",
           bang(["STT", "Thuật toán", "Câu", "Áp dụng"],
                [[i, t, c, a] for i, (t, (c, a, _)) in enumerate(AP_DUNG_BAI_1.items(), 1)])]
    for nhom, ten in (("ĐẠO HÀM SỐ", ("HeSoDaoHam", "DaoHamBang")), ("TÍCH PHÂN CỦA HÀM SỐ", ("CongThucGhep", "TichPhanHam")),
                      ("TÍCH PHÂN CỦA BẢNG SỐ LIỆU", ("HeSoNewtonCotes", "TichPhanBang"))):
        out += ["---", f"## {nhom}"]
        for t in ten:
            cau, ap, ct = AP_DUNG_BAI_1[t]
            stt = list(AP_DUNG_BAI_1).index(t) + 1
            out += [f"### {stt}. {t} (Câu {cau})", md_dep(khoi[t])]
            if ct:
                out.append(f"**Công thức dùng kết quả:** {ct}" if "Sai số:" not in ct else f"**{ct[:7]}** {ct[8:]}")
            out.append(f"**Áp dụng:** {ap}")
    return "\n\n".join(out) + "\n"


def dong_tex(s):
    """Mot dong Markdown -> LaTeX (giu nguyen $...$)."""
    ra = []
    for p in re.split(r"(\$[^$]+\$|`[^`]+`)", s):
        if p.startswith("$"):
            ra.append(p)
            continue
        ma = p.startswith("`")
        t = p.strip("`") if ma else p
        for a in "%&#_":
            t = t.replace(a, "\\" + a)
        ra.append(rf"\texttt{{{t}}}" if ma else re.sub(r'"([^"]*)"', r"``\1''", t))
    t = "".join(ra)
    t = re.sub(r'"([^"]*)"', r"``\1''", t)
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t).strip()


def bang_tex(dong):
    o = [[c.strip() for c in re.split(r"(?<!\\)\|", l.strip()[1:-1])] for l in dong]
    dau, than = o[0], o[2:]
    hang = [" & ".join(dong_tex(c) for c in r) + r" \\" for r in than]
    return "\n".join([r"\begin{center}", r"{\small\renewcommand{\arraystretch}{1.2}", r"\begin{adjustbox}{max width=\linewidth}",
                      r"\begin{tabular}{l" + "c" * (len(dau) - 1) + "}", r"\toprule",
                      " & ".join(dong_tex(c) for c in dau) + r" \\", r"\midrule", *hang, r"\bottomrule",
                      r"\end{tabular}", r"\end{adjustbox}}", r"\end{center}"])


def md_sang_tex(md):
    """Chuyen dung tap con Markdown cua mau nay sang LaTeX (macro cua mau_loi_giai.tex)."""
    dong = md.split("\n")
    out, i, mo, bai = [], 0, None, 0          # mo: None | 'tt' (thuattoan) | 'lk' (itemize)

    def dong_lai():
        nonlocal mo
        if mo:
            out.append(r"\end{thuattoan}" if mo == "tt" else r"\end{itemize}")
        mo = None

    while i < len(dong):
        l = dong[i].rstrip()
        if l.startswith("$$"):
            j = i
            while not (dong[j].rstrip().endswith("$$") and (j > i or len(dong[j].strip()) > 2)):
                j += 1
            ct = "\n".join(dong[i:j + 1]).strip()[2:-2].strip()
            sau = next((x for x in dong[j + 1:] if x.strip()), "")
            if mo == "tt" and not re.match(r"\d+\. |   - ", sau):
                dong_lai()
            if mo == "lk":
                dong_lai()
            out.append("\\[\n" + ct + "\n\\]")
            i = j + 1
            continue
        if l.startswith("|"):
            dong_lai()
            j = i
            while j < len(dong) and dong[j].startswith("|"):
                j += 1
            out.append(bang_tex(dong[i:j]))
            i = j
            continue
        i += 1
        if not l or l == "---":
            if mo != "tt":
                dong_lai()
            out.append("")
        elif l.startswith("# "):
            dong_lai()
            if l.startswith("# BÀI"):
                bai += 1
                t = l[2:]
                out.append(rf"\clearpage\phantomsection\pdfbookmark[0]{{{t}}}{{bai{bai}}}" + "\n"
                           + rf"\begin{{center}}{{\Large\bfseries {t}}}\end{{center}}")
        elif l.startswith("## "):
            dong_lai()
            so_cau = re.search(r"\d+", l).group()
            out.append(f"%{'=' * 69} bai {bai}, {so_cau}\n" + rf"\section{{{dong_tex(l[3:])}}}")
        elif l.startswith("### "):
            dong_lai()
            out.append(rf"\subsection{{{dong_tex(l[4:])}}}")
        elif l.startswith("**Thuật toán"):
            dong_lai()
            m = re.match(r"\*\*Thuật toán (.+?)\*\*(.*)", l)
            out.append(rf"\begin{{thuattoan}}{{{dong_tex(m.group(1) + m.group(2))}}}")
            mo = "tt"
        elif mo == "tt" and l.startswith("**Input:**"):
            vao, _, ra_ = l.partition("**Output:**")
            out.append(r"\item[Input:] " + dong_tex(vao[len("**Input:**"):]))
            if ra_:
                out.append(r"\item[Output:] " + dong_tex(ra_))
        elif mo == "tt" and l.startswith("**Output:**"):
            out.append(r"\item[Output:] " + dong_tex(l[len("**Output:**"):]))
        elif mo == "tt" and (m := re.match(r"(\d+)\. (.*)", l)):
            k = int(m.group(1)) - 1
            out.append(rf"\item[Bước {k}:] " + (r"\textbf{Xử lý dữ liệu:} " if k == 0 else "") + dong_tex(m.group(2)))
        elif mo == "tt" and l.startswith("   - "):
            out[-1] += r"\thut " + dong_tex(l[5:])
        elif l.startswith("- "):
            if mo != "lk":
                dong_lai()
                out.append(r"\begin{itemize}")
                mo = "lk"
            out.append(r"\item " + dong_tex(l[2:]))
        else:
            dong_lai()
            out.append(dong_tex(l))
    dong_lai()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)) + "\n"


def tex_phan():
    """Phan Cau 24-42 (LaTeX) de sinh_loi_giai.py ghep vao loi_giai_bai_tap.tex."""
    md = noi_dung()
    quy_uoc = md[md.index("**Quy ước.**"):md.index("# BÀI 1.")]
    return ("\\clearpage\n" + r"\phantomsection" + "\n"
            + r"\noindent " + md_sang_tex(quy_uoc.replace("---", "")) .strip()
            + "\n\n" + md_sang_tex(md[md.index("# BÀI 1."):]).replace(r"\clearpage\phantomsection", r"\phantomsection", 1))


# ===== CHUONG TRINH CHINH =====

def main():
    for ten, nd in (("loi_giai_cau24_42_gon.md", md_dep(noi_dung())), ("thuat_toan_cau24_30.md", file_thuat_toan_bai_1())):
        (THU_MUC / ten).write_text(nd, encoding="utf-8")
        print(f"Da ghi {THU_MUC / ten}")


if __name__ == "__main__":
    main()
