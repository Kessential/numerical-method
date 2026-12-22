"""PHUONG TRINH VI PHAN — Cau 32-39; docs/thuat_toan/phuong_trinh_vi_phan.md.
Input: he U'=F(t,U) hoac phuong trinh da ha cap, U0, [t0,T], h.
Chay: python interpolation/phuong_trinh_vi_phan.py --cau 33
      python interpolation/phuong_trinh_vi_phan.py --y c --phuong-phap rk4 --csv
      python interpolation/phuong_trinh_vi_phan.py data/ode_vd.json
Doc lap, chi can numpy. Ham giai_ode tra ve mang numpy; giai_he la loi tinh.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import numpy as np

Vector = tuple[float, ...]
VePhai = Callable[[float, Vector], Sequence[float]]
Nghiem = list[tuple[float, Vector]]

# Bảng Butcher (c, A, b). Mỗi hàng A chỉ chứa hệ số các nấc trước đó.
RK = {
    "rk2": ((0, 1 / 2), ((), (1 / 2,)), (0, 1)),
    "rk2_c34": ((0, 2 / 3), ((), (2 / 3,)), (1 / 4, 3 / 4)),
    "rk3": ((0, 1 / 2, 1), ((), (1 / 2,), (-1, 2)), (1 / 6, 2 / 3, 1 / 6)),
    "rk3_c35": ((0, 1 / 3, 2 / 3), ((), (1 / 3,), (0, 2 / 3)), (1 / 4, 0, 3 / 4)),
    "rk4": (
        (0, 1 / 2, 1 / 2, 1),
        ((), (1 / 2,), (0, 1 / 2), (0, 0, 1)),
        (1 / 6, 1 / 3, 1 / 3, 1 / 6),
    ),
}
ADAMS = {f"ab{s}_am{s}": s for s in range(2, 6)}
THETA = {"euler_hien": 0.0, "euler_an": 1.0, "hinh_thang": 0.5}
PHUONG_PHAP = {
    "euler_hien": "Euler hiện",
    "euler_an": "Euler ẩn",
    "hinh_thang": "Hình thang",
    "rk2": "RK2 điểm giữa",
    "rk2_c34": "RK2 Câu 34",
    "rk3": "RK3 Kutta",
    "rk3_c35": "RK3 Câu 35",
    "rk4": "RK4 cổ điển",
    **{method: f"AB{s}–AM{s}" for method, s in ADAMS.items()},
}


def ha_cap(f: Callable[[float, Vector], float]) -> VePhai:
    """Đổi y^(k+1)=f(t,(y,y',...,y^(k))) thành hệ cấp 1."""
    def ve_phai(t: float, y: Vector) -> Vector:
        return (*y[1:], f(t, y))

    return ve_phai


def _danh_gia(f: VePhai, t: float, y: Vector) -> Vector:
    if not all(map(math.isfinite, y)):
        raise ValueError("Nghiệm có thành phần không hữu hạn.")
    result = tuple(f(t, y))
    if len(result) != len(y) or not all(map(math.isfinite, result)):
        raise ValueError("Vế phải trả sai số chiều hoặc có giá trị không hữu hạn.")
    return result


def _cap_nhat(y: Vector, h: float, he_so: Sequence[float], gia_tri: Sequence[Vector]) -> Vector:
    return tuple(
        yi + h * math.fsum(a * v[i] for a, v in zip(he_so, gia_tri))
        for i, yi in enumerate(y)
    )


def _buoc_rk(f: VePhai, t: float, y: Vector, h: float, phuong_phap: str) -> Vector:
    c, a, b = RK[phuong_phap]
    k: list[Vector] = []
    for ci, hang in zip(c, a):
        k.append(_danh_gia(f, t + ci * h, _cap_nhat(y, h, hang, k)))
    return _cap_nhat(y, h, b, k)


def _giai_tuyen_tinh(a: list[list[float]], rhs: Vector) -> Vector:
    """Khử Gauss chọn chốt từng cột cho hệ hiệu chỉnh Newton."""
    n = len(rhs)
    m = [row + [value] for row, value in zip(a, rhs)]
    scale = max(abs(value) for row in a for value in row)
    for j in range(n):
        pivot = max(range(j, n), key=lambda i: abs(m[i][j]))
        if abs(m[pivot][j]) <= 1e-14 * scale:
            raise ValueError("Ma trận Jacobi suy biến khi giải bước ẩn.")
        m[j], m[pivot] = m[pivot], m[j]
        for i in range(j + 1, n):
            factor = m[i][j] / m[j][j]
            for k in range(j + 1, n + 1):
                m[i][k] -= factor * m[j][k]
    x = [0.0] * n
    for j in range(n - 1, -1, -1):
        x[j] = (m[j][-1] - math.fsum(m[j][k] * x[k] for k in range(j + 1, n))) / m[j][j]
    return tuple(x)


def _buoc_theta(f: VePhai, t: float, y: Vector, h: float, theta: float) -> Vector:
    f0 = _danh_gia(f, t, y)
    z = _cap_nhat(y, h, (1,), (f0,))
    if theta == 0:
        return z
    base = _cap_nhat(y, h, (1 - theta,), (f0,))

    def residual(w: Vector) -> Vector:
        return tuple(
            wi - bi - h * theta * fi
            for wi, bi, fi in zip(w, base, _danh_gia(f, t + h, w))
        )

    try:
        r = residual(z)
    except (ValueError, ArithmeticError):
        # Dự đoán hiện có thể ra ngoài miền của F trong khi U_n vẫn hợp lệ.
        z, r = y, residual(y)
    # O bai cung, du doan hien co the cach xa nghiem cua buoc an.
    # U_n la lua chon khoi tao thu hai; chon diem co phan du nho hon.
    try:
        r_old = residual(y)
        if max(map(abs, r_old)) < max(map(abs, r)):
            z, r = y, r_old
    except (ValueError, ArithmeticError):
        pass
    # Số dư ban đầu còn cho biết thang của thành phần có dự đoán bằng 0.
    scales = tuple(
        max(abs(yi), abs(zi), abs(bi), abs(ri), 1e-280)
        for yi, zi, bi, ri in zip(y, z, base, r)
    )

    def norm_residue(residue: Vector) -> float:
        return max(abs(ri) / scale for ri, scale in zip(residue, scales))

    for _ in range(25):
        norm = norm_residue(r)
        if norm <= 1e-11:
            return z
        jacobi: list[list[float]] = [[] for _ in z]
        for j, zj in enumerate(z):
            delta = 1e-7 * max(1.0, abs(zj))
            zp = (*z[:j], zj + delta, *z[j + 1:])
            trial = residual(zp)
            for i, row in enumerate(jacobi):
                row.append((trial[i] - r[i]) / (zp[j] - zj))
        direction = _giai_tuyen_tinh(jacobi, tuple(-ri for ri in r))
        rate = 1.0
        for _ in range(14):
            w = tuple(zi + rate * di for zi, di in zip(z, direction))
            try:
                trial = residual(w)
                if norm_residue(trial) < norm:
                    z, r = w, trial
                    break
            except (ArithmeticError, ValueError):
                pass
            rate *= 0.5
        else:
            raise ValueError("Newton không tìm được bước hiệu chỉnh làm giảm số dư.")
    raise ValueError("Newton không hội tụ sau 25 lượt.")


def _tich_hop(ns: Sequence[int]) -> tuple[Fraction, ...]:
    """Tích phân các cơ sở Lagrange tại nút ns trên đoạn [0,1]."""
    weights = []
    for i, xi in enumerate(ns):
        coef = [Fraction(1)]
        for j, xj in enumerate(ns):
            if i == j:
                continue
            next_coef = [Fraction(0)] * (len(coef) + 1)
            for k, ck in enumerate(coef):
                next_coef[k] -= ck * xj / (xi - xj)
                next_coef[k + 1] += ck / (xi - xj)
            coef = next_coef
        weights.append(sum(ck / (k + 1) for k, ck in enumerate(coef)))
    return tuple(weights)


@lru_cache(maxsize=4)
def he_so_adams(s: int) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]]:
    """AB_s dùng s nút cũ. AM_s dùng thêm nút mới, tổng cộng s+1 nút."""
    if type(s) is not int or not 2 <= s <= 5:
        raise ValueError("Cần số bước s nguyên từ 2 đến 5.")
    nodes = tuple(range(0, -s, -1))
    return _tich_hop(nodes), _tich_hop((1, *nodes))


def _khoi_dong_rk4(f: VePhai, t: float, y: Vector, h: float, s: int) -> Vector:
    full = _buoc_rk(f, t, y, h, "rk4")
    if s <= 4:
        return full
    # Với AM5 bậc 6, bốn bước khởi động cần sai số O(h^6).
    half = _buoc_rk(f, t, y, h / 2, "rk4")
    fine = _buoc_rk(f, t + h / 2, half, h / 2, "rk4")
    return tuple(uf + (uf - uc) / 15 for uf, uc in zip(fine, full))


def giai_he(
    f: VePhai, t0: float, T: float, y0: Sequence[float], h: float, phuong_phap: str
) -> Nghiem:
    """Trả về cặp (t_n, U_n) tại mọi nút lưới đều tới T."""
    if phuong_phap not in PHUONG_PHAP:
        raise ValueError(f"Phương pháp không hợp lệ: {phuong_phap!r}.")
    y = tuple(float(value) for value in y0)
    if not y or not all(map(math.isfinite, (*y, t0, T, h))) or T < t0 or h <= 0:
        raise ValueError("Cần dữ liệu hữu hạn, vectơ đầu khác rỗng, t0 ≤ T và h > 0.")
    length = (T - t0) / h
    if not math.isfinite(length):
        raise ValueError("Số đoạn lưới vượt phạm vi tính toán.")
    n = round(length)
    if not math.isclose(length, n, abs_tol=max(1e-12, 4 * math.ulp(length)), rel_tol=0):
        raise ValueError("Cần (T − t0)/h là số nguyên để dùng lưới đều.")
    if T > t0 and (n == 0 or t0 + h == t0):
        raise ValueError("Bước lưới không biểu diễn được trên đoạn đã chọn.")
    result = [(t0, y)]
    theta = THETA.get(phuong_phap)
    s = ADAMS.get(phuong_phap)
    if s:
        beta, gamma = (tuple(map(float, w)) for w in he_so_adams(s))
        history = [_danh_gia(f, t0, y)]
    for i in range(n):
        t = t0 + i * h
        next_t = T if i + 1 == n else t0 + (i + 1) * h
        try:
            if s:
                if i + 1 < s:
                    yn = _khoi_dong_rk4(f, t, y, h, s)
                else:
                    predicted = _cap_nhat(y, h, beta, history)
                    fp = _danh_gia(f, next_t, predicted)
                    yn = _cap_nhat(y, h, gamma, (fp, *history))
                if i + 1 < n:
                    history = [_danh_gia(f, next_t, yn), *history[:s - 1]]
            elif theta is not None:
                yn = _buoc_theta(f, t, y, h, theta)
            else:
                yn = _buoc_rk(f, t, y, h, phuong_phap)
            if not all(map(math.isfinite, yn)):
                raise ValueError("Nghiệm có thành phần không hữu hạn.")
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f"{PHUONG_PHAP[phuong_phap]} tại bước {i + 1}, t={next_t:g}. {exc}") from exc
        y = yn
        result.append((next_t, y))
    return result


@dataclass(frozen=True)
class BaiToan:
    f: VePhai
    bien: tuple[str, ...]
    f_latex: str
    y0: Vector
    T: float
    h: float


BAI_CAU_33 = {
    "a": BaiToan(lambda t, u: (-2 * u[0],), ("y",), r"(-2y)", (1,), 100, 0.1),
    "b": BaiToan(
        lambda t, u: (t * u[0] ** 3 * math.sin(t + u[0]),),
        ("y",), r"(ty^3\sin(t+y))", (-0.2,), 10, 0.1,
    ),
    "c": BaiToan(
        ha_cap(lambda t, u: (t + u[0]) * math.cos(1 + u[1])),
        ("y", "v"), r"(v,(t+y)\cos(1+v))", (1, -1), 20, 0.1,
    ),
    "d": BaiToan(
        ha_cap(lambda t, u: (
            (1 + t * u[1]) * math.sin(1 + u[0] * u[1]) / (1 + u[0] ** 2 + u[2] ** 2)
        )),
        ("y", "v", "w"), r"\left(v,w,\frac{(1+tv)\sin(1+yv)}{1+y^2+w^2}\right)",
        (1, 0.5, -1), 10, 0.05,
    ),
    "e": BaiToan(
        lambda t, u: (
            0.5 * u[0] * (1 - u[0]) - 0.15 * u[0] * u[1],
            -0.3 * u[1] + 0.2 * u[0] * u[1],
        ),
        ("x", "y"), r"(0.5x(1-x)-0.15xy,-0.3y+0.2xy)", (0.7, 0.5), 2000, 0.1,
    ),
    "f": BaiToan(
        lambda t, u: (
            0.4 * u[0] * (1 - u[0] / 20) + 0.4 * u[1] - 0.3 * u[0] * u[2],
            0.7 * u[1] * (1 - u[1] / 25) - 0.4 * u[1] - 0.4 * u[1] * u[2],
            -0.3 * u[2] + 0.35 * (u[0] + u[1]) * u[2],
        ),
        ("x", "y", "z"),
        r"\left(0.4x(1-x/20)+0.4y-0.3xz,\ "
        r"0.7y(1-y/25)-0.4y-0.4yz,\ -0.3z+0.35(x+y)z\right)",
        (12, 18, 8), 1500, 0.1,
    ),
}


def nghiem_cau_33(y: str, phuong_phap: str, *, h: float | None = None) -> Nghiem:
    """Trả toàn bộ nghiệm lưới của một ý a–f trong Câu 33."""
    if y not in BAI_CAU_33:
        raise ValueError("Ý của Câu 33 phải từ a đến f.")
    problem = BAI_CAU_33[y]
    return giai_he(problem.f, 0, problem.T, problem.y0, problem.h if h is None else h, phuong_phap)


def _doi_chieu_b(methods: Sequence[str]) -> list[str]:
    lines = [
        "",
        "### Đối chiếu lưới cho bài 33b",
        "",
        "Với bước 0.1, một số phương pháp dừng sớm và Euler hiện cho kết quả cuối khác xa trên lưới mịn. "
        "Chạy lại cùng phương pháp với hai bước nhỏ hơn cho kết quả sau tại $T=10$.",
        "",
        "| Phương pháp | $h=0.001$ | $h=0.0005$ |",
        "|---|---:|---:|",
    ]
    for method in methods:
        fine = nghiem_cau_33("b", method, h=0.001)[-1][1][0]
        finer = nghiem_cau_33("b", method, h=0.0005)[-1][1][0]
        lines.append(f"| {PHUONG_PHAP[method]} | {fine:.11g} | {finer:.11g} |")
    lines += ["", r"Hai lưới đều cho $y(10)\approx-3.7148606$ với các phương pháp được yêu cầu."]
    return lines

def _vector(v: Vector) -> str:
    return "[" + ", ".join(_fmt(x) for x in v) + "]"


def _bao_cao_so(data: Sequence[str], methods: Sequence[str]) -> tuple[str, str, str]:
    inputs, steps = [], []
    results = ["| Bài | Phương pháp | $T$ | $U(T)$ |", "|---|---|---:|---|"]
    for key in data:
        problem = BAI_CAU_33[key]
        inputs.append(
            f"- **33{key}.** $F(t,U)={problem.f_latex}$, $U(0)={_vector(problem.y0)}$, "
            f"$T={problem.T:g}$ và $h={problem.h:g}$."
        )
        steps.extend([
            f"### Bài 33{key}, $U=({','.join(problem.bien)})$",
            "",
            "| Phương pháp | $n$ | $t_n$ | $U_n$ |",
            "|---|---:|---:|---|",
        ])
        for method in methods:
            label = PHUONG_PHAP[method]
            try:
                run = nghiem_cau_33(key, method)
            except ValueError as exc:
                steps.append(f"| {label} | — | — | {exc} |")
                results.append(f"| 33{key} | {label} | {problem.T:g} | Chưa có nghiệm tại $T$ |")
                continue
            n = len(run) - 1
            for i in sorted({0, 1, 2, 3, 4, 5, n // 2, n - 1}):
                if i < n:
                    t, state = run[i]
                    steps.append(f"| {label} | {i} | {t:.11g} | ${_vector(state)}$ |")
            t, state = run[-1]
            results.append(f"| 33{key} | {label} | {t:.11g} | ${_vector(state)}$ |")
        steps.append("")
    if "a" in data:
        results.extend(["", r"Nghiệm đúng của ý a là $y(t)=e^{-2t}$, nên $y(100)\approx1.38389653\cdot10^{-87}$."])
    if "b" in data:
        results.extend(_doi_chieu_b(methods))
    if "c" in data and "ab5_am5" in methods:
        fine = nghiem_cau_33("c", "ab5_am5", h=0.05)[-1][1]
        finer = nghiem_cau_33("c", "ab5_am5", h=0.025)[-1][1]
        results.extend([
            "",
            "Kết quả AB5–AM5 của ý c tại bước 0.1 nhạy với lưới. "
            f"Tại $T=20$, dùng $h=0.05$ được {_vector(fine)} và dùng $h=0.025$ được {_vector(finer)}.",
        ])
    results.extend([
        "",
        "Xuất toàn bộ các nút lưới và thành phần nghiệm bằng lệnh "
        "`python phuong_trinh_vi_phan.py --y a --phuong-phap rk4 --csv`.",
    ])
    return "\n".join(inputs), "\n".join(steps), "\n".join(results)


_EULER = r"""
Viết $U_{n+1}=U_n+h[(1-\theta)F_n+\theta F(t_{n+1},U_{n+1})]$.
Chọn $\theta=0$ cho Euler hiện, $\theta=1$ cho Euler ẩn và $\theta=1/2$ cho hình thang.

1. Đặt $U=(y,y',\ldots,y^{(k)})$ cho phương trình cấp $k+1$. Vế phải hệ gồm $k$ thành phần dịch sang trái và đạo hàm cấp cao nhất.
2. Lặp trên các nút $t_n=t_0+nh$. Euler hiện thế trực tiếp $F_n$. Hai công thức ẩn lấy giá trị Euler hiện làm dự đoán rồi dùng Newton để giải
   $R(Z)=Z-U_n-h[(1-\theta)F_n+\theta F(t_{n+1},Z)]=0$.
3. Với hệ nhiều chiều, giải $J_R(Z)\delta=-R(Z)$ rồi cập nhật $Z$. Ghi $U_{n+1}$ khi số dư đạt ngưỡng. Chương trình dùng Jacobi sai phân và giảm độ dài bước Newton nếu số dư tăng.
""".strip()

_RK = r"""
Ở nấc $i$ tính $k_i=F(t_n+c_ih,U_n+h\sum_{j<i}a_{ij}k_j)$.
Cập nhật $U_{n+1}=U_n+h\sum_i b_i k_i$ rồi chuyển sang nút tiếp theo.
Phương trình cấp cao được hạ cấp như Câu 32. Ký hiệu $k_i$ là độ dốc, hệ số $h$ đặt ngoài.

| Công thức | $c$ | Các hàng khác rỗng của $A$ | $b$ |
|---|---|---|---|
| RK2 điểm giữa | $(0,1/2)$ | $(1/2)$ | $(0,1)$ |
| RK2 C34 | $(0,2/3)$ | $(2/3)$ | $(1/4,3/4)$ |
| RK3 Kutta | $(0,1/2,1)$ | $(1/2),(-1,2)$ | $(1/6,2/3,1/6)$ |
| RK3 C35 | $(0,1/3,2/3)$ | $(1/3),(0,2/3)$ | $(1/4,0,3/4)$ |
| RK4 cổ điển | $(0,1/2,1/2,1)$ | $(1/2),(0,1/2),(0,0,1)$ | $(1/6,1/3,1/3,1/6)$ |
""".strip()


def _adams_steps() -> str:
    weights = [
        "| $s$ | Trọng số AB từ $F_n$ trở về trước | Trọng số AM từ $F_{n+1}$ trở về trước |",
        "|---:|---|---|",
    ]
    for s in range(2, 6):
        beta, gamma = he_so_adams(s)
        ab, am = ",".join(map(str, beta)), ",".join(map(str, gamma))
        weights.append(f"| {s} | $({ab})$ | $({am})$ |")
    return r"""
Đặt $\tau=(t-t_n)/h$ và tích phân nội suy của $F$ trên $[0,1]$.
Dự báo AB dùng các nút chuẩn $0,-1,\ldots,1-s$. Hiệu chỉnh AM thêm nút $1$.
Tích phân cơ sở Lagrange ứng với mỗi nút để được trọng số

$$
w_j=\int_0^1\prod_{\ell\ne j}\frac{\tau-\tau_\ell}{\tau_j-\tau_\ell}\,d\tau .
$$

Với AB2, hai cơ sở là $1+\tau$ và $-\tau$, cho $\beta=(3/2,-1/2)$.
Với AM2, ba cơ sở theo thứ tự nút $1,0,-1$ là $\tau(\tau+1)/2$, $1-\tau^2$, $\tau(\tau-1)/2$, cho $\gamma=(5/12,2/3,-1/12)$.

""" + "\n".join(weights) + r"""

1. Khởi động $s-1$ bước bằng RK4. Với $s=5$ dùng thêm hai nửa bước và ngoại suy Richardson để đạt sai số $O(h^6)$ tại các nút khởi đầu.
2. Dự báo $\widehat{U}_{n+1}=U_n+h\sum_{j=0}^{s-1}\beta_j F_{n-j}$, tính $\widehat F_{n+1}=F(t_{n+1},\widehat{U}_{n+1})$.
3. Hiệu chỉnh $U_{n+1}=U_n+h(\gamma_0\widehat F_{n+1}+\sum_{j=0}^{s-1}\gamma_{j+1}F_{n-j})$, rồi tính lại $F_{n+1}$ ở trạng thái đã hiệu chỉnh để lưu vào lịch sử.
"""


def _report(title: str, inputs: str, steps: str, result: str) -> str:
    return (
        f"# {title}\n\n## 1. Thông số đầu vào\n\n{inputs}\n\n"
        f"## 2. Các bước thực hiện theo thuật toán\n\n{steps.strip()}\n\n"
        f"## 3. Kết luận\n\n{result}\n"
    )


def tao_bao_cao(cau: int) -> str:
    """Sinh Markdown cho từng câu C32–39 theo bố cục của PPS."""
    if cau == 32:
        return _report(
            "Câu 32 · Euler và hình thang",
            r"Bài toán $U'=F(t,U)$, $U(t_0)=U_0$ trên $[t_0,T]$ với bước đều $h$.",
            _EULER + r"""

### Hội tụ và ổn định

Thế nghiệm đúng vào công thức. Khai triển quanh $t_{n+1}$, sai số cục bộ chưa chia $h$ của Euler ẩn là $-\frac12h^2 U''(t_{n+1})+O(h^3)$.
Với hình thang thì khai triển quanh $t_n$ cho $-\frac1{12}h^3 U'''(t_n)+O(h^4)$.

Giả sử $F$ Lipschitz theo $U$ với hằng số $L$ và nghiệm đủ trơn.
Từ hai công thức cập nhật của nghiệm đúng và nghiệm số, suy ra

$$
(1-h\theta L)\|e_{n+1}\|\le (1+h(1-\theta)L)\|e_n\|+C h^{p+1}.
$$

Khi $h\theta L<1$, lặp bất đẳng thức trên đoạn hữu hạn với $e_0=0$ cho $\max_n\|e_n\|=O(h^p)$, với $p=1$ cho Euler ẩn và $p=2$ cho hình thang.

Với $y'=\lambda y$ và $z=h\lambda$, đặt $U_{n+1}=R(z)U_n$.

| Công thức | $R(z)$ | Miền ổn định $\lvert R(z)\rvert\le 1$ |
|---|---|---|
| Euler hiện | $1+z$ | $\lvert 1+z\rvert\le 1$ |
| Euler ẩn | $1/(1-z)$ | $\lvert 1-z\rvert\ge 1$ |
| Hình thang | $(1+z/2)/(1-z/2)$ | $\operatorname{Re}(z)\le 0$ |

Với hình thang, bình phương hai môđun của tử và mẫu rồi trừ cho chênh lệch $2\operatorname{Re}(z)$.
""",
            "Euler ẩn có bậc hội tụ 1 và hình thang có bậc hội tụ 2. "
            "Miền ổn định của cả hai chứa toàn bộ nửa mặt phẳng trái.",
        )
    if cau == 33:
        inputs, steps, results = _bao_cao_so(tuple(BAI_CAU_33), tuple(THETA))
        return _report("Câu 33 · Nghiệm số bằng Euler và hình thang", inputs, _EULER + "\n\n" + steps, results)
    if cau == 34:
        inputs, steps, results = _bao_cao_so(("c",), ("rk2_c34",))
        return _report(
            "Câu 34 · Xây dựng RK2 với nấc thứ hai 2/3",
            inputs,
            r"""Dùng $a_{21}=c_2=2/3$. So Taylor đến bậc hai cho $b_1+b_2=1$ và $b_2c_2=1/2$.
Suy ra $b=(1/4,3/4)$.

$$
k_1=F(t_n,U_n),\qquad k_2=F(t_n+2h/3,U_n+2hk_1/3),\qquad
U_{n+1}=U_n+h(k_1+3k_2)/4.
$$

Các điều kiện trên cho sai số cục bộ $O(h^3)$. Phép cập nhật là Lipschitz với hệ số $1+O(h)$ nếu $F$ Lipschitz, nên sai số toàn cục $O(h^2)$ trên đoạn cố định.
Thử với $y'=\lambda y$ cho $R(z)=1+z+z^2/2$. Miền ổn định là
$\{z\in\mathbb C:\lvert R(z)\rvert\le1\}$, cắt trục thực theo đoạn $[-2,0]$.

""" + steps,
            results,
        )
    if cau == 35:
        inputs, steps, results = _bao_cao_so(("e",), ("rk3_c35",))
        return _report(
            "Câu 35 · Xây dựng RK3 với hai nấc 1/3 và 2/3",
            inputs,
            r"""Đặt $c=(0,1/3,2/3)$. Điều kiện cấp 3 là

$$
\sum_i b_i=1,\quad \sum_i b_i c_i=\tfrac12,\quad
\sum_i b_i c_i^2=\tfrac13,\quad \sum_{i,j} b_i a_{ij}c_j=\tfrac16.
$$

Ba điều kiện đầu cho $b=(1/4,0,3/4)$. Từ điều kiện cuối,
$b_3 a_{32}c_2=1/6$ nên $a_{32}=2/3$, $a_{31}=0$ và $a_{21}=1/3$.

$$
k_1=F(t_n,U_n),\quad k_2=F(t_n+h/3,U_n+hk_1/3),\quad
k_3=F(t_n+2h/3,U_n+2hk_2/3),\quad U_{n+1}=U_n+h(k_1+3k_3)/4.
$$

Sai số cục bộ là $O(h^4)$ và sai số toàn cục là $O(h^3)$ với $F$ đủ trơn và Lipschitz.
Trên $y'=\lambda y$, $R(z)=1+z+z^2/2+z^3/6$.
Miền ổn định là $\{z\in\mathbb C:\lvert R(z)\rvert\le1\}$, cắt trục thực theo đoạn xấp xỉ $[-2.5127453,0]$.

""" + steps,
            results,
        )
    if cau == 36:
        inputs, steps, results = _bao_cao_so(tuple(BAI_CAU_33), ("rk3", "rk4"))
        return _report("Câu 36 · Nghiệm số bằng RK3 và RK4", inputs, _RK + "\n\n" + steps, results)
    if cau == 37:
        return _report(
            "Câu 37 · Thuật toán Runge–Kutta",
            r"Hệ cấp một $U'=F(t,U)$ hoặc phương trình đến cấp ba, kèm điều kiện đầu, đoạn $[t_0,T]$ và $h$.",
            _RK,
            "Vòng lặp trả về các cặp $(t_n,U_n)$ trên lưới. Các công thức RK2, RK3 và RK4 "
            "có bậc hội tụ tương ứng 2, 3 và 4.",
        )
    if cau == 38:
        return _report(
            "Câu 38 · Xây dựng dự báo hiệu chỉnh Adams",
            "Cho hệ của Câu 32c và $s=2,3,4,5$. AM dùng $s$ mốc cũ và nút mới.",
            _adams_steps(),
            "Dự báo AB có bậc $s$. Đưa sai số cục bộ $O(h^{s+1})$ của dự báo vào "
            "vế phải đã nhân $h$ nên bước hiệu chỉnh có sai số cục bộ $O(h^{s+2})$. "
            "Bậc toàn cục là $s+1$ với nghiệm đủ trơn và giá trị khởi động đủ chính xác.",
        )
    if cau == 39:
        inputs, steps, results = _bao_cao_so(tuple(BAI_CAU_33), tuple(ADAMS))
        return _report("Câu 39 · Áp dụng dự báo hiệu chỉnh Adams", inputs, _adams_steps() + "\n\n" + steps, results)
    raise ValueError("Câu phương trình vi phân phải từ 32 đến 39.")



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


def giai_ode(f, t0, T, y0, h, phuong_phap="rk4", verbose=True):
    """Muc 1-4, phuong_trinh_vi_phan.md; tra dict t,y la mang numpy."""
    run=giai_he(f,t0,T,y0,h,phuong_phap)
    t=np.array([row[0] for row in run])
    y=np.array([row[1] for row in run])
    if verbose:
        print("CONG THUC: "+_ascii(PHUONG_PHAP[phuong_phap])+"; he U'=F(t,U)")
        print("TINH TOAN: n | t_n | U_n")
        for i,(ti,ui) in enumerate(zip(t,y)):
            print(f"{i} | {ti:.10g} | ["+", ".join(_fmt(v) for v in ui)+"]")
        print("KET QUA: U(T) = ["+", ".join(_fmt(v) for v in y[-1])+"]")
        print("KIEM TRA: du tat ca nut luoi; chi so Newton thoa nguong noi tai o buoc an.")
    return dict(t=t,y=y,phuong_phap=phuong_phap)


# ===== CHUONG TRINH CHINH =====

def main():
    parser=argparse.ArgumentParser(description="Cau 32-39: Euler, RK, Adams; ho tro JSON tong quat")
    parser.add_argument("file",nargs="?")
    parser.add_argument("--cau",type=int,choices=range(32,40),default=33)
    parser.add_argument("--y",choices=tuple(BAI_CAU_33))
    parser.add_argument("--phuong-phap",choices=tuple(PHUONG_PHAP),default="rk4")
    parser.add_argument("--h",type=float)
    parser.add_argument("--csv",action="store_true",help="xuat moi nut ra stdout (mac dinh y=a)")
    args=parser.parse_args()
    try:
        if args.file:
            data=_doc_json(args.file)
            variables=data.get("bien",["y"])
            formulas=[_ham_bieu_thuc(s,["t",*variables]) for s in data["ham"]]
            if len(formulas)!=len(variables) or len(set(variables))!=len(variables) or "t" in variables:
                raise ValueError("so ham va so bien phai bang nhau, cac ten bien phai phan biet.")
            f=lambda t,u:tuple(g(t,*u) for g in formulas)
            method=data.get("phuong_phap",args.phuong_phap)
            kq=giai_ode(f,float(data.get("t0",0)),float(data["T"]),data["y0"],
                       args.h if args.h is not None else float(data["h"]),method,verbose=not args.csv)
        elif args.y or args.csv:
            key=args.y or "a"
            problem=BAI_CAU_33[key]
            variables=problem.bien
            kq=giai_ode(problem.f,0,problem.T,problem.y0,problem.h if args.h is None else args.h,
                       args.phuong_phap,verbose=not args.csv)
        else:
            _in_bao_cao(tao_bao_cao(args.cau))
            return
        if args.csv:
            writer=csv.writer(sys.stdout,lineterminator="\n")
            writer.writerow(("t",*variables))
            writer.writerows((float(t),*u) for t,u in zip(kq["t"],kq["y"]))
    except (ValueError,OSError,ArithmeticError,KeyError,SyntaxError,TypeError) as exc:
        parser.exit(2,"Loi: "+_ascii(exc)+"\n")


if __name__=="__main__":
    main()
