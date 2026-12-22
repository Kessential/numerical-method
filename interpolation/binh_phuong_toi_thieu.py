"""
PHUONG PHAP BINH PHUONG TOI THIEU
Thuat toan: docs/thuat_toan/binh_phuong_toi_thieu.md

Du lieu (x_i, y_i), i = 1..n; co so phi_1..phi_m nhap bang bieu thuc theo x, cach nhau boi ';'
(vd "x; 1/x", "x^2; cos(x); 1"; ham: sin cos tan exp ln log sqrt abs arctan, hang pi e).
Dang ham (chon 1):
  1. y = a_1 phi_1(x) + ... + a_m phi_m(x)          -> he chuan M a = d = Phi^t y, giai bang Cholesky (muc 1, 2)
  2. y = a e^(b_1 phi_1(x) + ... + b_m phi_m(x)) + d -> tuyen tinh hoa ln(s(y - d)) (muc 3); hieu chinh Gauss-Newton (muc 4) an, bat bang --gn
  3. y = a x^b + d                                  -> nhu 2 voi phi_1 = ln(x + S_x)
(d la hang so biet truoc, mac dinh 0, vd y = a e^(bx) - 2 thi d = -2.)
Buoc 0 dang 2, 3 (theo dap an giua ky 20251): y - d co diem trai dau so voi da so (hoac = 0): it (<= 10% so diem)
-> loai cac diem do; nhieu -> tinh tien y + S_y, S_y = floor(|min|) + 1. Dang 3 co x <= 0: tuong tu (loai / S_x).
Sai so trung binh phuong sigma = sqrt(1/n sum (g(x_i) - y_i)^2) luon tinh tren y goc.

Cach chay:
  python interpolation/binh_phuong_toi_thieu.py                 -> nhap tu ban phim (Enter = mac dinh)
  python interpolation/binh_phuong_toi_thieu.py data/<file>.txt -> moi dong la 1 cau tra loi, theo thu tu cau hoi:
                                         dang ham / x / y / co so (dang 1, 2) / d (dang 2, 3)
  python interpolation/binh_phuong_toi_thieu.py <file>.xlsx|.csv|.txt bang -> bang du lieu; file co nhieu bo du lieu canh nhau
                                         (vd data cau 23) -> chon bo; cac cau con lai nhap tu ban phim
  VD cau 23a: python interpolation/binh_phuong_toi_thieu.py "data/data Câu 23.xlsx"  roi nhap: 1 / 1 / x; 1/x
  Them --gn (vd python interpolation/binh_phuong_toi_thieu.py --gn <file>) -> dang 2, 3 chay them hieu chinh Gauss-Newton.
O tach bang khoang trang, ';' hoac tab. Dau ',' giua hai chu so = dau thap phan.
"""

import csv
import math
import re
import sys
import unicodedata

import numpy as np

# ===== CAC HAM CONG CU =====

def fmt(v, spec=None, nho=1e-12):
    """So tinh ra: toi da 6 chu so thap phan, bo so 0 thua; |v| < 1e-4 -> dang e (9.14e-04); |v| < nho -> 0
    (danh gia sai so: nho = 0 de khong mat so rat nho).
    spec (vd '.10g') -> in theo spec (so lieu de cho giu nguyen)."""
    if v == 0 or abs(v) < nho:
        return "0"
    if spec:
        return format(v, spec)
    if abs(v) < 1e-4:
        m, e = format(v, ".6e").split("e")
        return m.rstrip("0").rstrip(".") + "e" + e
    s = format(v, ".6f").rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def fmt_bang(v):
    """So trong bang: nhu fmt."""
    return fmt(v)


def vec(v, spec=None):
    """In vector dang [v0, v1, ...] (so theo fmt; so lieu de cho: spec = '.10g')."""
    return "[" + ", ".join(fmt(x, spec) for x in v) + "]"


def ngan(s, toi_da=240):
    """Rut gon chuoi qua dai (bang du lieu lon) khi in XU LY DU LIEU."""
    return s if len(s) <= toi_da else s[:toi_da // 2] + " ... " + s[-toi_da // 4:]


def in_bang(cot, hang, le="  ", khung=None, nhan_khung=""):
    """In bang; o la so / chuoi / None (trong); hang = None -> ke ngang. Do rong tung cot tu dong.
    khung = j: ke '|' truoc cot j (phan ben phai la ma tran duoc khoanh), nhan_khung in phia tren phan do."""
    S = [None if h is None else ["" if v is None else v if isinstance(v, str) else fmt_bang(v) for v in h]
         for h in hang]
    so_cot = max([len(cot)] + [len(h) for h in S if h])
    rong = [len(cot[j]) if j < len(cot) else 0 for j in range(so_cot)]
    for h in S:
        for j, s in enumerate(h or []):
            rong[j] = max(rong[j], len(s))
    rong = [r + 2 for r in rong]

    def dong(o):
        o = list(o) + [""] * (so_cot - len(o))
        if khung is None:
            return le + "".join(f"{s:>{r}}" for s, r in zip(o, rong))
        return (le + "".join(f"{s:>{r}}" for s, r in zip(o[:khung], rong[:khung])) + " |"
                + "".join(f"{s:>{r}}" for s, r in zip(o[khung:], rong[khung:])))

    if khung is not None and nhan_khung:
        print(le + " " * (sum(rong[:khung]) + 2) + f"{nhan_khung:^{sum(rong[khung:])}}".rstrip())
    print(dong(cot))
    ke = le + "-" * sum(rong) if khung is None else le + "-" * sum(rong[:khung]) + "-+" + "-" * sum(rong[khung:])
    print(ke)
    for h in S:
        print(ke if h is None else dong(h))


def so_ngoac(v):
    """So theo fmt; so am dat trong ngoac."""
    s = fmt(v)
    return f"({s})" if s.startswith("-") else s


def cong(v):
    """So hang cong them: 1.641 -> ' + 1.641', -2 -> ' - 2', 0 -> ''."""
    return "" if not v else f" + {fmt(v)}" if v > 0 else f" - {fmt(-v)}"


def kiem(nhan, sai):
    """1 dong KIEM TRA, can thang dau '='."""
    print(f"  {nhan:<62} = {sai:.2e}")


def doc_o(o):
    """Buoc 0: 1 o -> (so | None, ghi chu sua, ly do loai | None)."""
    s = o.strip()
    if not s:
        return None, [], "o rong"
    sua = []
    t = re.sub("[−–—]", "-", s)                       # dau tru Unicode (copy tu PDF) -> '-'
    if t != s:
        sua.append("doi dau tru Unicode thanh '-'")
    t2 = re.sub(r"(?<=\d),(?=\d)", ".", t)            # ',' thap phan -> '.'
    if t2 != t:
        sua.append("doi dau ',' thap phan thanh '.'")
    t = t2
    try:
        v = float(t)
    except ValueError:
        la = re.sub(r"[0-9eE+\-.]", "", t)
        if any(ch.isalpha() for ch in la) or not re.search(r"\d", t):
            return None, sua, "o chu"
        try:
            v = float(re.sub(r"[^0-9eE+\-.]", "", t))   # bo ky tu la khong phai chu (*, khoang trang dac biet...)
        except ValueError:
            return None, sua, "khong doc duoc so"
        sua.append(f"bo ky tu la {la!r}")
    if not math.isfinite(v):
        return None, sua, "NaN" if v != v else "vo cung"
    return v, sua, None


def tach_o(dong):
    """Tach 1 dong thanh cac o. Co ';' hoac tab -> giu o rong; nguoc lai tach theo khoang trang."""
    dong = re.sub(r",(?!\d)|(?<!\d),", " ", dong).strip()   # ',' khong nam giua 2 chu so -> phan tach
    if not re.search(r"[;\t]", dong):
        return dong.split()
    o = []
    for phan in re.split(r"[;\t]", dong):
        o += phan.split() or [""]
    while o and o[0] == "":                            # ';' thua o hai dau
        o.pop(0)
    while o and o[-1] == "":
        o.pop()
    return o


def tach_o_giu(dong):
    """Tach 1 dong file bang thanh o, giu dung vi tri cot: tab / ';' / ',' (csv) / khoang trang."""
    if "\t" in dong:
        return [o.strip() for o in dong.split("\t")]
    if ";" in dong:
        return [o.strip() for o in dong.split(";")]
    if re.search(r",(?!\d)|(?<!\d),", dong):
        return [o.strip() for o in next(csv.reader([dong]))]
    return dong.split()


def la_file_bang(duong_dan):
    """File la bang so lieu (.csv/.xlsx/.xls, hoac .txt co >= 5 dong bat dau bang 2 o so)? Nguoc lai: file tra loi."""
    if duong_dan.lower().endswith((".csv", ".xlsx", ".xls")):
        return True
    with open(duong_dan, encoding="utf-8-sig") as f:
        dong = [d for d in f.read().splitlines() if d.strip()]
    dem = 0
    for d in dong:
        o = tach_o_giu(d)
        dem += len(o) >= 2 and doc_o(o[0])[0] is not None and doc_o(o[1])[0] is not None
    return dem >= 5 and 2 * dem >= len(dong)


NHAN = re.compile(r"^[xy](_?i)?\s*[:=]?$", re.I)


def bo_nhan(o):
    """Bo nhan dau hang ('x', 'y', 'x_i:', 'y =' ...)."""
    if o and NHAN.match(o[0].strip()):
        o = o[1:]
        if o and o[0].strip() in (":", "="):
            o = o[1:]
    return o


def doc_day_so(text, ten, bao):
    """Day so (xbar, k): bo o loi va ghi vao bao."""
    so = []
    for o in tach_o(text):
        v, sua, loai = doc_o(o)
        bao += [f"{ten}: {g}" for g in sua]
        if loai:
            bao.append(f"{ten}: loai {o!r} ({loai})")
        else:
            so.append(v)
    return so


def khong_dau(s):
    """Bo dau tieng Viet de in ra console."""
    s = unicodedata.normalize("NFKD", s).replace("đ", "d").replace("Đ", "D")
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def doc_luoi(duong_dan):
    """File -> luoi o (list hang, moi hang list chuoi)."""
    if duong_dan.lower().endswith((".xlsx", ".xls")):
        try:
            import pandas as pd
            df = pd.read_excel(duong_dan, header=None, dtype=str)
        except ImportError as e:
            raise ValueError(f"doc file Excel can pandas + openpyxl ({e}); hay luu bang thanh .csv.")
        return [["" if not isinstance(v, str) else v for v in h] for h in df.values.tolist()]
    with open(duong_dan, encoding="utf-8-sig") as f:
        dong = f.read().splitlines()
    return [tach_o_giu(d) for d in dong]                 # giu dung vi tri cot


def tim_khoi(luoi):
    """Cac bo du lieu: 2 hang (x, y) hoac cac cap cot lien ke cung co >= 3 o so tren cung dong.
    Tra ve [(nhan, o_x, o_y, vi_tri)]."""
    luoi = [h for h in luoi if any(c.strip() for c in h)]
    if not luoi:
        raise ValueError("file khong co du lieu.")
    C = max(len(h) for h in luoi)
    luoi = [h + [""] * (C - len(h)) for h in luoi]
    giu = [j for j in range(C) if any(h[j].strip() for h in luoi)]
    if len(luoi) == 2 and len(giu) > 2:                           # 2 hang: x / y
        return [("2 hang x, y", bo_nhan([luoi[0][j] for j in giu]), bo_nhan([luoi[1][j] for j in giu]), "o thu")]
    so = [[doc_o(c)[0] is not None for c in h] for h in luoi]
    khoi, j = [], 0
    while j < C - 1:
        dong = [i for i in range(len(luoi)) if so[i][j] and so[i][j + 1]]
        if len(dong) >= 3:
            i0, i1 = dong[0], dong[-1]
            chu = [luoi[i][c].strip() for i in range(i0) for c in (j - 1, j, j + 1)
                   if 0 <= c < C and luoi[i][c].strip() and doc_o(luoi[i][c])[0] is None]
            ten = khong_dau(" ".join(chu)) or f"cot {j + 1}-{j + 2}"
            khoi.append((f"{ten} (cot {j + 1}-{j + 2}, dong {i0 + 1}-{i1 + 1})",
                         [luoi[i][j] for i in range(i0, i1 + 1)], [luoi[i][j + 1] for i in range(i0, i1 + 1)],
                         f"dong (tu {i0 + 1}) thu"))
            j += 2
        else:
            j += 1
    if not khoi:
        raise ValueError("khong tim thay cap cot (x, y) nao co it nhat 3 dong so.")
    return khoi


def lam_sach(ox, oy, vi_tri, bao):
    """Buoc 0: cap o (x, y) -> x, y sach (khong gop moc trung, khong sap xep)."""
    if len(ox) != len(oy):
        raise ValueError(f"hang x co {len(ox)} o, hang y co {len(oy)} o -> khong ghep cap duoc.")
    sua, x, y = {}, [], []
    for j, (a, b) in enumerate(zip(ox, oy), 1):
        vx, sx, lx = doc_o(a)
        vy, sy, ly = doc_o(b)
        for ten, ds in (("x", sx), ("y", sy)):
            for g in ds:
                sua.setdefault(f"{ten}: {g}", []).append(j)
        if lx or ly:
            ly_do = ", ".join(f"{t} = {o!r}: {l}" for t, o, l in (("x", a, lx), ("y", b, ly)) if l)
            bao.append(f"loai cap {vi_tri} {j} ({ly_do})")
        else:
            x.append(vx)
            y.append(vy)
    bao[:0] = [f"{g} ({vi_tri} {', '.join(map(str, ds))})" for g, ds in sorted(sua.items(), key=lambda m: m[0][0])]
    trung = len(x) - len(set(x))
    if trung:
        bao.append(f"co {trung} moc x trung (giu nguyen: binh phuong toi thieu cho phep nhieu quan sat tai 1 x)")
    return x, y


HAM = {"sin": np.sin, "cos": np.cos, "tan": np.tan, "exp": np.exp, "ln": np.log, "log": np.log,
       "sqrt": np.sqrt, "abs": np.abs, "arctan": np.arctan, "atan": np.arctan, "pi": math.pi, "e": math.e}


def doc_co_so(text):
    """Buoc 0: chuoi co so -> [(ten, ham)]; sai cu phap -> ValueError."""
    s = re.sub("[−–—]", "-", text)
    co_so = []
    for t in (t.strip() for t in re.split(r";|\n", s)):
        if not t:
            continue
        bt = t.replace("^", "**")
        if re.search(r"__|[\[\]{}]|lambda|import", bt):
            raise ValueError(f"co so {t!r} khong hop le.")
        try:
            ma = compile(bt, "<co so>", "eval")
        except SyntaxError:
            raise ValueError(f"co so {t!r} sai cu phap.")
        la = [ten for ten in ma.co_names if ten not in HAM and ten != "x"]
        if la:
            raise ValueError(f"co so {t!r} co ten la {la} (chi dung x va {', '.join(HAM)}).")
        co_so.append((t, lambda xv, ma=ma: np.broadcast_to(
            np.asarray(eval(ma, {"__builtins__": {}}, dict(HAM, x=xv)), dtype=float), np.shape(xv)).copy()))
    if not co_so:
        raise ValueError("chua nhap ham co so.")
    return co_so


def gia_tri_co_so(co_so, x, bao):
    """Phi (n x m); loai diem lam phi_j khong xac dinh. Tra ve (Phi, chi so giu)."""
    xv = np.array(x, dtype=float)
    with np.errstate(all="ignore"):
        Phi = np.column_stack([f(xv) for _, f in co_so])
    tot = np.all(np.isfinite(Phi), axis=1)
    for i in np.where(~tot)[0]:
        bad = [ten for (ten, _), v in zip(co_so, Phi[i]) if not np.isfinite(v)]
        bao.append(f"loai diem x = {x[i]:.10g}: co so {', '.join(bad)} khong xac dinh")
    return Phi[tot], np.where(tot)[0]


TY_LE_LOAI = 0.1             # Buoc 0: so diem trai dau <= 10% so diem -> loai, nhieu hon -> tinh tien


def xu_ly_dau(v, s=None):
    """Buoc 0 dang mu / luy thua (theo dap an giua ky 20251): s = dau can co (None: dau cua da so v_i);
    q = so diem co s*v_i <= 0. q = 0 -> giu nguyen; q <= 10% so diem -> loai q diem do;
    q > 10% -> tinh tien S = s*(floor(max |v_i| cua q diem do) + 1) de moi s*(v_i + S) > 0.
    Tra ve (s, giu: mang bool cac diem giu lai, S)."""
    v = np.asarray(v, dtype=float)
    if s is None:
        s = 1.0 if np.sum(v > 0) >= np.sum(v < 0) else -1.0
    sai = s * v <= 0
    q = int(np.sum(sai))
    if q == 0:
        return s, np.ones(len(v), dtype=bool), 0.0
    if q <= TY_LE_LOAI * len(v):
        return s, ~sai, 0.0
    return s, np.ones(len(v), dtype=bool), s * (math.floor(float(np.max(np.abs(v[sai])))) + 1)


# ===== THUAT TOAN =====

def cholesky(M, d, ten=None):
    """Muc 2: giai M a = d bang Cholesky M = L L^T; ten = ten cac ham co so de bao loi. Tra ve (a, L, u)."""
    m = len(d)
    L = [[0.0] * m for _ in range(m)]
    for j in range(m):                                            # Buoc 1 - Phan tich
        p = M[j][j] - sum(L[j][k] ** 2 for k in range(j))
        # Nguong theo cot j: khong nham co so nho voi co so phu thuoc.
        if p <= 1e-12 * abs(M[j][j]):
            ham = f"co so {ten[j]!r}" if ten else f"ham co so thu {j + 1}"
            raise ValueError(f"M khong xac dinh duong: {ham} "
                             + ("bang 0 tren du lieu." if j == 0 else "phu thuoc tuyen tinh vao cac ham truoc tren du lieu."))
        L[j][j] = math.sqrt(p)
        for i in range(j + 1, m):
            L[i][j] = (M[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    u = [0.0] * m
    for j in range(m):                                            # Buoc 2 - L u = d (the xuoi)
        u[j] = (d[j] - sum(L[j][k] * u[k] for k in range(j))) / L[j][j]
    a = [0.0] * m
    for j in range(m - 1, -1, -1):                                # Buoc 3 - L^T a = u (the nguoc)
        a[j] = (u[j] - sum(L[k][j] * a[k] for k in range(j + 1, m))) / L[j][j]
    return a, L, u                                                # Buoc 4


def bptt(Phi, y, w=None, ten=None):
    """Muc 1: (a, M, d, (L, u), g, sigma)."""
    Phi = np.asarray(Phi, dtype=float)
    y = np.asarray(y, dtype=float)
    if Phi.ndim != 2 or not all(Phi.shape):
        raise ValueError("Phi phai la ma tran n x m khong rong.")
    n, m = Phi.shape
    if y.shape != (n,) or n < m:
        raise ValueError("y phai co n phan tu va can it nhat m diem cho m tham so.")
    if not np.all(np.isfinite(Phi)) or not np.all(np.isfinite(y)):
        raise ValueError("Phi va y phai chi chua so huu han.")
    if w is None:
        Phi_w_t = Phi.T                         # Khong tao ma tran trong so khi w_i = 1
    else:
        w = np.asarray(w, dtype=float)
        if w.shape != (n,) or not np.all(np.isfinite(w)) or np.any(w < 0):
            raise ValueError("w phai gom n trong so huu han, khong am.")
        Phi_w_t = (Phi * w[:, None]).T           # Chi nhan trong so mot lan
    M = Phi_w_t @ Phi                            # Buoc 2 - He chuan
    d = Phi_w_t @ y
    a, L, u = cholesky(M.tolist(), d.tolist(), ten)               # Buoc 3 - Giai (muc 2)
    g = Phi @ np.array(a)                                         # Buoc 4 - Sai so
    return np.array(a), M, d, (L, u), g, float(np.sqrt(np.mean((g - y) ** 2)))


def tuyen_tinh_hoa(Phi1, Y, s, ten=None):
    """Muc 3: Phi1 = [1, phi_1..phi_m]; Y = y - d (cung dau s). Tra ve (c, M, d, (L, u), z, g_Y, sigma, sigma_z)."""
    z = np.log(s * np.asarray(Y))                                 # Buoc 2 - Doi bien
    c, M, d, Lu, gz, sz = bptt(Phi1, z, ten=ten)                  # Buoc 3
    gY = s * np.exp(Phi1 @ c)                                     # Buoc 5 - Sai so tren y goc
    return c, M, d, Lu, z, gY, float(np.sqrt(np.mean((gY - Y) ** 2))), sz


def gauss_newton(Phi1, Y, s, eps=1e-10, N=100):
    """Muc 4: (c, cac lan lap [(j, c, sigma)], hoi_tu)."""
    Y = np.asarray(Y, dtype=float)
    c = bptt(Phi1, np.log(s * Y), Y ** 2)[0]                      # Buoc 1 - Khoi tao, w = y^2
    lan = [(0, c, float(np.sqrt(np.mean((s * np.exp(Phi1 @ c) - Y) ** 2))))]
    for j in range(N):                                            # Buoc 2
        g = s * np.exp(Phi1 @ c)                                  # 2.1
        z = np.log(s * g) + (Y - g) / g                           # 2.2
        c_moi = bptt(Phi1, z, g ** 2)[0]                          # 2.3
        lan.append((j + 1, c_moi, float(np.sqrt(np.mean((s * np.exp(Phi1 @ c_moi) - Y) ** 2)))))
        if np.max(np.abs(c_moi - c)) < eps * (1 + np.max(np.abs(c_moi))):   # 2.4 - Dung
            return c_moi, lan, True
        c = c_moi
    return c, lan, False                                          # Buoc 3 - Khong hoi tu


# ===== GIAI =====

def mu_x(t):
    """So mu k neu co so t = x^k (1, x, x^k, 1/x, 1/x^k), nguoc lai None."""
    t = t.replace(" ", "").replace("**", "^")
    if t == "1":
        return 0
    m = re.fullmatch(r"(1/)?x(\^\(?(\d+)\)?)?", t)
    if not m:
        return None
    k = int(m.group(3)) if m.group(3) else 1
    return -k if m.group(1) else k


def ten_mu(k):
    return "1" if k == 0 else "x" if k == 1 else f"x^{k}" if k > 1 else "1/x" if k == -1 else f"1/x^{-k}"


def boc(t):
    """Dat ngoac ten co so phuc tap: 'x + 1' -> '(x + 1)'; 'x^2', 'cos(x)' giu nguyen."""
    return t if re.fullmatch(r"[\w.^]+|\w+\(.*\)", t) else f"({t})"


def ten_tich(t1, t2):
    """Ten cot phi_j * phi_k: x * x -> x^2, x * 1/x -> 1, cos(x) * cos(x) -> cos(x)^2."""
    k1, k2 = mu_x(t1), mu_x(t2)
    if k1 is not None and k2 is not None:
        return ten_mu(k1 + k2)
    if t1 == "1":
        return t2
    if t2 == "1":
        return t1
    return f"{boc(t1)}^2" if t1 == t2 else f"{boc(t1)} {boc(t2)}"


def ten_ve(t, w):
    """Ten cot phi_j * w (w = y hoac z): x y, y/x, y cos(x)."""
    k = mu_x(t)
    if k is None:
        return f"{w} {boc(t)}"
    return w if k == 0 else f"{ten_mu(k)} {w}" if k > 0 else f"{w}/{ten_mu(-k)}"


def to_hop_so(he, ten):
    """sum he_j * phi_j dang so: 1.998874x - 3.004924/x, 2.000101x^2 - 2.999001 cos(x) + 1.004497."""
    s = ""
    for c, t in zip(he, ten):
        if abs(c) < 1e-12:
            continue
        m = fmt(abs(c))
        if t == "1":
            o = m
        elif t.startswith("1/"):
            o = m + t[1:]
        elif mu_x(t) is not None:
            o = m + ("*" if "e" in m else "") + t
        else:
            o = m + " " + boc(t)
        s += (" - " if c < 0 else " + ") + o if s else ("-" if c < 0 else "") + o
    return s or "0"


def to_hop_chu(an, ten):
    """sum an_j * phi_j dang chu: a_1 x + a_2 (1/x), ln a + b_1 x + b_2 x^2."""
    return " + ".join(a if t == "1" else f"{a} {boc(t)}" for a, t in zip(an, ten))


def in_ngang(hang, le="  ", rong_max=110):
    """In bang ngang: hang = [(ten, [o, ...]), ...]; qua rong -> ngat thanh nhieu khoi cot."""
    S = [(ten, [v if isinstance(v, str) else fmt(v) for v in o]) for ten, o in hang]
    w0 = max(len(t) for t, _ in S) + 1
    so = len(S[0][1])
    rong = [max(len(o[j]) for _, o in S) + 2 for j in range(so)]
    dau = 0
    while dau < so:
        cuoi, tong = dau, w0
        while cuoi < so and (cuoi == dau or tong + rong[cuoi] <= rong_max):
            tong += rong[cuoi]
            cuoi += 1
        for ten, o in S:
            print(le + f"{ten:<{w0}}" + "".join(f"{o[j]:>{rong[j]}}" for j in range(dau, cuoi)))
        dau = cuoi


def in_he_chuan(Phi, w, ten, an, ten_w, du_lieu=()):
    """In he chuan dang phuong trinh (dS/d an_j = 0), bang cac cot can dung (2 hang dau, 2 hang cuoi, hang tong), M | d."""
    n, m = Phi.shape
    cot = []                                       # (nhan, vector) cac cot khac nhau, khong ke cot hang 1

    def nhan(nh, v):
        if np.allclose(v, 1.0, rtol=1e-12, atol=1e-12):
            return None                            # sum 1 = n
        for nh2, v2 in cot:
            if np.allclose(v, v2, rtol=1e-12, atol=1e-12 * max(1.0, np.max(np.abs(v2)))):
                return nh2
        cot.append((nh, v))
        return nh

    pt = []
    for j in range(m):
        ve_trai = []
        for k in range(m):
            nh = nhan(ten_tich(ten[j], ten[k]), Phi[:, j] * Phi[:, k])
            ve_trai.append(f"{n} {an[k]}" if nh is None else f"{an[k]} sum {nh}")
        nh = nhan(ten_ve(ten[j], ten_w), Phi[:, j] * w)
        pt.append(" + ".join(ve_trai) + f" = {n if nh is None else 'sum ' + nh}")
    for j, dong in enumerate(pt):
        print(("  { " if j == 0 else "    ") + dong)
    if cot:
        cap = sorted(((j, k) for j in range(m) for k in range(j, m)), key=lambda p: "1" not in (ten[p[0]], ten[p[1]]))
        thu_tu = list(du_lieu) + [Phi[:, j] * Phi[:, k] for j, k in cap] + [Phi[:, j] * w for j in range(m)]   # nhu PDF
        cot.sort(key=lambda c: next(i for i, v in enumerate(thu_tu)
                                    if np.allclose(c[1], v, rtol=1e-12, atol=1e-12 * max(1.0, np.max(np.abs(v))))))
        print(f"Cac tong can dung (i = 1..{n}):")
        chon = range(n) if n <= 4 else [0, 1, None, n - 2, n - 1]
        in_ngang([("i", [nh for nh, _ in cot])]
                 + [("..." if i is None else str(i + 1), ["..." if i is None else v[i] for _, v in cot]) for i in chon]
                 + [("sum", [float(np.sum(v)) for _, v in cot])])
    M, d = Phi.T @ Phi, Phi.T @ w
    print("Thay cac tong duoc he M a = d (ma tran he so M, ve phai d):")
    in_bang([""] + an + ["| d"], [[f"pt {j + 1}"] + list(M[j]) + [d[j]] for j in range(m)])


def in_cholesky(L, u, a, an):
    m = len(u)
    print("Giai he bang Cholesky M = L L^T:")
    print("  L_jj = sqrt(M_jj - sum_(k<j) L_jk^2),  L_ij = (M_ij - sum_(k<j) L_ik L_jk)/L_jj (i > j)")
    in_bang(["L"] + [str(k + 1) for k in range(m)],
            [[str(j + 1)] + [L[j][k] if k <= j else None for k in range(m)] for j in range(m)])
    print(f"  L u = d (the xuoi)   => u = {vec(u)}")
    print(f"  L^T ({', '.join(an)}) = u (the nguoc) => ({', '.join(an)}) = {vec(a)}")


def giai(x, y, dang, co_so, d, hieu_chinh, Sx=0.0, Sy=0.0):
    n = len(x)
    x_tt = "x" if not Sx else f"(x{cong(Sx)})"            # x sau tinh tien (dang 3)
    ln_x = f"ln{x_tt}" if Sx else "ln(x)"
    xv, yv = np.array(x), np.array(y)
    ten = [t for t, _ in co_so]
    print(f"\nBinh phuong toi thieu: n = {n} diem, ", end="")
    if dang == 1:
        print("g(x) = " + " + ".join(f"a_{j + 1}*({t})" for j, t in enumerate(ten)))
    elif dang == 2:
        print(f"g(x) = a e^(" + " + ".join(f"b_{j + 1}*({t})" for j, t in enumerate(ten)) + ")"
              + cong(d))
    else:
        print(f"g(x) = a {x_tt}^b" + cong(d))

    print("\nTINH TOAN:")
    kq = {}
    if dang == 1:
        an = [f"a_{j + 1}" for j in range(len(ten))]
        Phi = np.column_stack([f(xv) for _, f in co_so])
        print(f"S = sum_(i=1..{n}) (g(x_i) - y_i)^2 -> min;  "
              + (" = ".join(f"dS/d{t}" for t in an) if len(an) <= 3 else f"dS/d{an[0]} = ... = dS/d{an[-1]}")
              + " = 0 cho he chuan:")
        in_he_chuan(Phi, yv, ten, an, "y", [xv, yv])
        a, M, b, (L, u), g, sigma = bptt(Phi, yv, ten=ten)
        in_cholesky(L, u, a, an)
        S = float(np.sum((g - yv) ** 2))
        print(f"sigma = sqrt(1/{n} * sum (g(x_i) - y_i)^2) = sqrt({fmt(S)}/{n}) = {fmt(sigma)}")
        kq.update(a=a, sigma=sigma, g=g, M=M, b=b, L=L)
        ket = [f"  a = {vec(a)}", f"  Ket luan: y ~ {to_hop_so(a, ten)},  sigma = {fmt(sigma)}"]
    else:
        Y = yv - d
        s = 1.0 if Y[0] > 0 else -1.0
        cs = [("1", lambda t: np.ones_like(t))] + (co_so if dang == 2 else [(ln_x, lambda t: np.log(t + Sx))])
        Phi1 = np.column_stack([f(xv) for _, f in cs])
        ten1 = [t for t, _ in cs]
        ln_a = "ln a" if s > 0 else "ln(-a)"
        an = [ln_a] + ([f"b_{j}" for j in range(1, len(ten1))] if dang == 2 else ["b"])
        y_tt = f"y_i{cong(-d)}"
        z_tt = y_tt if s > 0 else f"-({y_tt})" if d else "-y_i"
        print(f"Tuyen tinh hoa (muc 3): moi {y_tt} {'>' if s > 0 else '<'} 0 nen s = {s:.0f}. Dat z_i = ln({z_tt}):")
        ten_i = [re.sub(r"\bx\b", "x_i", t) for t in ten1]
        print(f"S = sum_(i=1..{n}) ({to_hop_chu(an, ten_i)} - z_i)^2 -> min;  dao ham rieng = 0 cho he chuan:")
        z = np.log(s * Y)
        in_he_chuan(Phi1, z, ten1, an, "z", [xv, yv, z])
        c, M, b, (L, u), z, gY, sigma, sz = tuyen_tinh_hoa(Phi1, Y, s, ten1)
        in_cholesky(L, u, c, an)
        a = s * math.exp(c[0])
        S = float(np.sum((gY - Y) ** 2))
        print(f"a = {'' if s > 0 else '-'}e^({ln_a}) = {fmt(a)}")
        print(f"sigma (tren y goc) = sqrt(1/{n} * sum (g(x_i) - y_i)^2) = sqrt({fmt(S)}/{n}) = {fmt(sigma)};"
              f"  sigma_z (tren z = ln) = {fmt(sz)}")
        kq.update(c=c, a=a, sigma=sigma, M=M, b=b, L=L, Sy=Sy, Sx=Sx)
        tot = (c, a, sigma)
        if hieu_chinh:
            c2, lan, ok = gauss_newton(Phi1, Y, s)
            print("\nHieu chinh Gauss-Newton (muc 4), dung khi max|c^(j+1) - c^(j)| < 1e-10 (1 + max|c|):")
            print(f"  Y_i = {y_tt}, g_i = s e^(Phi c), z_i = ln(s g_i) + (Y_i - g_i)/g_i, w_i = g_i^2,"
                  "  M = Phi^t W Phi, d = Phi^t W z;  c^(0): w_i = Y_i^2")
            Ln = len(lan) - 1
            chon = [j for j in range(Ln + 1) if j <= 2 or j >= Ln - 1]
            hang = []
            for j in chon:
                if j == Ln - 1 and Ln > 4:
                    hang.append(["..."] + [""] * (len(ten1) + 1))
                hang.append([str(lan[j][0])] + list(lan[j][1]) + [lan[j][2]])
            in_bang(["j"] + an + ["sigma"], hang)
            if ok:
                a2 = s * math.exp(c2[0])
                s2 = lan[-1][2]
                print(f"  => hoi tu sau {Ln} lan: c = {vec(c2)},  a = {fmt(a2)},  sigma = {fmt(s2)}")
                kq.update(c_gn=c2, a_gn=a2, sigma_gn=s2, lan=lan)
                if s2 < sigma:
                    tot = (c2, a2, s2)
            else:
                print(f"  => KHONG HOI TU sau {Ln} lan lap -> giu ket qua tuyen tinh hoa")
        cb, ab, sb = tot
        b_str = lambda v: vec(v[1:]) if dang == 2 else fmt(v[1])
        g_str = (f"{fmt(ab)} e^({to_hop_so(cb[1:], ten1[1:])})" if dang == 2 else f"{fmt(ab)} {x_tt}^{fmt(cb[1])}") + cong(d)
        tt = [f"S_{t} = {fmt(v)}" for t, v in (("y", Sy), ("x", Sx)) if v]
        ket = ([f"  Tinh tien: {', '.join(tt)}"] if tt else []) + [f"  Tuyen tinh hoa: a = {fmt(a)}, b = {b_str(c)}, sigma = {fmt(sigma)}"]
        if "c_gn" in kq:
            ket.append(f"  Gauss-Newton  : a = {fmt(kq['a_gn'])}, b = {b_str(kq['c_gn'])}, sigma = {fmt(kq['sigma_gn'])}")
        ket.append(f"  Ket luan{' (sigma nho hon)' if 'c_gn' in kq else ''}: y ~ {g_str},  sigma = {fmt(sb)}")

    print("\nKET QUA:")
    for dong in ket:
        print(dong)

    print("\nKIEM TRA:")
    if dang == 1:
        a_np = np.linalg.lstsq(Phi, yv, rcond=None)[0]
        kiem("a vs numpy.linalg.lstsq, tuong doi", np.max(np.abs(a - a_np)) / max(1.0, np.max(np.abs(a_np))))
        kiem("phan du truc giao co so: max |Phi^t (y - g)|", np.max(np.abs(Phi.T @ (yv - g))))
    else:
        c_np = np.linalg.lstsq(Phi1, np.log(s * (yv - d)), rcond=None)[0]
        kiem("tuyen tinh hoa: c vs numpy.linalg.lstsq, tuong doi",
             np.max(np.abs(kq["c"] - c_np)) / max(1.0, np.max(np.abs(c_np))))
        if "c_gn" in kq:
            gY = s * np.exp(Phi1 @ kq["c_gn"])
            J = Phi1 * gY[:, None]                                # dao ham g theo c
            kiem("Gauss-Newton: gradient max |J^t (Y - g)| (phai ~ 0)", np.max(np.abs(J.T @ (yv - d - gY))))
            try:
                from scipy.optimize import curve_fit
                f = lambda xx, *cc: s * np.exp(np.column_stack([fn(np.asarray(xx)) for _, fn in cs]) @ np.array(cc))
                c_sp = curve_fit(f, xv, yv - d, p0=kq["lan"][0][1])[0]   # xuat phat khac (w = y^2)
                kiem("Gauss-Newton vs scipy.optimize.curve_fit, tuong doi",
                     np.max(np.abs(kq["c_gn"] - c_sp)) / max(1.0, np.max(np.abs(c_sp))))
            except ImportError:
                pass
    kiem("Cholesky: L vs numpy.linalg.cholesky(M)", np.max(np.abs(np.array(kq["L"]) - np.linalg.cholesky(kq["M"]))))
    return kq


# ===== CHUONG TRINH CHINH =====

def main():
    sys.stdout.reconfigure(errors="backslashreplace")   # in du lieu goc co ky tu la khong bi crash
    tra_loi, khoi = None, None
    gn = "--gn" in sys.argv[1:]                       # hieu chinh Gauss-Newton (muc 4): an, chi bat bang --gn
    doi_so = [a for a in sys.argv[1:] if a != "--gn"]
    if doi_so:
        p = doi_so[0]
        try:
            if la_file_bang(p):
                khoi = tim_khoi(doc_luoi(p))
            else:
                with open(p, encoding="utf-8-sig") as f:
                    tra_loi = [d for d in f.read().splitlines() if d.strip()]
                if not tra_loi:
                    raise ValueError(f"file '{p}' rong.")
        except OSError:
            print(f"Loi: khong mo duoc file '{p}'.")
            return
        except ValueError as e:
            print(f"Loi: {e}")
            return

    thieu = []        # file thieu dong -> dung VD, bao trong XU LY DU LIEU

    def nhap(prompt, mac_dinh):
        if tra_loi is not None:
            if tra_loi:
                return tra_loi.pop(0)
            thieu.append(f"file thieu dong cho '{prompt}' -> dung VD [{mac_dinh}]")
            return mac_dinh
        try:
            s = input(f"{prompt} (VD [{mac_dinh}]): ").strip()
        except EOFError:
            s = ""
        return s or mac_dinh

    bao = []          # Buoc 0: chi in khi du lieu ban / loi
    goc = {}
    loi = False
    try:
        if khoi is not None and len(khoi) > 1:
            print("Cac bo du lieu trong file:")
            for r, (ten, ox, _, _) in enumerate(khoi, 1):
                print(f"  {r}. {ten}: {len(ox)} dong")
            goc["bo du lieu"] = nhap("Chon bo du lieu", "1")
            r = doc_day_so(goc["bo du lieu"], "bo du lieu", bao)
            if len(r) != 1 or r[0] != int(r[0]) or not 1 <= r[0] <= len(khoi):
                raise ValueError(f"bo du lieu phai la 1 so nguyen trong 1..{len(khoi)}.")
            khoi = [khoi[int(r[0]) - 1]]
        if tra_loi is None:
            print("Dang ham:")
            print("  1. y = a_1 phi_1(x) + ... + a_m phi_m(x)")
            print("  2. y = a e^(b_1 phi_1(x) + ... + b_m phi_m(x)) + d")
            print("  3. y = a x^b + d")
        goc["dang ham"] = nhap("Chon dang ham", "1")
        dg = doc_day_so(goc["dang ham"], "dang ham", bao)
        if len(dg) != 1 or dg[0] not in (1, 2, 3):
            raise ValueError("dang ham phai la 1, 2 hoac 3.")
        dang = int(dg[0])
        if khoi is None:
            goc["x"] = nhap("Cac x_i", "1 1.1 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9 2")
            goc["y"] = nhap("Cac y_i", "-0.641 -0.498 -0.34 -0.165 0.028 0.241 0.477 0.737 1.025 1.343 1.695")
            ox, oy, vi_tri = bo_nhan(tach_o(goc["x"])), bo_nhan(tach_o(goc["y"])), "o thu"
        else:
            ten_k, ox, oy, vi_tri = khoi[0]
            goc[f"x (file, {ten_k})"], goc["y (file)"] = "; ".join(ox), "; ".join(oy)
        x, y = lam_sach(ox, oy, vi_tri, bao)
        co_so = []
        if dang in (1, 2):
            goc["co so"] = nhap("Cac ham co so phi_j (cach nhau ';')", "x; 1" if dang == 1 else "x")
            co_so = doc_co_so(goc["co so"])
        d, hieu_chinh, Sx, Sy = 0.0, False, 0.0, 0.0
        if dang in (2, 3):
            goc["d"] = nhap("Hang so cong them d", "0" if khoi is not None or tra_loi is not None else "-2")
            ds = doc_day_so(goc["d"], "d", bao)
            if len(ds) != 1:
                raise ValueError("d phai la 1 so.")
            d = ds[0]
            hieu_chinh = gn
        # loai diem lam co so khong xac dinh (dang 3: x <= 0 xu ly theo xu_ly_dau)
        if dang == 3 and x:
            _, giu, Sx = xu_ly_dau(x, 1.0)
            if not giu.all():
                bo = [f"x = {x[i]:.10g}" for i in range(len(x)) if not giu[i]]
                bao.append(f"{len(bo)}/{len(x)} diem co x <= 0 (<= 10%) -> loai: {', '.join(bo)}")
                x, y = [x[i] for i in range(len(x)) if giu[i]], [y[i] for i in range(len(y)) if giu[i]]
            if Sx:
                bao.append(f"nhieu diem x <= 0 (> 10%) -> tinh tien x + S_x: S_x = floor(|min x|) + 1 = {fmt(Sx)}")
        if dang != 3:
            _, giu = gia_tri_co_so(co_so, x, bao)
            x, y = [x[i] for i in giu], [y[i] for i in giu]
        if dang in (2, 3) and x:
            ten_y = "(y - d)" if d else "y"
            s_y, giu, Sy = xu_ly_dau([v - d for v in y])
            dau_sai = "<= 0" if s_y > 0 else ">= 0"
            if not giu.all():
                bo = [f"y = {y[i]:.10g}" for i in range(len(y)) if not giu[i]]
                bao.append(f"{len(bo)}/{len(y)} diem co {ten_y} {dau_sai} (<= 10%, khong lay ln duoc) -> loai: "
                           + ", ".join(bo))
                x, y = [x[i] for i in range(len(x)) if giu[i]], [y[i] for i in range(len(y)) if giu[i]]
            if Sy:
                cach = "floor(|min|) + 1" if Sy > 0 else "-(floor(max) + 1)"
                bao.append(f"nhieu diem {ten_y} {dau_sai} (> 10%) -> tinh tien {ten_y} + S_y: S_y = {cach} = {fmt(Sy)}")
                d -= Sy
            if dang == 2:
                for t, f in co_so:
                    v = f(np.array(x, dtype=float))
                    if np.ptp(v) < 1e-12 * max(1.0, np.max(np.abs(v))):
                        raise ValueError(f"co so {t!r} la hang tren bo du lieu -> trung vai tro voi a.")
        so_tham_so = len(co_so) + (dang > 1) if dang != 3 else 2
        if len(x) < so_tham_so:
            raise ValueError(f"can it nhat {so_tham_so} diem cho {so_tham_so} tham so, con {len(x)}.")
    except ValueError as e:
        bao.append(f"Loi: {e}")
        loi = True
    bao += thieu

    if bao:
        print("\nXU LY DU LIEU")
        print("-" * 78)
        for ten, s in goc.items():
            print(f"  {ten} (goc): {ngan(repr(s))}")
        for dong in bao:
            print("  " + dong)
        if loi:
            return
        print(f"  Du lieu sach ({len(x)} diem):")
        print(f"    x = {ngan(vec(x, '.10g'))}")
        print(f"    y = {ngan(vec(y, '.10g'))}")

    try:
        giai(x, y, dang, co_so, d, hieu_chinh, Sx, Sy)
    except ValueError as e:
        print(f"\nLoi: {e}")


if __name__ == "__main__":
    main()
