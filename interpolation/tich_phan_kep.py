"""TICH PHAN KEP — Cau 31; docs/thuat_toan/tich_phan_kep.md.

python interpolation/tich_phan_kep.py --y all --eps 1e-6
python interpolation/tich_phan_kep.py --file data/tich_phan_kep_ban.json
Doc cau hinh JSON: ham, a,b,c,d,eps. Chi can numpy; khong import file khac.
"""

import argparse
import ast
import json
import math
from pathlib import Path

import numpy as np


# ===== CAC HAM CONG CU =====

def fmt(v, nho=1e-12):
    if v == 0 or abs(v)<nho:
        return "0"
    if abs(v)<1e-4:
        m,e=f"{v:.6e}".split("e")
        return m.rstrip("0").rstrip(".")+"e"+e
    return f"{v:.6f}".rstrip("0").rstrip(".")


def tao_ham(text):
    functions={n:getattr(np,n) for n in ("sin","cos","tan","exp","log","sqrt")}
    functions.update(ln=np.log,abs=np.abs)
    tree=ast.parse(text.replace("^","**"),mode="eval")
    allowed=(ast.Expression,ast.BinOp,ast.UnaryOp,ast.Call,ast.Name,ast.Load,ast.Constant,
             ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.USub,ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node,allowed):
            raise ValueError("bieu thuc khong hop le.")
        if isinstance(node,ast.Name) and node.id not in {"x","y","pi","e",*functions}:
            raise ValueError(f"ten khong hop le: {node.id}")
        if isinstance(node,ast.Call) and (not isinstance(node.func,ast.Name) or node.func.id not in functions):
            raise ValueError("ham khong hop le.")
    code=compile(tree,"<ham2d>","eval")
    return lambda x,y:eval(code,{"__builtins__":{}},dict(functions,x=x,y=y,pi=np.pi,e=np.e))


def _trong_so(n,method):
    if not isinstance(n,(int,np.integer)) or n<1:
        raise ValueError("nx,ny phai nguyen duong.")
    if method=="hinh_thang":
        w=np.ones(n+1)
        w[[0,-1]]=.5
        return w
    if method=="simpson" and n%2==0:
        w=np.full(n+1,2/3)
        w[1:-1:2]=4/3
        w[[0,-1]]=1/3
        return w
    raise ValueError("chon hinh_thang hoac simpson (nx,ny chan).")


# ===== THUAT TOAN =====

def tich_phan_kep(f,a,b,c,d,nx=8,ny=8,phuong_phap="simpson"):
    """Muc 1: cong thuc tich tensor; tinh tung hang, bo nho O(ny)."""
    if not all(map(math.isfinite,(a,b,c,d))) or a>=b or c>=d:
        raise ValueError("can a<b, c<d huu han.")
    wx,wy=_trong_so(nx,phuong_phap),_trong_so(ny,phuong_phap)
    hx,hy=(b-a)/nx,(d-c)/ny
    ys=np.linspace(c,d,ny+1)
    def hang(i):
        xi=a+i*hx
        try:
            with np.errstate(all="ignore"):
                values=np.broadcast_to(np.asarray(f(xi,ys),dtype=float),ys.shape)
        except (TypeError,ValueError):
            values=np.fromiter((f(xi,float(y)) for y in ys),dtype=float,count=ny+1)
        if not np.isfinite(values).all():
            raise ValueError("ham khong huu han tren luoi.")
        return float(wx[i]*(wy@values))
    return hx*hy*math.fsum(hang(i) for i in range(nx+1))


def tich_phan_thich_nghi(f,a,b,c,d,eps=1e-6,phuong_phap="simpson",N=10,verbose=True):
    """Muc 2: tinh tren hai luoi de UOC LUONG sai so, de khong nham voi chan ly thuyet."""
    if not math.isfinite(eps) or eps<=0 or type(N)is not int or N<1:
        raise ValueError("eps duong va N nguyen duong.")
    nx=ny=4
    value=tich_phan_kep(f,a,b,c,d,nx,ny,phuong_phap)
    order=4 if phuong_phap=="simpson" else 2
    rows=[]
    converged=False
    for step in range(1,N+1):
        nx*=2
        ny*=2
        new=tich_phan_kep(f,a,b,c,d,nx,ny,phuong_phap)
        error=abs(new-value)/(2**order-1)
        value=new
        rows.append((step,nx,ny,value,error))
        if error<=eps:
            converged=True
            break
    result=dict(gia_tri=value,sai_so=error,nx=nx,ny=ny,hoi_tu=converged,cac_luot=rows,bac=order)
    if verbose:
        print(f"CONG THUC: {phuong_phap} tensor; I ~ hx*hy*sum_i sum_j w_i*w_j*f_ij")
        print("TINH TOAN: lan | nx | ny | I | E_Richardson")
        for i,row in enumerate(rows):
            if len(rows)<=4 or i<2 or i>=len(rows)-2:
                step,nx,ny,value,error=row
                print(f"{step} | {nx} | {ny} | {fmt(value)} | {fmt(error,nho=0)}")
            elif i==2:
                print("...")
        print(f"KET QUA: I = {fmt(result['gia_tri'])}, E_uoc_luong ~ {fmt(result['sai_so'],nho=0)}")
        print("KIEM TRA: "+("dat nguong uoc luong" if converged else f"KHONG HOI TU sau {N} lan"))
    return result


BAI_31={
    "a": (lambda x,y:np.exp(x*x)*np.cos(x+y),0.,1.,2.,5.),
    "b": (lambda x,y:(1+x*y)/np.sqrt(x*x+y*y),0.,1.,1.,3.),
}


# ===== CHUONG TRINH CHINH =====

def main():
    parser=argparse.ArgumentParser(description="Cau 31: hinh thang va Simpson hai chieu")
    parser.add_argument("--y",choices=("a","b","all"),default="all")
    parser.add_argument("--eps",type=float,default=1e-6)
    parser.add_argument("--file")
    args=parser.parse_args()
    try:
        if args.file:
            config=json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
            problems=[("tu_nhap",(tao_ham(config["ham"]),*[float(config[k]) for k in ("a","b","c","d")]))]
            eps=float(config.get("eps",args.eps))
        else:
            problems=[(k,v) for k,v in BAI_31.items() if args.y in (k,"all")]
            eps=args.eps
        for key,(f,a,b,c,d) in problems:
            print(f"Cau 31{key}: D=[{a:g},{b:g}] x [{c:g},{d:g}]; eps_uoc_luong={eps:g}")
            for method in ("hinh_thang","simpson"):
                tich_phan_thich_nghi(f,a,b,c,d,eps,method)
    except (ValueError,OSError,ArithmeticError,SyntaxError,KeyError,TypeError) as exc:
        parser.exit(2,f"Loi: {exc}\n")


if __name__=="__main__":
    main()
