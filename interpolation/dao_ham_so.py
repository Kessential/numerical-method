"""DAO HAM SO — Cau 24, 25, 26; docs/thuat_toan/dao_ham_so.md.

Chay: python interpolation/dao_ham_so.py [file.csv|txt|xlsx] --cau 25 --p 4
      python interpolation/dao_ham_so.py --cau 24
      python interpolation/dao_ham_so.py --cau 26 --moc '0 1 2 3' --xbar 0
Chi can numpy. File bang gom hai cot x,y; .xlsx doc bang thu vien chuan.
"""

import argparse
from bisect import bisect_left
from fractions import Fraction
from functools import lru_cache
import math
from pathlib import Path

import numpy as np


# ===== CAC HAM CONG CU =====

def fmt(v, nho=1e-12):
    if v == 0 or abs(v) < nho:
        return "0"
    if abs(v) < 1e-4:
        m, e = f"{v:.6e}".split("e")
        return m.rstrip("0").rstrip(".") + "e" + e
    return f"{v:.6f}".rstrip("0").rstrip(".")


def he_so_chinh_xac(p, m):
    """Trong so huu ty tai nut m cua luoi chuan 0..p; tra ve tuple Fraction."""
    if type(p) is not int or p < 1 or type(m) is not int or not 0 <= m <= p:
        raise ValueError("can p >= 1 va chi so m trong 0..p.")
    result = []
    for i in range(p + 1):
        if i == m:
            result.append(sum((Fraction(1, m - j) for j in range(p + 1) if j != m), Fraction(0)))
        else:
            numerator = math.prod(m - j for j in range(p + 1) if j not in (i, m))
            denominator = math.prod(i - j for j in range(p + 1) if j != i)
            result.append(Fraction(numerator, denominator))
    return tuple(result)


# ===== THUAT TOAN =====

def he_so_dao_ham(x, xbar, k=1, verbose=True):
    """Muc 1: he so tu he momen chuan hoa; tra ve dict voi trong_so numpy."""
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or len(x) < 2 or not np.isfinite(x).all() or not math.isfinite(xbar):
        raise ValueError("can it nhat hai moc huu han va xbar huu han.")
    if len(np.unique(x)) != len(x):
        raise ValueError("cac moc phai phan biet.")
    if not isinstance(k, (int, np.integer)) or not 1 <= k < len(x):
        raise ValueError("cap dao ham k phai nguyen, trong 1..p.")
    # Buoc 1 — Chuan hoa de he momen khong phu thuoc don vi cua x.
    scale = float(np.max(np.abs(x - xbar)))
    if not math.isfinite(scale) or scale == 0:
        raise ValueError("thang chuan hoa khong bieu dien duoc bang so thuc.")
    z = (x - xbar) / scale
    matrix = np.vander(z, increasing=True).T
    rhs = np.zeros(len(x))
    rhs[k] = math.factorial(k)
    # Buoc 2 — He momen sum c_j z_j^q = k! * delta_(q,k).
    c = np.linalg.solve(matrix, rhs)
    weights = c / scale ** k
    residual = float(np.max(np.abs(matrix @ c - rhs)))
    # Buoc 3 — He so hang sai so dau (xap xi tru gia tri dung).
    q = len(x)
    leading = float(c @ (z ** q)) * scale ** (q - k) / math.factorial(q)
    result = dict(trong_so=weights, z=z, scale=scale, k=k, q=q, he_so_sai_so=leading,
                  phan_du=residual)
    if verbose:
        print("CONG THUC: f^(k)(xbar) ~ sum w_j y_j; sum c_j z_j^q = k! delta_(q,k)")
        print("TINH TOAN: j | x_j | z_j | w_j")
        for j, (xi, zi, wi) in enumerate(zip(x, z, weights)):
            print(f"{j} | {xi:.10g} | {fmt(zi)} | {fmt(wi)}")
        print("KET QUA: w = [" + ", ".join(fmt(w) for w in weights) + "]")
        print("KIEM TRA: max sai lech momen =", fmt(residual, nho=0))
    return result


def chon_moc(x, xbar, m):
    """Muc 2: O(log N + m), m moc gan nhat; hoa khoang cach chon ben trai."""
    if not 1 <= m <= len(x):
        raise ValueError("so moc khong hop le.")
    j = bisect_left(x, xbar)
    left, right = j - 1, j
    for _ in range(m):
        if left < 0 or (right < len(x) and x[right] - xbar < xbar - x[left]):
            right += 1
        else:
            left -= 1
    return left + 1, right


@lru_cache(maxsize=128)
def _he_so_deu(p, m, k):
    return he_so_dao_ham(np.arange(p + 1, dtype=float), float(m), k, verbose=False)["trong_so"]


def dao_ham_bang(x, y, p=4, k=1, verbose=True):
    """Muc 2: tinh tai MOI moc; tra ve (dao ham numpy, cac hang tinh)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.shape != x.shape or len(x) < 2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("x,y phai la hai vector huu han cung kich thuoc.")
    if not isinstance(p, (int, np.integer)) or not isinstance(k, (int, np.integer)) or not 1 <= k <= p < len(x):
        raise ValueError("can 1 <= k <= p va it nhat p+1 moc.")
    if np.any(np.diff(x) <= 0):
        raise ValueError("x phai tang nghiem ngat; hay lam sach du lieu truoc.")
    h = (x[-1] - x[0]) / (len(x) - 1)
    equally = np.all(np.abs(np.diff(x) - h) <= 1e-6 * h)
    values, rows = np.empty(len(x)), []
    for i, xi in enumerate(x):
        # Buoc 1 — Cua so gan nut i, dich mot phia khi cham bien.
        left, stop = chon_moc(x, xi, p + 1)
        if equally:
            # Buoc 2 — Dung lai p+1 bo he so tren luoi chuan.
            weights = _he_so_deu(int(p), i - left, int(k)) / h ** k
        else:
            weights = he_so_dao_ham(x[left:stop], xi, k, verbose=False)["trong_so"]
        values[i] = weights @ y[left:stop]
        rows.append(dict(i=i, L=left, R=stop - 1, trong_so=weights, gia_tri=values[i]))
    if verbose:
        print(f"CONG THUC: D_i = sum w_j*y_j, {p+1} diem; k={k}")
        print("TINH TOAN: i | x_i | chi so moc | D_i")
        for r in rows:
            print(f"{r['i']} | {x[r['i']]:.10g} | {r['L']}..{r['R']} | {fmt(r['gia_tri'])}")
        print("KET QUA: D = [" + ", ".join(fmt(v) for v in values) + "]")
        print("KIEM TRA: he so duoc kiem tra bang he momen; khong co dao ham dung cua bang du lieu.")
    return values, rows


def doc_bang(file, sheet=1):
    """Doc hai cot dau CSV/TXT/XLSX, lam sach va bao dong goc; khong can pandas."""
    import csv
    import re
    import xml.etree.ElementTree as ET
    import zipfile
    path = Path(file)
    notes = []
    if path.suffix.lower() == '.xlsx':
        ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        try:
            archive = zipfile.ZipFile(path)
        except zipfile.BadZipFile as exc:
            raise ValueError('file .xlsx khong phai workbook ZIP hop le.') from exc
        with archive:
            names = sorted(n for n in archive.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n))
            if not isinstance(sheet, int) or not 1 <= sheet <= len(names):
                raise ValueError('chi so sheet khong hop le.')
            strings = []
            if 'xl/sharedStrings.xml' in archive.namelist():
                strings = [''.join(si.itertext()) for si in ET.fromstring(archive.read('xl/sharedStrings.xml'))]
            rows = []
            for row in ET.fromstring(archive.read(names[sheet-1])).findall('.//s:sheetData/s:row', ns):
                pair = ['', '']
                for cell in row:
                    col = re.sub(r'\d', '', cell.get('r', ''))
                    if col not in ('A', 'B'):
                        continue
                    value = cell.findtext('s:v', default='', namespaces=ns)
                    if cell.get('t') == 's':
                        value = strings[int(value)] if value else ''
                    if cell.get('t') == 'inlineStr':
                        value = ''.join(cell.itertext())
                    pair[col == 'B'] = value
                rows.append((int(row.get('r', len(rows)+1)), pair))
    else:
        lines = path.read_text(encoding='utf-8-sig').splitlines()
        delimiter = '\t' if any('\t' in s for s in lines[:3]) else ';' if any(';' in s for s in lines[:3]) else None
        if path.suffix.lower() == '.csv' and delimiter is None:
            delimiter = ','
        rows = [(i, next(csv.reader([s], delimiter=delimiter)) if delimiter else s.split())
                for i, s in enumerate(lines, 1) if s.strip() and not s.lstrip().startswith('#')]
        if len(rows) == 2 and rows[0][1][0].lower() in ('x', 'x_i') and rows[1][1][0].lower() in ('y', 'y_i'):
            if len(rows[0][1]) != len(rows[1][1]):
                raise ValueError('hang x va hang y khac so phan tu.')
            rows = [(i+1, [x, y]) for i, (x, y) in enumerate(zip(rows[0][1][1:], rows[1][1][1:]))]
    points = {}
    for line, row in rows:
        if len(row) >= 2 and str(row[0]).strip().lower() in ('x', 'x_i') and str(row[1]).strip().lower() in ('y', 'y_i'):
            continue
        if len(row) < 2 or not any(str(v).strip() for v in row[:2]):
            continue
        values = []
        try:
            for cell in row[:2]:
                text = str(cell).strip()
                normalized = text.translate(str.maketrans({'−':'-', '–':'-', '—':'-'})).replace(',', '.')
                value = float(normalized)
                if not math.isfinite(value):
                    raise ValueError('NaN/vo cung')
                if normalized != text:
                    notes.append(f'dong {line}: chuan hoa {text!r} -> {normalized!r}')
                values.append(value)
        except (ValueError, TypeError):
            notes.append(f'dong {line}: bo cap rong/chu/NaN/vo cung {row[:2]!r}')
            continue
        x, y = values
        points.setdefault(x, []).append(y)
    if not points:
        raise ValueError('khong con cap x,y hop le.')
    clean = []
    scale = 1e-3 * max(1.0, max(abs(v) for ys in points.values() for v in ys))
    for x, ys in points.items():
        value = ys[0]
        if len(ys) > 1:
            if max(ys) - min(ys) <= scale:
                value = sum(ys) / len(ys)
                notes.append(f'moc trung x={x:.10g}: giu mot/lay trung binh {len(ys)} gia tri gan nhau')
            else:
                notes.append(f'moc trung x={x:.10g}: y chenh lon, file tra loi -> giu gia tri dau')
        clean.append((x, value))
    if any(clean[i][0] > clean[i+1][0] for i in range(len(clean)-1)):
        notes.append('sap xep lai x tang dan')
    clean.sort()
    print(f'DOC FILE: {path.name}; cot x=A, y=B; {len(clean)} moc hop le')
    return np.array([p[0] for p in clean]), np.array([p[1] for p in clean]), notes



# ===== CHUONG TRINH CHINH =====

def main():
    parser = argparse.ArgumentParser(description="Cau 24-26: dao ham nhieu diem")
    parser.add_argument("file", nargs="?")
    parser.add_argument("--cau", type=int, choices=(24, 25, 26), default=25)
    parser.add_argument("--p", type=int, choices=(3, 4, 5), default=4)
    parser.add_argument("--k", type=int, default=1)
    parser.add_argument("--moc", default="0 1 2 3")
    parser.add_argument("--xbar", type=float, default=0.0)
    args = parser.parse_args()
    try:
        if args.cau == 24:
            print("CONG THUC: f'(x_m) ~ (1/h) sum c_j y_j")
            print("TINH TOAN: p | m | c_0..c_p | C trong D-f' = C*h^p*f^(p+1)(xi)")
            for p in (3, 4, 5):
                for m in range(p + 1):
                    coefficient = -Fraction(math.prod(m - j for j in range(p + 1) if j != m), math.factorial(p + 1))
                    print(f"{p} | {m} | {list(map(str, he_so_chinh_xac(p, m)))} | {coefficient}")
            print("KET QUA: du cac cong thuc 4,5,6 diem tai moi nut trong cua so.")
            print("KIEM TRA: sum c_j (j-m)^q = delta_(q,1), q=0..p.")
        elif args.cau == 26:
            x = [float(s) for s in args.moc.replace(';', ' ').split()]
            he_so_dao_ham(x, args.xbar, args.k)
        else:
            default = Path(__file__).resolve().parents[1] / "data" / "dao_ham_cau25.csv"
            x, y, notes = doc_bang(args.file or default)
            if notes:
                print("XU LY DU LIEU:\n  " + "\n  ".join(notes))
            dao_ham_bang(x, y, args.p, args.k)
    except (ValueError, OSError, ArithmeticError, TypeError, SyntaxError) as exc:
        parser.exit(2, f"Loi: {exc}\n")


if __name__ == "__main__":
    main()
