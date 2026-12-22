"""SAI PHAN BAI TOAN BIEN VA GIA TRI RIENG — Cau 40-41.
Input: p,q,f,r; [a,b], h; bien alpha*u+beta*u'=gamma.
Chay: python interpolation/bai_toan_bien.py --cau 40
      python interpolation/bai_toan_bien.py --cau 41 --y b --so-cap 3
      python interpolation/bai_toan_bien.py data/bien_vd.json
Thuat toan: docs/thuat_toan/bai_toan_bien.md. Chi can numpy.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Sequence
import numpy as np


HamSo = Callable[[float], float]


@dataclass(frozen=True)
class DieuKienBien:
    """Điều kiện alpha*u + beta*u' = gamma, đạo hàm theo chiều x tăng."""

    alpha: float
    beta: float
    gamma: float = 0.0

    def __post_init__(self) -> None:
        if not all(map(math.isfinite, (self.alpha, self.beta, self.gamma))):
            raise ValueError("Các hệ số biên phải là số hữu hạn.")
        if self.alpha == self.beta == 0:
            raise ValueError("Điều kiện biên cần alpha hoặc beta khác 0.")

    def thuan_nhat(self) -> DieuKienBien:
        return DieuKienBien(self.alpha, self.beta)


@dataclass(frozen=True)
class KetQuaBien:
    x: np.ndarray
    u: np.ndarray
    sai_so_he: float


@dataclass(frozen=True)
class CapGiaTriRieng:
    gia_tri: float
    ham_rieng: np.ndarray
    sai_so_he: float


@dataclass(frozen=True)
class KetQuaRieng:
    x: np.ndarray
    cac_cap: list[CapGiaTriRieng]


def giai_ba_duong_cheo(
    duoi: Sequence[float],
    cheo: Sequence[float],
    tren: Sequence[float],
    ve_phai: Sequence[float],
) -> list[float]:
    """Khử Gauss chọn chốt trong hai hàng liên tiếp, thời gian O(n)."""
    n = len(cheo)
    if n == 0 or len(ve_phai) != n or len(duoi) != n - 1 or len(tren) != n - 1:
        raise ValueError("Kích thước của hệ ba đường chéo không phù hợp.")
    if any(not math.isfinite(v) for day in (duoi, cheo, tren, ve_phai) for v in day):
        raise ValueError("Hệ ba đường chéo cần các phần tử hữu hạn.")
    d, c, g = list(cheo), list(tren), list(ve_phai)
    tren2 = [0.0] * max(n - 2, 0)
    for i, a in enumerate(duoi):
        if abs(d[i]) >= abs(a):
            if d[i] == 0:
                raise ValueError("Hệ ba đường chéo suy biến.")
            he_so = a / d[i]
            d[i + 1] -= he_so * c[i]
            g[i + 1] -= he_so * g[i]
        else:
            # Đổi hai hàng tạo thêm tối đa một phần tử ở đường chéo thứ hai.
            he_so = d[i] / a
            d[i] = a
            d[i + 1], c[i] = c[i] - he_so * d[i + 1], d[i + 1]
            g[i], g[i + 1] = g[i + 1], g[i] - he_so * g[i + 1]
            if i < n - 2:
                tren2[i] = c[i + 1]
                c[i + 1] = -he_so * c[i + 1]

    if d[-1] == 0:
        raise ValueError("Hệ ba đường chéo suy biến.")
    u = [0.0] * n
    u[-1] = g[-1] / d[-1]
    if n > 1:
        u[-2] = (g[-2] - c[-1] * u[-1]) / d[-2]
    for i in range(n - 3, -1, -1):
        u[i] = (g[i] - c[i] * u[i + 1] - tren2[i] * u[i + 2]) / d[i]
    if not all(map(math.isfinite, u)):
        raise ValueError("Nghiệm hệ ba đường chéo vượt phạm vi số thực.")
    return u


def _nhan_ba_duong_cheo(
    cheo: Sequence[float], ke: Sequence[float], u: Sequence[float]
) -> list[float]:
    v = [d * a for d, a in zip(cheo, u)]
    for i, e in enumerate(ke):
        v[i] += e * u[i + 1]
        v[i + 1] += e * u[i]
    return v


@dataclass
class _HeSaiPhan:
    x: list[float]
    do_rong: list[float]
    cheo: list[float]
    ke: list[float]
    ve_phai: list[float]
    bat_dau: int
    ket_thuc: int
    gia_tri_bien: list[float]

    def khoi_phuc(self, u: list[float]) -> list[float]:
        return self.gia_tri_bien[:self.bat_dau] + u + self.gia_tri_bien[self.ket_thuc:]


def _mau_ham(ham: HamSo, x: float, ten: str, *, duong: bool = False) -> float:
    v = ham(x)
    if not math.isfinite(v) or (duong and v <= 0):
        yeu_cau = "hữu hạn và dương" if duong else "hữu hạn"
        raise ValueError(f"{ten}({x:.12g}) phải {yeu_cau}.")
    return v


def _lap_he(
    p: HamSo,
    q: HamSo,
    f: HamSo,
    a: float,
    b: float,
    h: float,
    trai: DieuKienBien,
    phai: DieuKienBien,
) -> _HeSaiPhan:
    khoang = b - a
    if not all(map(math.isfinite, (a, b, h, khoang))) or khoang <= 0 or h <= 0:
        raise ValueError("Cần a < b và bước lưới h dương, hữu hạn.")
    ty_so = khoang / h
    if not math.isfinite(ty_so):
        raise ValueError("Số khoảng chia vượt phạm vi số thực.")
    n = round(ty_so)
    if n < 2 or not math.isclose(ty_so, n, rel_tol=0.0, abs_tol=1e-8):
        raise ValueError("Cần ít nhất hai khoảng và (b-a)/h nguyên.")

    x = [a + i * h for i in range(n)] + [b]
    if any(x[i + 1] <= x[i] for i in range(n)):
        raise ValueError("Bước lưới quá nhỏ so với độ lớn mốc.")
    do_rong = [h / 2] + [h] * (n - 1) + [h / 2]
    truyen = [_mau_ham(p, a + (i + 0.5) * h, "p", duong=True) / h for i in range(n)]
    cheo = [
        l + r + width * _mau_ham(q, xi, "q")
        for l, r, width, xi in zip([0.0] + truyen, truyen + [0.0], do_rong, x)
    ]
    ke = [-g for g in truyen]
    ve_phai = [width * _mau_ham(f, xi, "f") for width, xi in zip(do_rong, x)]
    gia_tri_bien = [0.0] * (n + 1)
    bat_dau, ket_thuc = 0, n + 1

    # Tích phân phương trình trên nửa ô biên. Hai thông lượng đi ra trái dấu
    # vì cả hai điều kiện đều dùng đạo hàm theo hướng x tăng.
    if trai.beta == 0:
        gia_tri_bien[0] = trai.gamma / trai.alpha
        ve_phai[1] -= ke[0] * gia_tri_bien[0]
        bat_dau = 1
    else:
        k = _mau_ham(p, a, "p", duong=True) / trai.beta
        cheo[0] -= k * trai.alpha
        ve_phai[0] -= k * trai.gamma
    if phai.beta == 0:
        gia_tri_bien[n] = phai.gamma / phai.alpha
        ve_phai[n - 1] -= ke[n - 1] * gia_tri_bien[n]
        ket_thuc = n
    else:
        k = _mau_ham(p, b, "p", duong=True) / phai.beta
        cheo[n] += k * phai.alpha
        ve_phai[n] += k * phai.gamma

    return _HeSaiPhan(
        x, do_rong[bat_dau:ket_thuc], cheo[bat_dau:ket_thuc],
        ke[bat_dau:ket_thuc - 1], ve_phai[bat_dau:ket_thuc],
        bat_dau, ket_thuc, gia_tri_bien,
    )


def giai_bai_toan_bien(
    p: HamSo,
    q: HamSo,
    f: HamSo,
    a: float,
    b: float,
    h: float,
    trai: DieuKienBien,
    phai: DieuKienBien,
) -> KetQuaBien:
    """Giải -(p*u')' + q*u = f với biên Dirichlet, Neumann hoặc Robin."""
    he = _lap_he(p, q, f, a, b, h, trai, phai)
    u = giai_ba_duong_cheo(he.ke, he.cheo, he.ke, he.ve_phai)
    au = _nhan_ba_duong_cheo(he.cheo, he.ke, u)
    sai_so_he = max(abs(v - w) for v, w in zip(au, he.ve_phai))
    return KetQuaBien(np.array(he.x), np.array(he.khoi_phuc(u)), sai_so_he)


def _dem_sturm(nguong: float, cheo: list[float], binh_phuong_ke: list[float]) -> int:
    # Đếm pivot âm của B - nguong*I. Quy ước pivot bằng 0 là âm rất nhỏ,
    # tương ứng đếm nghiệm nhỏ hơn hoặc bằng ngưỡng.
    pivot_min = 1e-300
    pivot = cheo[0] - nguong
    if abs(pivot) < pivot_min:
        pivot = -pivot_min
    count = int(pivot < 0)
    for d, e2 in zip(cheo[1:], binh_phuong_ke):
        pivot = d - nguong - e2 / pivot
        if abs(pivot) < pivot_min:
            pivot = -pivot_min
        count += pivot < 0
    return count


def _gia_tri_rieng_tang(
    cheo: list[float], ke: list[float], so_cap: int
) -> list[float]:
    do_lon_ke = list(map(abs, ke))
    ban_kinh = [a + b for a, b in zip([0.0] + do_lon_ke, do_lon_ke + [0.0])]
    trai = min(d - s for d, s in zip(cheo, ban_kinh)) - 1e-14
    phai = max(d + s for d, s in zip(cheo, ban_kinh)) + 1e-14
    bp_ke = [e * e for e in ke]
    gia_tri = []
    for k in range(1, so_cap + 1):
        a, b = trai, phai
        while b - a > 4e-16:
            m = (a + b) / 2
            if m == a or m == b:
                break
            if _dem_sturm(m, cheo, bp_ke) < k:
                a = m
            else:
                b = m
        gia_tri.append((a + b) / 2)
    return gia_tri


def _vector_rieng(
    cheo: list[float], ke: list[float], mu: float, da_tim: list[list[float]], k: int
) -> list[float]:
    # Lặp nghịch đảo dịch: dịch nhẹ khỏi nghiệm để hệ tuyến tính khả nghịch.
    rng = random.Random(k)
    u = [rng.uniform(-1, 1) for _ in cheo]
    dich = mu + 1e-11
    cheo_dich = [d - dich for d in cheo]
    for _ in range(16):
        u = giai_ba_duong_cheo(ke, cheo_dich, ke, u)
        for v in da_tim:
            dot = math.fsum(a * b for a, b in zip(u, v))
            u = [a - dot * b for a, b in zip(u, v)]
        norm = math.hypot(*u)
        if norm == 0:
            break
        u = [a / norm for a in u]
        bu = _nhan_ba_duong_cheo(cheo, ke, u)
        if max(abs(a - mu * b) for a, b in zip(bu, u)) <= 5e-15:
            if u[max(range(len(u)), key=lambda i: abs(u[i]))] < 0:
                u = [-a for a in u]
            return u
    raise ValueError(f"Lặp nghịch đảo chưa tìm được vector riêng thứ {k}.")


def giai_gia_tri_rieng(
    p: HamSo,
    q: HamSo,
    r: HamSo,
    a: float,
    b: float,
    h: float,
    trai: DieuKienBien,
    phai: DieuKienBien,
    so_cap: int | None = None,
) -> KetQuaRieng:
    """Giải (p*u')' - q*u = lambda*r*u. Lambda giảm dần, chuẩn u^T M u = 1."""
    if trai.gamma != 0 or phai.gamma != 0:
        raise ValueError("Bài toán giá trị riêng cần hai điều kiện biên thuần nhất.")
    he = _lap_he(p, q, lambda _: 0.0, a, b, h, trai, phai)
    m = len(he.cheo)
    if so_cap is None:
        so_cap = m
    if type(so_cap) is not int or not 1 <= so_cap <= m:
        raise ValueError(f"Số cặp riêng phải là số nguyên từ 1 đến {m}.")

    khoi_luong = [
        w * _mau_ham(r, x, "r", duong=True)
        for w, x in zip(he.do_rong, he.x[he.bat_dau:he.ket_thuc])
    ]
    if not all(w > 0 and math.isfinite(w) for w in khoi_luong):
        raise ValueError("Các phần tử khối lượng r(x) nhân độ rộng ô phải dương và hữu hạn.")
    can_m = [math.sqrt(w) for w in khoi_luong]
    cheo = [d / c / c for d, c in zip(he.cheo, can_m)]
    ke = [e / can_m[i] / can_m[i + 1] for i, e in enumerate(he.ke)]
    if not all(map(math.isfinite, cheo + ke)):
        raise ValueError("Các phần tử toán tử chuẩn hóa vượt phạm vi số thực.")
    co = max(map(abs, cheo + ke)) or 1.0
    cheo_chuan, ke_chuan = [d / co for d in cheo], [e / co for e in ke]

    vectors: list[list[float]] = []
    cac_cap = []
    for k, mu_chuan in enumerate(_gia_tri_rieng_tang(cheo_chuan, ke_chuan, so_cap), 1):
        v = _vector_rieng(cheo_chuan, ke_chuan, mu_chuan, vectors, k)
        vectors.append(v)
        mu = co * mu_chuan
        u = [a / c for a, c in zip(v, can_m)]
        au = _nhan_ba_duong_cheo(he.cheo, he.ke, u)
        sai_so_he = max(abs(a - mu * m * b) for a, m, b in zip(au, khoi_luong, u))
        cac_cap.append(CapGiaTriRieng(-mu, np.array(he.khoi_phuc(u)), sai_so_he))
    return KetQuaRieng(np.array(he.x), cac_cap)


@dataclass(frozen=True)
class MauC40:
    nhan: str
    a: float
    b: float
    p: HamSo
    q: HamSo
    f: HamSo
    trai: DieuKienBien
    phai: DieuKienBien
    cong_thuc: tuple[str, str, str, str]


def _p_abc(x: float) -> float:
    return x * x + 1


def _q_abc(x: float) -> float:
    return 4 * x**4 - 4 * x**2 + 5


def _f_abc(x: float) -> float:
    return 1.25 * x * math.exp(-x * x)


def _mau_abc(nhan: str, trai: DieuKienBien, phai: DieuKienBien, bien: str) -> MauC40:
    return MauC40(nhan, 0, 3, _p_abc, _q_abc, _f_abc, trai, phai,
                  ("x^2+1", "4x^4-4x^2+5", "1.25xe^{-x^2}", bien))


CAC_BAI_C40 = (
    _mau_abc("a", DieuKienBien(0, 1, 1.5), DieuKienBien(0, 1, 2),
             r"u'(0)=1.5,\ u'(3)=2"),
    _mau_abc("b", DieuKienBien(1, 0, 2), DieuKienBien(1, 0, 5),
             r"u(0)=2,\ u(3)=5"),
    _mau_abc("c", DieuKienBien(-2, 1, -1), DieuKienBien(-1, 1, -2.5),
             r"u'(0)-2u(0)=-1,\ u'(3)-u(3)=-2.5"),
    MauC40("d", 1, 3, lambda x: (x + 1)**2, lambda x: x**4 + 1,
           lambda x: 1.25 * x * x * math.cos(x),
           DieuKienBien(0, 1, 1.2), DieuKienBien(0, 1, -1.15),
           (r"(x+1)^2", "x^4+1", r"1.25x^2\cos x", r"u'(1)=1.2,\ u'(3)=-1.15")),
    MauC40("e", 1, 4, lambda x: 1 + math.cos(x)**2, lambda x: 2.0,
           lambda x: math.exp(x) * math.sin(x),
           DieuKienBien(-1.5, 1, 2), DieuKienBien(-3, 1, 5),
           (r"1+\cos^2 x", "2", r"e^x\sin x",
            r"u'(1)-1.5u(1)=2,\ u'(4)-3u(4)=5")),
    MauC40("f", 0, 3, lambda x: 1 / (x * x + 1), lambda x: math.log1p(x * x),
           lambda x: 3 * x * math.log(x * x + 3),
           DieuKienBien(1, 0, 1), DieuKienBien(1, 0, 1),
           (r"\frac{1}{x^2+1}", r"\ln(1+x^2)", r"3x\ln(x^2+3)", r"u(0)=u(3)=1")),
)

CAC_TRONG_SO_C41 = (
    ("a", r"1+\cos^2 x", lambda x: 1 + math.cos(x)**2),
    ("b", "x^2+x+1", lambda x: x * x + x + 1),
    ("c", r"\ln(x^2+3)", lambda x: math.log(x * x + 3)),
)


def _bao_cao_c40() -> str:
    h = 0.1
    ket_qua = [
        giai_bai_toan_bien(m.p, m.q, m.f, m.a, m.b, h, m.trai, m.phai)
        for m in CAC_BAI_C40
    ]
    lines = [
        "# Câu 40 · Sai phân cho bài toán biên", "",
        "## 1. Thông số đầu vào", "",
        r"Giải $-(pu')'+qu=f$ với $h=0.1$.", "",
        "| Ý | Đoạn | $p(x)$ | $q(x)$ | $f(x)$ | Biên |",
        "|---|---|---|---|---|---|",
    ]
    for m in CAC_BAI_C40:
        p, q, f, bien = m.cong_thuc
        lines.append(f"| {m.nhan} | $[{m.a},{m.b}]$ | ${p}$ | ${q}$ | ${f}$ | ${bien}$ |")
    lines.extend([
        "", "## 2. Các bước thực hiện theo thuật toán", "",
        r"Đặt $x_i=a+ih$ và $s_i=p(x_i+h/2)/h$. Dùng thông lượng $s_i(U_{i+1}-U_i)$ "
        "tại mặt phải mỗi ô rồi cân bằng nguồn và thông lượng.", "",
        r"$$-s_{i-1}U_{i-1}+(s_{i-1}+s_i+hq_i)U_i-s_iU_{i+1}=hf_i.$$",
        "",
        r"Với Dirichlet, thế trực tiếp giá trị biên vào hàng bên cạnh. "
        r"Với $\alpha U+\beta u'=\gamma$ và $\beta\ne0$, tích phân trên nửa ô biên rồi thế $u'$ từ điều kiện biên. "
        r"Tại đầu trái và đầu phải lần lượt thu được", "",
        r"$$"
        r"(s_0+\tfrac h2q_0-p_0\alpha_L/\beta_L)U_0-s_0U_1"
        r"=\tfrac h2f_0-p_0\gamma_L/\beta_L.$$",
        "",
        r"$$"
        r"-s_{N-1}U_{N-1}+(s_{N-1}+\tfrac h2q_N+p_N\alpha_R/\beta_R)U_N"
        r"=\tfrac h2f_N+p_N\gamma_R/\beta_R.$$",
        "",
        r"Chẳng hạn C40a có $s_0=10.025$, $q(0)=5$, $p(0)=1$ và $f(0)=0$. "
        r"Hàng đầu trở thành $10.275U_0-10.025U_1=-1.5$.", "",
        "Giải hệ ba đường chéo bằng khử Gauss chọn chốt giữa hai hàng liên tiếp. "
        "Thế lùi để thu dãy giá trị tại các mốc.", "",
        "## 3. Kết luận", "",
        "| Ý | $U(a)$ | $U(b)$ | Số dư lớn nhất của hệ |",
        "|---|---:|---:|---:|",
    ])
    for m, kq in zip(CAC_BAI_C40, ket_qua):
        lines.append(f"| {m.nhan} | {kq.u[0]:.10g} | {kq.u[-1]:.10g} | {kq.sai_so_he:.3e} |")

    for nhom in ((0, 1, 2, 5), (3,), (4,)):
        these = [ket_qua[i] for i in nhom]
        names = ", ".join(f"40{CAC_BAI_C40[i].nhan}" for i in nhom)
        lines.extend([
            "", f"### Nghiệm tại tất cả các mốc của {names}", "",
            "| $x_i$ | " + " | ".join(f"40{CAC_BAI_C40[i].nhan}" for i in nhom) + " |",
            "|---:|" + "---:|" * len(nhom),
        ])
        for x, *us in zip(these[0].x, *(k.u for k in these)):
            lines.append("| " + " | ".join([f"{x:.1f}"] + [f"{u:.10g}" for u in us]) + " |")
    return "\n".join(lines) + "\n"


def _bao_cao_c41() -> str:
    lines = [
        "# Câu 41 · Giá trị riêng trên lưới đều", "",
        "## 1. Thông số đầu vào", "",
        r"Bước $h=0.1$. Đề dẫn $p,q$ từ sáu ý C40 và cho ba trọng số $r$."
        " Vì đề chưa chỉ định ghép ý hoặc điều kiện biên riêng cho C41, "
        "xét cả 18 tổ hợp. Với mỗi ý C40, giữ đoạn và toán tử biên rồi đặt vế phải "
        "hai điều kiện biên về 0 để xác định bài toán giá trị riêng.", "",
        "| Nhãn trọng số | $r(x)$ |", "|---|---|",
    ]
    for nhan, cong_thuc, _ in CAC_TRONG_SO_C41:
        lines.append(f"| {nhan} | ${cong_thuc}$ |")
    lines.extend([
        "", "## 2. Các bước thực hiện theo thuật toán", "",
        r"Từ sai phân bảo toàn C40, lập $AU=\mu MU$ cho toán tử $-(pu')'+qu$. "
        r"Ma trận $A$ đối xứng ba đường chéo, $M_{ii}=\omega_i r(x_i)$, "
        r"trong đó $\omega_i=h$ tại điểm trong và $h/2$ tại đầu mút chưa ấn định. "
        r"Loại các nút có biên Dirichlet thuần nhất.", "",
        r"Lập $B=M^{-1/2}AM^{-1/2}$. Chia đôi miền chứa phổ bằng các đĩa Gershgorin. "
        r"Tại mỗi ngưỡng $z$, đếm số chốt âm của $B-zI$ bằng truy hồi Sturm "
        r"$d_1=b_{11}-z$, $d_i=b_{ii}-z-b_{i,i-1}^2/d_{i-1}$. "
        r"Tìm vector riêng bằng lặp nghịch đảo dịch và chuẩn hóa $U^\top M U=1$.", "",
        r"Phương trình đề bài dùng toán tử $ (pu')'-qu$, do đó $\lambda=-\mu$. "
        r"Bảng sắp $\lambda_1\ge\lambda_2\ge\cdots$ và báo số dư "
        r"$\max_i\lvert(AU+\lambda MU)_i\rvert$ trước khi làm tròn.", "",
        r"So sánh $\lambda_1$ trên hai lưới $h=0.1$ và $h/2$ để xem độ nhạy với bước chia.", "",
        "## 3. Kết luận", "",
        r"| Ý C40 | Trọng số | Số trị riêng | $\lambda_1$ | $\lambda_2$ | $\lambda_3$ | $\lambda_{\rm cuối}$ | Số dư lớn nhất | $\lambda_1(h/2)$ |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    details = []
    for mau in CAC_BAI_C40:
        for nhan, _, r in CAC_TRONG_SO_C41:
            kq = giai_gia_tri_rieng(mau.p, mau.q, r, mau.a, mau.b, 0.1,
                                   mau.trai.thuan_nhat(), mau.phai.thuan_nhat())
            min_kq = giai_gia_tri_rieng(mau.p, mau.q, r, mau.a, mau.b, 0.05,
                                       mau.trai.thuan_nhat(), mau.phai.thuan_nhat(), so_cap=1)
            cac_cap = kq.cac_cap
            three = cac_cap[:3]
            tri_rieng = " | ".join(f"{c.gia_tri:.10g}" for c in three)
            e = max(c.sai_so_he for c in cac_cap)
            lines.append(
                f"| 40{mau.nhan} | {nhan} | {len(cac_cap)} | {tri_rieng} | "
                f"{cac_cap[-1].gia_tri:.10g} | {e:.3e} | {min_kq.cac_cap[0].gia_tri:.10g} |"
            )
            details.extend([
                "", f"### Bộ 40{mau.nhan}, trọng số {nhan}", "",
                r"Phổ theo thứ tự giảm dần, mỗi cột là một giá trị $\lambda_k$.", "",
                "```text",
            ])
            gia_tri_day_du = [f"{c.gia_tri:.10g}" for c in cac_cap]
            for i in range(0, len(gia_tri_day_du), 6):
                details.append("  ".join(gia_tri_day_du[i:i+6]))
            details.extend([
                "```", "",
                r"| $x_i$ | $U_1(x_i)$ | $U_2(x_i)$ | $U_3(x_i)$ |",
                "|---:|---:|---:|---:|",
            ])
            for x, *us in zip(kq.x, *(c.ham_rieng for c in three)):
                details.append("| " + " | ".join([f"{x:.1f}"] + [f"{u:.9g}" for u in us]) + " |")
    lines.extend(details)
    lines.extend([
        "", "Các bảng trên ghi ba hàm riêng đầu. Hàm Python giai_gia_tri_rieng trả "
        "về vector riêng đầy đủ cho mỗi giá trị và cho phép chọn số cặp cần tính.", "",
    ])
    return "\n".join(lines)


def tao_bao_cao(cau: int) -> str:
    """Trả lời giải Markdown của Câu 40 hoặc Câu 41."""
    if cau == 40:
        return _bao_cao_c40()
    if cau == 41:
        return _bao_cao_c41()
    raise ValueError("Chọn Câu 40 hoặc Câu 41.")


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
    parser=argparse.ArgumentParser(description="Cau 40-41: bai toan bien va gia tri rieng")
    parser.add_argument("file",nargs="?")
    parser.add_argument("--cau",type=int,choices=(40,41),default=40)
    parser.add_argument("--y",choices=tuple("abcdef"))
    parser.add_argument("--r",choices=tuple("abc"),default="a")
    parser.add_argument("--h",type=float,default=0.1)
    parser.add_argument("--so-cap",type=int)
    parser.add_argument("--csv",action="store_true")
    args=parser.parse_args()
    try:
        if not args.file and not args.y and not args.csv:
            _in_bao_cao(tao_bao_cao(args.cau))
            return
        if args.file:
            data=_doc_json(args.file)
            p,q,f=(_ham_bieu_thuc(data[key],["x"]) for key in ("p","q","f"))
            a,b,h=(float(data[key]) for key in ("a","b","h"))
            left,right=DieuKienBien(*data["trai"]),DieuKienBien(*data["phai"])
            r=_ham_bieu_thuc(data.get("r","1"),["x"])
        else:
            problem=CAC_BAI_C40[ord(args.y or "a")-ord("a")]
            p,q,f,a,b,left,right=problem.p,problem.q,problem.f,problem.a,problem.b,problem.trai,problem.phai
            h=args.h
            r=CAC_TRONG_SO_C41[ord(args.r)-ord("a")][2]
        if args.cau==40:
            kq=giai_bai_toan_bien(p,q,f,a,b,h,left,right)
            rows=list(zip(kq.x,kq.u))
            header=("x","u")
            error=kq.sai_so_he
        else:
            if args.file and (left.gamma!=0 or right.gamma!=0):
                raise ValueError("file gia tri rieng phai cho bien thuan nhat gamma=0.")
            kq=giai_gia_tri_rieng(p,q,r,a,b,h,left.thuan_nhat(),right.thuan_nhat(),args.so_cap)
            rows=list(zip(kq.x,*(cap.ham_rieng for cap in kq.cac_cap)))
            header=("x",*(f"lambda={cap.gia_tri:.16g}" for cap in kq.cac_cap))
            error=max(cap.sai_so_he for cap in kq.cac_cap)
        if args.csv:
            writer=csv.writer(sys.stdout,lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
        else:
            print("CONG THUC: sai phan bao toan; he ba duong cheo")
            print("TINH TOAN: "+" | ".join(header))
            for row in rows:
                print(" | ".join(_fmt(v) for v in row))
            print("KET QUA: du tat ca nut luoi"+("; lambda = ["+", ".join(_fmt(cap.gia_tri) for cap in kq.cac_cap)+"]" if args.cau==41 else ""))
            print("KIEM TRA: max phan du he = "+_fmt(error))
    except (ValueError,OSError,ArithmeticError,KeyError,SyntaxError,TypeError) as exc:
        parser.exit(2,"Loi: "+_ascii(exc)+"\n")


if __name__=="__main__":
    main()
