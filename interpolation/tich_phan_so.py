"""TICH PHAN SO — Cau 27-30; docs/thuat_toan/tich_phan_so.md.

python interpolation/tich_phan_so.py --cau 27
python interpolation/tich_phan_so.py data/tich_phan_cau19.csv --cau 28 --den 40
python interpolation/tich_phan_so.py --ham 'exp(-x*x)' --a 0 --b 2 --eps 1e-5
python interpolation/tich_phan_so.py --cau 30 --n 6
Chi can numpy. Newton-Cotes dong: I ~ h*sum A_j*y_j, sum A_j=n.
"""

import argparse
import ast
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


def tao_ham(text):
    """Bieu thuc so hoc theo x; chi cac ham math duoc phep, khong thuoc tinh/subscript."""
    functions = {n: getattr(math, n) for n in ("sin", "cos", "tan", "exp", "log", "sqrt", "atan")}
    functions.update(ln=math.log, abs=abs)
    tree = ast.parse(text.replace("^", "**"), mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name, ast.Load, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError("bieu thuc chi duoc chua phep tinh va ham so cho phep.")
        if isinstance(node, ast.Name) and node.id not in {"x", "pi", "e", *functions}:
            raise ValueError(f"ten khong hop le: {node.id}")
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name) or node.func.id not in functions):
            raise ValueError("ham khong hop le.")
    code = compile(tree, "<ham>", "eval")
    return lambda x: eval(code, {"__builtins__": {}}, dict(functions, x=x, pi=math.pi, e=math.e))


def _f(f, x):
    value = float(f(x))
    if not math.isfinite(value):
        raise ValueError(f"f({x:.10g}) khong huu han.")
    return value


def _kiem_tra(a, b, n, phuong_phap):
    if not all(map(math.isfinite, (a, b))) or a >= b:
        raise ValueError("can a < b huu han.")
    if not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("n phai la so nguyen duong.")
    if phuong_phap not in ("diem_giua", "hinh_thang", "simpson"):
        raise ValueError("phuong phap khong hop le.")
    if phuong_phap == "simpson" and n % 2:
        raise ValueError("Simpson 1/3 can n chan.")


# ===== THUAT TOAN =====

def tich_phan_ham(f, a, b, n, phuong_phap="simpson"):
    """Muc 1: cong thuc ghep tren n khoang, khong lap ma tran luoi."""
    _kiem_tra(a, b, n, phuong_phap)
    h = (b - a) / n
    if phuong_phap == "diem_giua":
        return h * math.fsum(_f(f, a + (i + .5) * h) for i in range(n))
    if phuong_phap == "hinh_thang":
        return h * ((_f(f,a)+_f(f,b))/2 + math.fsum(_f(f,a+i*h) for i in range(1,n)))
    return h/3 * math.fsum((1 if i in (0, n) else 4 if i % 2 else 2) * _f(f, a+i*h)
                           for i in range(n+1))


def tich_phan_sai_so(f, a, b, eps, phuong_phap="simpson", M=None, N=22, verbose=True):
    """Muc 2: M chan dao ham -> can ly thuyet; M=None -> UOC LUONG Richardson."""
    if not math.isfinite(eps) or eps <= 0 or type(N) is not int or N < 1:
        raise ValueError("eps phai duong, N phai nguyen duong.")
    _kiem_tra(a, b, 2, phuong_phap)
    order = 4 if phuong_phap == "simpson" else 2
    constant = {"diem_giua": 24, "hinh_thang": 12, "simpson": 180}[phuong_phap]
    rows = []
    if M is not None:
        if not math.isfinite(M) or M < 0:
            raise ValueError("M phai huu han, khong am.")
        # Buoc 1 — n tu (b-a)*M*h^order/constant <= eps.
        n = max(1, math.ceil(((b-a)**(order+1) * M / (constant*eps)) ** (1/order)))
        if phuong_phap == "simpson":
            n = max(2, n + n % 2)
        value = tich_phan_ham(f, a, b, n, phuong_phap)
        error = (b-a) * M * ((b-a)/n)**order / constant
        rows.append((1, n, value, error))
        converged, certified = error <= eps*(1+1e-12), True
    else:
        # Buoc 2 — Gap doi luoi, chi ket luan uoc luong, khong goi la chan chac chan.
        n = 2 if phuong_phap == "simpson" else 1
        value = tich_phan_ham(f, a, b, n, phuong_phap)
        converged, certified = False, False
        for step in range(1, N+1):
            new_value = tich_phan_ham(f, a, b, 2*n, phuong_phap)
            error = abs(new_value-value) / (2**order-1)
            n, value = 2*n, new_value
            rows.append((step, n, value, error))
            if error <= eps:
                converged = True
                break
    result = dict(gia_tri=value, sai_so=error, n=n, hoi_tu=converged, chan_ly_thuyet=certified,
                  cac_luot=rows, bac=order)
    if verbose:
        print(f"CONG THUC: {phuong_phap}, bac {order}; " + ("E <= (b-a) M h^p / C" if certified else "E_uoc_luong = |I_2n-I_n|/(2^p-1)"))
        print("TINH TOAN: lan | n | I | E")
        for j, row in enumerate(rows):
            if len(rows) <= 4 or j < 2 or j >= len(rows)-2:
                step, nn, val, er = row
                print(f"{step} | {nn} | {fmt(val)} | {fmt(er,nho=0)}")
            elif j == 2:
                print("...")
        print(f"KET QUA: I = {fmt(value)}, E {'<=' if certified else '~'} {fmt(error,nho=0)}")
        print("KIEM TRA: " + ("dat tieu chuan dung" if converged else f"KHONG HOI TU sau {N} lan"))
    return result


@lru_cache(maxsize=32)
def he_so_newton_cotes(n):
    """Muc 3: tich phan Lagrange tren [0,n], tinh huu ty chinh xac."""
    if type(n) is not int or not 1 <= n <= 20:
        raise ValueError("bac Newton-Cotes n phai nguyen trong 1..20.")
    weights = []
    for j in range(n+1):
        poly = [Fraction(1)]
        for k in range(n+1):
            if k == j:
                continue
            next_poly = [Fraction(0)] * (len(poly)+1)
            for l, c in enumerate(poly):
                next_poly[l] -= c * k / (j-k)
                next_poly[l+1] += c / (j-k)
            poly = next_poly
        weights.append(sum((c * Fraction(n**(l+1),l+1) for l,c in enumerate(poly)), Fraction(0)))
    return tuple(weights)


def _bang(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.shape != x.shape or len(x) < 2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("can hai vector x,y huu han, cung kich thuoc, it nhat 2 moc.")
    if np.any(np.diff(x) <= 0):
        raise ValueError("x phai tang nghiem ngat.")
    return x, y


def tich_phan_bang(x, y, phuong_phap="simpson", n_nc=4, verbose=True):
    """Muc 4: dung moc co san; tra dict, block[k]=(L,R,bac,I_k)."""
    x, y = _bang(x, y)
    count = len(x)-1
    h = (x[-1]-x[0])/count
    equally = np.all(np.abs(np.diff(x)-h) <= 1e-6*h)
    blocks = []
    if phuong_phap == "hinh_thang":
        blocks = [(i,i+1,1,float((x[i+1]-x[i])*(y[i]+y[i+1])/2)) for i in range(count)]
    else:
        if not equally:
            raise ValueError("diem giua, Simpson va Newton-Cotes can moc cach deu.")
        if phuong_phap in ("diem_giua", "simpson") and count % 2:
            raise ValueError("can so khoang chan, khong tu thay doan cuoi bang phuong phap khac.")
        if phuong_phap == "diem_giua":
            blocks = [(i,i+2,1,float(2*h*y[i+1])) for i in range(0,count,2)]
        elif phuong_phap == "simpson":
            blocks = [(i,i+2,2,float(h/3*(y[i]+4*y[i+1]+y[i+2]))) for i in range(0,count,2)]
        elif phuong_phap == "newton_cotes":
            he_so_newton_cotes(n_nc)
            for i in range(0, count, n_nc):
                degree = min(n_nc, count-i)
                weights = np.array(he_so_newton_cotes(degree), dtype=float)
                blocks.append((i,i+degree,degree,float(h*weights@y[i:i+degree+1])))
        else:
            raise ValueError("phuong phap khong hop le.")
    result = dict(gia_tri=math.fsum(r[3] for r in blocks), khoi=blocks,
                  hon_hop=any(r[2] != n_nc for r in blocks) if phuong_phap=="newton_cotes" else False)
    if verbose:
        print(f"CONG THUC: {phuong_phap}; I = sum I_k")
        print("TINH TOAN: L | R | bac | I_k")
        for left,right,degree,value in blocks:
            print(f"{left} | {right} | {degree} | {fmt(value)}")
        print(f"KET QUA: I = {fmt(result['gia_tri'])}")
        if result["hon_hop"]:
            print("  Doan cuoi dung Newton-Cotes bac thap hon (da ghi trong bang).")
        print("KIEM TRA: bang du lieu khong cho can dao ham; khong co chan sai so chac chan.")
    return result


def sai_so_bang(x, y, phuong_phap, n_nc=4):
    """Richardson chi khi hai luoi cung quy tac, cung mien, khong co khoi du."""
    x, y = _bang(x, y)
    intervals = len(x)-1
    divisor = 2 if phuong_phap=="hinh_thang" else 2*n_nc if phuong_phap=="newton_cotes" else 4
    if intervals % divisor:
        return None
    order = n_nc+2 if n_nc%2==0 else n_nc+1
    order = order if phuong_phap=="newton_cotes" else 4 if phuong_phap=="simpson" else 2
    fine = tich_phan_bang(x,y,phuong_phap,n_nc,verbose=False)["gia_tri"]
    coarse = tich_phan_bang(x[::2],y[::2],phuong_phap,n_nc,verbose=False)["gia_tri"]
    return abs(fine-coarse)/(2**order-1)


def bai_27():
    # Can dao ham ly thuyet, khong lay max tren luoi roi goi la can chac chan.
    u, v = math.log(4), math.log(math.log(4))
    v1 = 1/(2*u)
    v2 = -(1/u+1/u**2)/4
    v3 = (2/u+3/u**2+2/u**3)/8
    v4 = -(6/u+11/u**2+12/u**3+6/u**4)/16
    m2 = 2*v1**2/v**3-v2/v**2
    m4 = 24*v1**4/v**5-36*v1*v1*v2/v**4+(6*v2*v2+8*v1*v3)/v**3-v4/v**2
    return {
        "a": (lambda x: math.exp(-x*x), 0., 2., 1e-5, 2., 12.),
        "b": (lambda x: 1/(1+x*x), 1., 3., 1e-6, 2., 30.),
        "c": (lambda x: 1/math.log(math.log(2*x)), 2., 5., 1e-7, m2*(1+1e-12), m4*(1+1e-12)),
        "d": (lambda x: 1/math.sqrt(x*x+3*x+1), 1., 3., 0.5e-5, 2., 40.),
    }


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
    parser = argparse.ArgumentParser(description="Cau 27-30: tich phan so")
    parser.add_argument("file", nargs="?")
    parser.add_argument("--cau", type=int, choices=(27,28,29,30), default=27)
    parser.add_argument("--y", choices=tuple("abcd")+("all",), default="all")
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--den", type=int, default=40, help="chi so cuoi (danh so tu 0)")
    parser.add_argument("--bien-doi", action="store_true", help="Cau 28b: x*f(x)+sqrt(x)")
    parser.add_argument("--ham")
    parser.add_argument("--a", type=float, default=0.)
    parser.add_argument("--b", type=float, default=2.)
    parser.add_argument("--eps", type=float, default=1e-5)
    parser.add_argument("--M2", type=float)
    parser.add_argument("--M4", type=float)
    parser.add_argument("--N", type=int, default=22)
    args=parser.parse_args()
    try:
        if args.cau==30:
            weights=he_so_newton_cotes(args.n)
            print("CONG THUC: A_j = integral_0^n L_j(t) dt; I ~ h sum A_j y_j")
            print("TINH TOAN: " + ", ".join(map(str,weights)))
            print("KET QUA: A = ["+", ".join(fmt(float(w)) for w in weights)+"]")
            print(f"KIEM TRA: sum A_j = {sum(weights)} (can bang n={args.n})")
        elif args.file or args.cau==28:
            file=args.file or Path(__file__).resolve().parents[1]/"data/tich_phan_cau19.csv"
            x,y,notes=doc_bang(file)
            if notes:
                print("XU LY DU LIEU:\n  "+"\n  ".join(notes))
            if not 1 <= args.den < len(x):
                raise ValueError("chi so --den nam ngoai bang du lieu.")
            x,y=x[:args.den+1],y[:args.den+1]
            if args.bien_doi:
                if np.any(x<0):
                    raise ValueError("sqrt(x) can x >= 0.")
                y=x*y+np.sqrt(x)
            for method,n in [("diem_giua",4),("hinh_thang",4),("simpson",4)]+[("newton_cotes",n) for n in (4,5,6)]:
                tich_phan_bang(x,y,method,n)
                error=sai_so_bang(x,y,method,n)
                print("  E_Richardson = "+("khong du hai luoi cung quy tac" if error is None else fmt(error,nho=0)))
        elif args.ham:
            f=tao_ham(args.ham)
            for method in ("diem_giua","hinh_thang","simpson"):
                tich_phan_sai_so(f,args.a,args.b,args.eps,method,args.M4 if method=="simpson" else args.M2,args.N)
        else:
            for key,(f,a,b,eps,m2,m4) in bai_27().items():
                if args.y not in (key,"all"):
                    continue
                print(f"\nCau 27{key}: [{a:g}, {b:g}], eps={eps:g}")
                for method in ("diem_giua","hinh_thang","simpson"):
                    tich_phan_sai_so(f,a,b,eps,method,m4 if method=="simpson" else m2)
    except (ValueError,OSError,ArithmeticError,SyntaxError,TypeError) as exc:
        parser.exit(2,f"Loi: {exc}\n")


if __name__=="__main__":
    main()
