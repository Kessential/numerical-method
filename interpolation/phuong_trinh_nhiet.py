"""PHUONG TRINH NHIET MOT CHIEU — Cau 42.
Input: f(t,x), u0(x), hai bien Dirichlet; [a,b], [0,T], h, tau.
Chay: python interpolation/phuong_trinh_nhiet.py
      python interpolation/phuong_trinh_nhiet.py --y a --csv
      python interpolation/phuong_trinh_nhiet.py data/nhiet_vd.json
Thuat toan: docs/thuat_toan/phuong_trinh_nhiet.md. Chi can numpy.
"""

from collections.abc import Callable
from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class NghiemNhiet:
    """Nghiệm trên lưới, hàng u[k] chứa mọi nút không gian tại t[k]."""

    x: np.ndarray
    t: np.ndarray
    u: np.ndarray
    h: float
    tau: float
    phan_du_lon_nhat: float


def _luoi_deu(a: float, b: float, buoc: float, toi_thieu: int) -> tuple[tuple[float, ...], float]:
    if not all(map(math.isfinite, (a, b, buoc))) or b <= a or buoc <= 0:
        raise ValueError("Cần hai đầu mút hữu hạn theo thứ tự tăng và bước lưới dương.")
    ty_le = (b - a) / buoc
    if not math.isfinite(ty_le):
        raise ValueError("Số khoảng chia vượt phạm vi số thực.")
    gan_nhat = round(ty_le)
    so_khoang = max(
        toi_thieu,
        gan_nhat if math.isclose(ty_le, gan_nhat, rel_tol=1e-12) else math.ceil(ty_le),
    )
    buoc_thuc = (b - a) / so_khoang
    return (*(a + i * buoc_thuc for i in range(so_khoang)), b), buoc_thuc


def _huu_han(v: float) -> float:
    if not math.isfinite(v):
        raise ValueError("Dữ liệu đầu, biên và vế phải phải hữu hạn trên lưới.")
    return v


def giai_phuong_trinh_nhiet(
    f: Callable[[float, float], float],
    u0: Callable[[float], float],
    bien_trai: Callable[[float], float],
    bien_phai: Callable[[float], float],
    a: float,
    b: float,
    T: float,
    *,
    h: float,
    tau: float,
) -> NghiemNhiet:
    """Giải u_t-u_xx=f bằng Euler ẩn với biên Dirichlet trên [0,T]×[a,b].

    Chia đều mỗi khoảng, giữ hai đầu mút và dùng h, tau làm bước danh định.
    Tại t=0, dùng u0 ở các nút trong và điều kiện biên ở hai đầu.
    """

    x, h = _luoi_deu(a, b, h, 2)
    t, tau = _luoi_deu(0.0, T, tau, 1)
    x_trong = x[1:-1]
    n = len(x_trong)
    r = tau / h / h
    duong_cheo = 1 + 2 * r
    if not math.isfinite(duong_cheo):
        raise ValueError("Tỷ số tau/h² vượt phạm vi số thực.")

    # Phân tích Thomas một lần vì ma trận ba đường chéo giống nhau ở mọi lớp.
    truc = [duong_cheo] * n
    he_so_khu = [0.0] * n
    for i in range(1, n):
        he_so_khu[i] = -r / truc[i - 1]
        truc[i] += r * he_so_khu[i]

    u = [
        (_huu_han(bien_trai(0.0)), *(_huu_han(u0(xi)) for xi in x_trong), _huu_han(bien_phai(0.0)))
    ]
    phan_du = 0.0
    for tk in t[1:]:
        g0, g1 = _huu_han(bien_trai(tk)), _huu_han(bien_phai(tk))
        u_cu = u[-1]
        ve_phai = [u_cu[i] + tau * _huu_han(f(tk, xi)) for i, xi in enumerate(x_trong, 1)]
        ve_phai[0] += r * g0
        ve_phai[-1] += r * g1

        nghiem = ve_phai.copy()
        for i in range(1, n):
            nghiem[i] -= he_so_khu[i] * nghiem[i - 1]
        nghiem[-1] /= truc[-1]
        for i in range(n - 2, -1, -1):
            nghiem[i] = (nghiem[i] + r * nghiem[i + 1]) / truc[i]

        for i, ui in enumerate(nghiem):
            if not math.isfinite(ui):
                raise ValueError(f"Nghiệm vượt phạm vi số thực tại t={tk:.12g}.")
            hang = duong_cheo * ui
            if i > 0:
                hang -= r * nghiem[i - 1]
            if i + 1 < n:
                hang -= r * nghiem[i + 1]
            phan_du = max(phan_du, abs(hang - ve_phai[i]))
        u.append((g0, *nghiem, g1))

    return NghiemNhiet(np.array(x), np.array(t), np.array(u), h, tau, phan_du)


@dataclass(frozen=True)
class _DuLieu:
    b: float
    f: Callable[[float, float], float]
    u0: Callable[[float], float]
    bien: Callable[[float], float]
    mo_ta: str


_DU_LIEU = {
    "a": _DuLieu(
        math.pi,
        lambda t, x: 0.0,
        math.sin,
        lambda t: 0.0,
        r"$x\in[0,\pi]$, $f=0$, $u(0,x)=\sin x$, $u(t,0)=u(t,\pi)=0$.",
    ),
    "b": _DuLieu(
        2.0,
        lambda t, x: t * x**2,
        lambda x: x,
        lambda t: t**2,
        r"$x\in[0,2]$, $f=tx^2$, $u(0,x)=x$, $u(t,0)=u(t,2)=t^2$.",
    ),
    "c": _DuLieu(
        2.0,
        lambda t, x: t * math.sin(t + x),
        lambda x: 0.0,
        lambda t: 2 * t + 1,
        r"$x\in[0,2]$, $f=t\sin(t+x)$, $u(0,x)=0$, $u(t,0)=u(t,2)=2t+1$.",
    ),
}


def giai_cau_42(phan: str, *, h: float = 0.01, tau: float = 0.01) -> NghiemNhiet:
    """Trả về toàn bộ lưới số của một trong ba ý a, b, c."""

    if phan not in _DU_LIEU:
        raise ValueError("Câu 42 có ba ý a, b, c.")
    data = _DU_LIEU[phan]
    return giai_phuong_trinh_nhiet(
        data.f, data.u0, data.bien, data.bien, 0.0, data.b, 2.0, h=h, tau=tau
    )


def _bang_mau(kq: NghiemNhiet) -> list[str]:
    nx, nt = len(kq.x) - 1, len(kq.t) - 1
    cot = (0, nx // 4, nx // 2, 3 * nx // 4, nx)
    result = [
        "| $t$ | " + " | ".join(f"$x={kq.x[i]:.7g}$" for i in cot) + " |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for j in (0, 1, nt // 4, nt // 2, 3 * nt // 4, nt):
        result.append(
            f"| {kq.t[j]:.6g} | "
            + " | ".join(f"{kq.u[j][i]:.9g}" for i in cot)
            + " |"
        )
    return result


def tao_bao_cao(cau: int = 42, *, phan: str | None = None) -> str:
    """Sinh lời giải Markdown của toàn bộ Câu 42 hoặc một ý."""

    if cau != 42 or (phan is not None and phan not in _DU_LIEU):
        raise ValueError("Báo cáo này hỗ trợ Câu 42 và các ý a, b, c.")
    cac_phan = tuple(_DU_LIEU) if phan is None else (phan,)
    lines = [
        "# Câu 42 · Phương trình nhiệt một chiều" + (f", ý {phan}" if phan else ""),
        "",
        "## 1. Thông số đầu vào",
        "",
        r"Giải $u_t-u_{xx}=f(t,x)$ với $t\in[0,2]$ và bước danh định $\tau=h=0.01$.",
        "",
        *(f"- **42{k}.** {_DU_LIEU[k].mo_ta}" for k in cac_phan),
        "",
        "## 2. Các bước thực hiện theo thuật toán",
        "",
        r"1. Đặt $x_i=a+ih$, $t_k=k\tau$, $r=\tau/h^2$. Lược đồ hiện cần $r\le1/2$, "
        r"trong khi ở đây $r\approx100$. Dùng Euler ẩn theo thời gian và sai phân giữa theo không gian.",
        "",
        r"2. Gán biên $U_0^{k+1}=g_0(t_{k+1})$, $U_N^{k+1}=g_1(t_{k+1})$. "
        "Với từng nút trong, lập phương trình",
        "",
        r"   $$-rU_{i-1}^{k+1}+(1+2r)U_i^{k+1}-rU_{i+1}^{k+1}"
        r"=U_i^k+\tau f(t_{k+1},x_i).$$",
        "",
        "3. Cộng giá trị biên nhân $r$ vào hai đầu vế phải. Giải hệ ba đường chéo bằng Thomas. "
        "Dùng lại phân tích ma trận ở mọi lớp thời gian.",
        "",
        r"Với dữ liệu trơn, sai số cắt của lược đồ có bậc $O(\tau+h^2)$. "
        r"Hệ số khuếch đại $[1+4r\sin^2(\theta/2)]^{-1}$ nằm trong $(0,1]$.",
        "",
    ]
    if "a" in cac_phan:
        lines.extend([
            r"**42a.** Giữ đầu phải tại $\pi$ bằng 315 khoảng đều, dùng $h=\pi/315\approx0.00997331$.",
            "",
        ])
    if "b" in cac_phan:
        lines.extend([
            r"**42b.** Ở góc $(0,2)$, điều kiện đầu cho giá trị 2 còn điều kiện biên cho 0. "
            "Gán 0 tại nút biên và giữ $U_i^0=x_i$ ở các nút trong.",
            "",
        ])
    if "c" in cac_phan:
        lines.extend([
            r"**42c.** Điều kiện đầu cho giá trị 0 ở hai góc $t=0$ còn điều kiện biên cho 1. "
            "Gán 1 ở hai nút biên và giữ $U_i^0=0$ ở các nút trong.",
            "",
        ])
    lines.extend(["## 3. Kết luận", ""])
    for k in cac_phan:
        kq = giai_cau_42(k)
        lines.extend([
            f"### 42{k} · Nghiệm tại các nút tiêu biểu",
            "",
            f"Lưới có {len(kq.x) - 1} khoảng không gian và {len(kq.t) - 1} bước thời gian. "
            f"Phần dư đại số lớn nhất của hệ theo từng lớp bằng {kq.phan_du_lon_nhat:.3g}.",
            "",
            *_bang_mau(kq),
            "",
        ])
        if k == "a":
            sai_so = max(
                abs(ui - math.exp(-tk) * math.sin(xi))
                for tk, row in zip(kq.t, kq.u)
                for xi, ui in zip(kq.x, row)
            )
            lines.extend([
                r"Đối chiếu với nghiệm đúng $u=e^{-t}\sin x$ cho sai lệch lớn nhất trên lưới "
                f"bằng {sai_so:.6g}.",
                "",
            ])
    return "\n".join(lines)


# ===== CAC HAM CONG CU NHAP/XUAT =====

def _ascii(text):
    import unicodedata
    text = str(text).replace('đ','d').replace('Đ','D').replace('≤','<=').replace('≥','>=').replace('→','->').replace('−','-').replace('–','-').replace('·','-')
    return unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode()


def _ham_bieu_thuc(text, variables):
    import ast
    functions={n:getattr(math,n) for n in ('sin','cos','tan','exp','log','sqrt','atan')}
    functions.update(ln=math.log,abs=abs)
    tree=ast.parse(text.replace('^','**'),mode='eval')
    allowed=(ast.Expression,ast.BinOp,ast.UnaryOp,ast.Call,ast.Name,ast.Load,ast.Constant,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.USub,ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node,allowed):
            raise ValueError('bieu thuc khong hop le.')
        if isinstance(node,ast.Name) and node.id not in {*variables,*functions,'pi','e'}:
            raise ValueError(f'ten khong hop le: {node.id}')
        if isinstance(node,ast.Call) and (not isinstance(node.func,ast.Name) or node.func.id not in functions):
            raise ValueError('ham khong hop le.')
    code=compile(tree,'<du_lieu>','eval')
    return lambda *values:eval(code,{'__builtins__':{}},dict(functions,pi=math.pi,e=math.e,**dict(zip(variables,values))))


def _in_bao_cao(report):
    report=report.replace('## 1. Thông số đầu vào','DU LIEU:').replace('## 2. Các bước thực hiện theo thuật toán','TINH TOAN:').replace('## 3. Kết luận','KET QUA:')
    print('CONG THUC VA LOI GIAI:')
    print(_ascii(report))
    print('KIEM TRA: xem phan du he, doi chieu nghiem dung/luoi min neu co trong bao cao.')


def _doc_json(path):
    import json
    from pathlib import Path
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def _fmt(v):
    if v==0:
        return '0'
    if abs(v)<1e-4:
        m,e=f'{v:.6e}'.split('e')
        return m.rstrip('0').rstrip('.')+'e'+e
    return f'{v:.6f}'.rstrip('0').rstrip('.')


# ===== CHUONG TRINH CHINH =====

def main():
    import argparse
    import csv
    import sys
    parser=argparse.ArgumentParser(description="Cau 42: Euler an cho phuong trinh nhiet")
    parser.add_argument("file",nargs="?")
    parser.add_argument("--y",choices=tuple("abc"))
    parser.add_argument("--h",type=float,default=0.01)
    parser.add_argument("--tau",type=float,default=0.01)
    parser.add_argument("--csv",action="store_true")
    args=parser.parse_args()
    try:
        if args.file:
            data=_doc_json(args.file)
            kq=giai_phuong_trinh_nhiet(_ham_bieu_thuc(data["f"],["t","x"]),
                _ham_bieu_thuc(data["u0"],["x"]),_ham_bieu_thuc(data["trai"],["t"]),
                _ham_bieu_thuc(data["phai"],["t"]),float(data["a"]),float(data["b"]),float(data["T"]),
                h=float(data["h"]),tau=float(data["tau"]))
        elif args.y or args.csv:
            kq=giai_cau_42(args.y or "a",h=args.h,tau=args.tau)
        else:
            _in_bao_cao(tao_bao_cao())
            return
        if args.csv:
            writer=csv.writer(sys.stdout,lineterminator="\n")
            writer.writerow(("t",*(f"x={x:.16g}" for x in kq.x)))
            writer.writerows((t,*u) for t,u in zip(kq.t,kq.u))
        else:
            print("CONG THUC: -r U_(i-1)^(k+1)+(1+2r)U_i^(k+1)-r U_(i+1)^(k+1)=U_i^k+tau*f")
            print(f"TINH TOAN: h_thuc={kq.h:.10g}, tau_thuc={kq.tau:.10g}; giai Thomas moi lop")
            print("KET QUA: lop thoi gian cuoi (x | U)")
            for x,u in zip(kq.x,kq.u[-1]):
                print(f"{x:.10g} | {_fmt(u)}")
            print("KIEM TRA: max phan du he = "+_fmt(kq.phan_du_lon_nhat))
    except (ValueError,OSError,ArithmeticError,KeyError,SyntaxError,TypeError) as exc:
        parser.exit(2,"Loi: "+_ascii(exc)+"\n")


if __name__=="__main__":
    main()
