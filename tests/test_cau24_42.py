"""Kiem tra cac bai con lai bang da thuc, nghiem giai tich va he dai so doc lap."""

import contextlib
from fractions import Fraction
import importlib.util
import io
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np


GOC=Path(__file__).resolve().parents[1]


def nap(name):
    spec=importlib.util.spec_from_file_location("rest_"+name,GOC/"interpolation"/f"{name}.py")
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module


DH,TP,TK,ODE,BV,HEAT=(nap(n) for n in ("dao_ham_so","tich_phan_so","tich_phan_kep",
                                      "phuong_trinh_vi_phan","bai_toan_bien","phuong_trinh_nhiet"))


class DaoHamTests(unittest.TestCase):
    def test_cong_thuc_huu_ty_tai_moi_vi_tri(self):
        for p in (3,4,5):
            for m in range(p+1):
                weights=DH.he_so_chinh_xac(p,m)
                for q in range(p+1):
                    with self.subTest(p=p,m=m,q=q):
                        moment=sum(w*(j-m)**q for j,w in enumerate(weights))
                        self.assertEqual(moment,int(q==1))

    def test_da_thuc_tai_tat_ca_moc_deu_va_khong_deu(self):
        rng=np.random.default_rng(42)
        for p in (3,4,5):
            coefficients=rng.normal(size=p+1)
            for x in (np.linspace(-1,1,41),np.sort(rng.uniform(-1,1,31))):
                with self.subTest(p=p,uniform=len(x)==41):
                    expected=np.polyval(np.polyder(coefficients),x)
                    values,_=DH.dao_ham_bang(x,np.polyval(coefficients,x),p,verbose=False)
                    np.testing.assert_allclose(values,expected,atol=2e-9,rtol=1e-9)

    def test_chuan_hoa_khong_phu_thuoc_thang_do(self):
        nodes=np.array([-2,-.5,0,.75,1.5])
        for scale in (1e-5,1e5):
            result=DH.he_so_dao_ham(nodes*scale,0,verbose=False)
            for q in range(5):
                self.assertAlmostEqual(float((result['trong_so']*scale)@(nodes**q)),int(q==1),places=11)
            self.assertLess(result['phan_du'],1e-12)

    def test_du_lieu_ban_va_xlsx_doc_bang_thu_vien_chuan(self):
        with contextlib.redirect_stdout(io.StringIO()):
            x,y,notes=DH.doc_bang(GOC/'data/dao_ham_ban.csv')
            a,b,_=DH.doc_bang(GOC/'data/data Câu 19.xlsx')
            c,d,_=DH.doc_bang(GOC/'data/dao_ham_cau25.csv')
        self.assertGreater(len(notes),3)
        self.assertTrue(np.all(np.diff(x)>0))
        self.assertTrue(np.isfinite(y).all())
        np.testing.assert_allclose(a,c,atol=1e-10)
        np.testing.assert_allclose(b,d,atol=1e-10)

    def test_tham_so_sai(self):
        for nodes,xb,k in (([0,0],0,1),([0,np.nan],0,1),([0,1],np.inf,1),([0,1],0,2)):
            with self.assertRaises(ValueError):
                DH.he_so_dao_ham(nodes,xb,k,verbose=False)


class TichPhanTests(unittest.TestCase):
    def test_he_so_nc_phan_so_va_momen(self):
        for n in range(1,9):
            w=TP.he_so_newton_cotes(n)
            self.assertEqual(w,w[::-1])
            exact=n+1 if n%2==0 else n
            for q in range(exact+1):
                self.assertEqual(sum(wj*j**q for j,wj in enumerate(w)),Fraction(n**(q+1),q+1))

    def test_cau27_tat_ca_chan_sai_so(self):
        nodes,weights=np.polynomial.legendre.leggauss(128)
        for key,(f,a,b,eps,m2,m4) in TP.bai_27().items():
            reference=(b-a)/2*float(weights@np.array([f((a+b)/2+(b-a)/2*z) for z in nodes]))
            for method in ('diem_giua','hinh_thang','simpson'):
                with self.subTest(y=key,method=method):
                    result=TP.tich_phan_sai_so(f,a,b,eps,method,m4 if method=='simpson' else m2,verbose=False)
                    self.assertTrue(result['hoi_tu'])
                    self.assertTrue(result['chan_ly_thuyet'])
                    self.assertLessEqual(result['sai_so'],eps*(1+1e-12))
                    self.assertLessEqual(abs(result['gia_tri']-reference),result['sai_so']+1e-12)

    def test_da_thuc_bang_va_khoi_du(self):
        x=np.linspace(0,4,41)
        y=x**3-2*x+1
        exact=4**4/4-4**2+4
        for method,n in [('simpson',4),('newton_cotes',4),('newton_cotes',5),('newton_cotes',6)]:
            with self.subTest(method=method,n=n):
                result=TP.tich_phan_bang(x,y,method,n,verbose=False)
                self.assertAlmostEqual(result['gia_tri'],exact,places=11)
        result=TP.tich_phan_bang(x,y,'newton_cotes',6,verbose=False)
        self.assertTrue(result['hon_hop'])
        self.assertEqual(result['khoi'][-1][:3],(36,40,4))
        self.assertIsNone(TP.sai_so_bang(x,y,'newton_cotes',6))
        self.assertLess(TP.sai_so_bang(x,y,'simpson'),1e-12)

    def test_khong_tu_thay_simpson_bang_hinh_thang(self):
        for method in ('simpson','diem_giua'):
            with self.assertRaises(ValueError):
                TP.tich_phan_bang([0,1,2,3],[0,1,4,9],method,verbose=False)
        self.assertAlmostEqual(TP.tich_phan_bang([0,1,3],[0,1,3],'hinh_thang',verbose=False)['gia_tri'],4.5)

    def test_adaptive_khong_hoi_tu_va_bieu_thuc_bi_chan(self):
        result=TP.tich_phan_sai_so(math.exp,0,1,1e-16,'hinh_thang',N=1,verbose=False)
        self.assertFalse(result['hoi_tu'])
        self.assertFalse(result['chan_ly_thuyet'])
        with self.assertRaises(ValueError):
            TP.tao_ham("__import__('os').system('true')")
        self.assertAlmostEqual(TP.tao_ham('exp(-x^2)')(1),math.exp(-1))

    def test_tich_phan_kep_da_thuc(self):
        self.assertAlmostEqual(TK.tich_phan_kep(lambda x,y:x+y,0,1,0,2,8,10,'hinh_thang'),3.)
        result=TK.tich_phan_kep(lambda x,y:x**3+y**3,0,1,0,2,8,10,'simpson')
        self.assertAlmostEqual(result,4.5,places=12)

    def test_cau31_so_voi_tich_phan_trong_giai_tich(self):
        nodes,w=np.polynomial.legendre.leggauss(128)
        xs=(nodes+1)/2
        refs={
            'a':float(w@np.array([math.exp(x*x)*(math.sin(x+5)-math.sin(x+2)) for x in xs]))/2,
            'b':float(w@np.array([math.asinh(3/x)-math.asinh(1/x)+x*(math.sqrt(x*x+9)-math.sqrt(x*x+1)) for x in xs]))/2,
        }
        for key,(f,a,b,c,d) in TK.BAI_31.items():
            result=TK.tich_phan_thich_nghi(f,a,b,c,d,1e-7,'simpson',verbose=False)
            self.assertTrue(result['hoi_tu'])
            self.assertLess(abs(result['gia_tri']-refs[key]),2e-7)


class ODETests(unittest.TestCase):
    def test_bac_hoi_tu(self):
        expected={'euler_hien':1,'euler_an':1,'hinh_thang':2,'rk2':2,'rk2_c34':2,
                  'rk3':3,'rk3_c35':3,'rk4':4}
        for method,order in expected.items():
            errors=[]
            for h in (.1,.05):
                value=ODE.giai_he(lambda t,u:(u[0],),0,1,[1.],h,method)[-1][1][0]
                errors.append(abs(value-math.e))
            rate=math.log2(errors[0]/errors[1])
            with self.subTest(method=method):
                self.assertGreater(rate,order-.2)
                self.assertLess(rate,order+.2)

    def test_adams_coefficient_va_nghiem(self):
        for s in range(2,6):
            ab,am=ODE.he_so_adams(s)
            for nodes,w in [(tuple(range(0,-s,-1)),ab),((1,*range(0,-s,-1)),am)]:
                for q in range(len(nodes)):
                    self.assertEqual(sum(wj*x**q for wj,x in zip(w,nodes)),Fraction(1,q+1))
            value=ODE.giai_he(lambda t,u:(u[0],),0,1,[1.],.01,f'ab{s}_am{s}')[-1][1][0]
            self.assertLess(abs(value-math.e),1e-6)

    def test_euler_an_khong_lam_mat_nghiem_rat_nho(self):
        value=ODE.nghiem_cau_33('a','euler_an')[-1][1][0]
        self.assertTrue(math.isclose(value,(1/1.2)**1000,rel_tol=1e-8,abs_tol=0))

    def test_cau33b_loi_co_nhan_va_doi_chieu_luoi_min(self):
        with self.assertRaisesRegex(ValueError,'bước 98'):
            ODE.nghiem_cau_33('b','rk4')
        a=ODE.nghiem_cau_33('b','rk4',h=.001)[-1][1][0]
        b=ODE.nghiem_cau_33('b','rk4',h=.0005)[-1][1][0]
        self.assertAlmostEqual(a,-3.7148606,places=7)
        self.assertAlmostEqual(a,b,places=8)

    def test_he_nhieu_chieu_va_ha_cap(self):
        kq=ODE.giai_ode(ODE.ha_cap(lambda t,u:-u[0]),0,1,[0,1],.01,'rk4',verbose=False)
        self.assertIsInstance(kq['y'],np.ndarray)
        np.testing.assert_allclose(kq['y'][-1],[math.sin(1),math.cos(1)],atol=1e-9)
        with self.assertRaises(ValueError):
            ODE.giai_he(lambda t,u:(0,),0,1,[1,2],.1,'rk4')


class BaiToanBienTests(unittest.TestCase):
    def test_chon_chot_ba_duong_cheo(self):
        result=BV.giai_ba_duong_cheo([3,6,9],[0,4,7,10],[2,5,8],[4,26,65,67])
        np.testing.assert_allclose(result,[1,2,3,4],atol=1e-12)

    def test_robin_hoi_tu_bac_hai(self):
        errors=[]
        for h in (.1,.05,.025):
            result=BV.giai_bai_toan_bien(lambda x:1+x,lambda x:5,lambda x:(3-x)*math.exp(x),
                0,1,h,BV.DieuKienBien(-2,1,-1),BV.DieuKienBien(3,1,4*math.e))
            errors.append(max(abs(u-math.exp(x)) for x,u in zip(result.x,result.u)))
        for ratio in (errors[0]/errors[1],errors[1]/errors[2]):
            self.assertGreater(ratio,3.9)
            self.assertLess(ratio,4.1)

    def test_pho_dirichlet_chinh_xac(self):
        boundary=BV.DieuKienBien(1,0)
        result=BV.giai_gia_tri_rieng(lambda x:1,lambda x:0,lambda x:1,0,1,.1,boundary,boundary)
        for k,cap in enumerate(result.cac_cap,1):
            self.assertAlmostEqual(cap.gia_tri,-400*math.sin(k*math.pi*.05)**2,places=10)
            self.assertLess(cap.sai_so_he,1e-10)

    def test_tat_ca_18_to_hop_pho_c41(self):
        for problem in BV.CAC_BAI_C40:
            for label,_,r in BV.CAC_TRONG_SO_C41:
                with self.subTest(problem=problem.nhan,r=label):
                    result=BV.giai_gia_tri_rieng(problem.p,problem.q,r,problem.a,problem.b,.1,
                                               problem.trai.thuan_nhat(),problem.phai.thuan_nhat())
                    eigenvalues=np.array([cap.gia_tri for cap in result.cac_cap])
                    self.assertTrue(np.all(np.diff(eigenvalues)<0))
                    self.assertLess(max(cap.sai_so_he for cap in result.cac_cap),1e-10)


class NhietTests(unittest.TestCase):
    def test_mot_nut_trong_nhan_ca_hai_bien(self):
        result=HEAT.giai_phuong_trinh_nhiet(lambda t,x:-1,lambda x:x*x,lambda t:t,lambda t:t+1,
                                         0,1,1,h=.5,tau=.2)
        for t,row in zip(result.t,result.u):
            np.testing.assert_allclose(row,[t+x*x for x in result.x],atol=1e-12)

    def test_cau42a_dung_mien_va_nghiem_giai_tich(self):
        result=HEAT.giai_cau_42('a')
        self.assertEqual(result.x[-1],math.pi)
        self.assertEqual(len(result.x),316)
        self.assertEqual(result.t[-1],2.)
        expected=[math.exp(-2)*math.sin(x) for x in result.x]
        self.assertLess(np.max(np.abs(np.array(result.u[-1])-expected)),1.4e-3)
        self.assertLess(result.phan_du_lon_nhat,1e-10)

    def test_goc_khong_tuong_thich(self):
        for part in ('b','c'):
            result=HEAT.giai_cau_42(part)
            for t,row in zip(result.t,result.u):
                g=t*t if part=='b' else 2*t+1
                self.assertEqual(row[0],g)
                self.assertEqual(row[-1],g)
            self.assertEqual(result.u[0][-1],0 if part=='b' else 1)


class GiaoDienTests(unittest.TestCase):
    def test_moi_file_chay_doc_lap_khong_import_cheo(self):
        cases=[('dao_ham_so','dao_ham_cau25.csv',[]),('tich_phan_so','tich_phan_cau19.csv',['--cau','28']),
               ('tich_phan_kep','tich_phan_kep_vd.json',['--file']),('phuong_trinh_vi_phan','ode_vd.json',[]),
               ('bai_toan_bien','bien_vd.json',[]),('phuong_trinh_nhiet','nhiet_vd.json',[])]
        with tempfile.TemporaryDirectory() as temp:
            for name,file,options in cases:
                target=Path(temp)/f'{name}.py'
                shutil.copy2(GOC/'interpolation'/f'{name}.py',target)
                argv=[sys.executable,str(target)]
                argv+=options+[str(GOC/'data'/file)] if options==['--file'] else [str(GOC/'data'/file),*options]
                with self.subTest(name=name):
                    run=subprocess.run(argv,cwd=temp,capture_output=True,text=True,timeout=30)
                    self.assertEqual(run.returncode,0,run.stderr)
                    self.assertTrue(run.stdout.isascii())
                    self.assertIn('KET QUA',run.stdout)

    def test_du_lieu_ban_bao_loi_co_nghia_khong_traceback(self):
        for name,file,options in [('phuong_trinh_vi_phan','ode_ban.json',[]),('bai_toan_bien','bien_ban.json',[]),
                                  ('phuong_trinh_nhiet','nhiet_ban.json',[]),('tich_phan_kep','tich_phan_kep_ban.json',['--file'])]:
            with self.subTest(name=name):
                run=subprocess.run([sys.executable,str(GOC/'interpolation'/f'{name}.py'),*options,str(GOC/'data'/file)],
                                   capture_output=True,text=True,timeout=30)
                self.assertEqual(run.returncode,2)
                self.assertIn('Loi:',run.stderr)
                self.assertNotIn('Traceback',run.stderr)

    def test_generator_doc_du_cac_cau_va_khong_ky_tu_dieu_khien(self):
        target=GOC/'docs/loi_giai/loi_giai_cau24_42.md'
        self.assertTrue(target.is_file())
        text=target.read_text(encoding='utf-8')
        for c in range(24,43):
            self.assertIn(f'## Câu {c}',text)
        self.assertFalse(any(ord(c)<32 and c not in '\n\t\r' for c in text))


if __name__=='__main__':
    unittest.main()
