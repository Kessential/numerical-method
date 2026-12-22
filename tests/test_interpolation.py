"""Kiem thu hoi quy: chay `python -m unittest discover -s tests -v`."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np


GOC = Path(__file__).resolve().parents[1]


def nap(ten):
    spec = importlib.util.spec_from_file_location(ten, GOC / "interpolation" / f"{ten}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HN, LG, NW, TT, NSN, BP, SP = (nap(ten) for ten in (
    "horner", "lagrange", "newton", "trung_tam", "noi_suy_nguoc", "binh_phuong_toi_thieu", "spline"))
HORNER = (HN, LG, NW, TT, NSN)
TRICH_MOC = (NW, TT, NSN)


def dao_ham(module, a, c, k):
    if module is HN:
        return module.horner_dao_ham(a, c, k, verbose=False)[1]
    return module.horner_dao_ham(a, c, k)[1]


class TestHorner(unittest.TestCase):
    def test_doi_chieu_numpy(self):
        rng = np.random.default_rng(2026)
        for module in HORNER:
            for n in range(8):
                a = rng.normal(size=n + 1).tolist()
                for c in (-0.75, 0.0, 1.25):
                    with self.subTest(module=module.__name__, n=n, c=c):
                        expected = [np.polyval(np.polyder(a, k), c) for k in range(n + 3)]
                        np.testing.assert_allclose(dao_ham(module, a, c, n + 2), expected, atol=1e-10)

    def test_khong_sua_mang_dau_vao(self):
        for module in HORNER:
            a = np.array([3.0, 0.0, -2.0, -1.0])
            original = a.copy()
            with self.subTest(module=module.__name__):
                dao_ham(module, a, 2.0, 3)
                np.testing.assert_array_equal(a, original)

    def test_tuple_va_mang_chi_doc(self):
        for module in HORNER:
            a = np.array([3.0, 0.0, -2.0, -1.0])
            a.flags.writeable = False
            for values in (tuple(a), a):
                with self.subTest(module=module.__name__, type=type(values).__name__):
                    np.testing.assert_allclose(dao_ham(module, values, 2.0, 3), [19, 34, 36, 18])

    def test_da_thuc_dao_ham_nhan_numpy(self):
        a = np.array([3.0, 0.0, -2.0, -1.0])
        original = a.copy()
        for k in range(6):
            with self.subTest(k=k):
                expected = np.polyder(original, k) if k <= 3 else [0.0]
                np.testing.assert_allclose(HN.da_thuc_dao_ham(a, k, verbose=False), expected)
                np.testing.assert_array_equal(a, original)

    def test_tat_verbose_khong_lap_bang(self):
        with patch.object(HN, "fmt", side_effect=AssertionError("Khong can dinh dang bang")):
            np.testing.assert_allclose(dao_ham(HN, [3, 0, -2, -1], 2, 1), [19, 34])


class TestTrichMoc(unittest.TestCase):
    def test_moc_gan_nhat_va_thu_tu_ket_nap(self):
        x = [-5.0, -1.0, 0.0, 0.5, 2.5, 7.0]
        for module in TRICH_MOC:
            for xb in (-20.0, -3.0, 0.25, 0.5, 3.0, 20.0):
                for m in range(1, len(x) + 1):
                    with self.subTest(module=module.__name__, xb=xb, m=m):
                        expected = sorted(range(len(x)), key=lambda i: (abs(xb - x[i]), i))[:m]
                        left, right, order = module.trich_xuat(x, xb, m)
                        self.assertEqual(order, expected)
                        self.assertEqual(list(range(left, right + 1)), sorted(expected))

    def test_bang_mot_moc(self):
        for module in TRICH_MOC:
            self.assertEqual(module.trich_xuat([2.0], 3.0, 1), (0, 0, [0]))

    def test_so_moc_khong_hop_le(self):
        for module in TRICH_MOC:
            for x, m in (([], 1), ([0, 1], 0), ([0, 1], 3), ([0, 1], 1.5)):
                with self.subTest(module=module.__name__, x=x, m=m):
                    with self.assertRaises(ValueError):
                        module.trich_xuat(x, 0.5, m)

    def test_xbar_khong_huu_han(self):
        for module in TRICH_MOC:
            for xb in (np.nan, np.inf, -np.inf):
                with self.subTest(module=module.__name__, xb=xb):
                    with self.assertRaises(ValueError):
                        module.trich_xuat([0, 1], xb, 1)

    def test_khong_quet_ca_bang_dai(self):
        class BangDai:
            accesses = 0

            def __len__(self):
                return 1_000_000

            def __getitem__(self, i):
                self.accesses += 1
                return float(i)

        for module in TRICH_MOC:
            x = BangDai()
            with self.subTest(module=module.__name__):
                self.assertEqual(module.trich_xuat(x, 500_000.25, 3)[2], [500_000, 500_001, 499_999])
                self.assertLess(x.accesses, 80)

    def test_kiem_tra_cach_deu(self):
        for module in TRICH_MOC:
            with self.subTest(module=module.__name__):
                self.assertAlmostEqual(module.cach_deu([0, 0.1, 0.2, 0.3]), 0.1)
                for x in ([], [1], [1, 1], [3, 2, 1], [0, 1, 3], [0, np.inf], [0, np.nan]):
                    self.assertIsNone(module.cach_deu(x))


class TestBinhPhuongToiThieu(unittest.TestCase):
    def test_co_so_khac_thang_do(self):
        x = np.linspace(-2, 2, 21)
        for scale in (1e-9, 1.0, 1e9):
            for reverse in (False, True):
                phi = np.column_stack([scale * x, np.ones_like(x)])
                expected = np.array([3 / scale, -2.0])
                if reverse:
                    phi, expected = phi[:, ::-1], expected[::-1]
                with self.subTest(scale=scale, reverse=reverse):
                    a, matrix, rhs, (lower, u), g, sigma = BP.bptt(phi, 3 * x - 2)
                    np.testing.assert_allclose(a, expected, rtol=1e-10)
                    np.testing.assert_allclose(np.asarray(lower) @ np.asarray(lower).T, matrix, atol=1e-12)
                    np.testing.assert_allclose(np.asarray(lower) @ u, rhs, atol=1e-12)
                    np.testing.assert_allclose(g, 3 * x - 2, atol=1e-12)
                    self.assertLess(sigma, 1e-12)

    def test_trong_so_doi_chieu_lstsq(self):
        x = np.linspace(-1, 1, 15)
        phi = np.column_stack([np.ones_like(x), x, x ** 2])
        y = np.sin(x)
        w = np.linspace(0.1, 2, len(x))
        expected = np.linalg.lstsq(phi * np.sqrt(w[:, None]), y * np.sqrt(w), rcond=None)[0]
        np.testing.assert_allclose(BP.bptt(phi, y, w)[0], expected, atol=1e-12)

    def test_co_so_phu_thuoc(self):
        with self.assertRaises(ValueError):
            BP.bptt([[1, 2], [2, 4], [3, 6]], [1, 2, 3])

    def test_du_lieu_khong_hop_le(self):
        cases = [([], []), ([[1, 2]], [1]), ([[1], [2]], [1]),
                 ([[1], [np.inf]], [1, 2]), ([[1], [2]], [1, np.nan]),
                 ([[1], [2]], [[1], [2]])]
        for phi, y in cases:
            with self.subTest(phi=phi, y=y):
                with self.assertRaises(ValueError):
                    BP.bptt(phi, y)
        for w in ([1], [-1, 2], [1, np.nan], [1, np.inf]):
            with self.subTest(w=w):
                with self.assertRaises(ValueError):
                    BP.bptt([[1], [2]], [1, 2], w)


class TestTinhDungLoiGiai(unittest.TestCase):
    def test_newton_va_lagrange_noi_suy_chinh_xac_da_thuc(self):
        expected = [2.0, -3.0, 1.0, 5.0]
        for x in (np.array([-2.0, -0.25, 0.75, 2.0]), np.linspace(-1, 2, 4)):
            y = np.polyval(expected, x)
            np.testing.assert_allclose(LG.lagrange(x, y)[0], expected, atol=1e-12)
            for h in (None, NW.cach_deu(x)):
                table = NW.bang_sai_phan(x, y, h)
                for direction in ("tien", "lui"):
                    result = NW.newton(x, table, direction, h)
                    np.testing.assert_allclose(result["a"], expected, atol=1e-11)
                    value = NW.tai_xbar(result, 0.4, 4, h)[3]
                    np.testing.assert_allclose(value, [np.polyval(np.polyder(expected, k), 0.4)
                                                     for k in range(5)], atol=1e-11)

    def test_gauss_stirling_bessel(self):
        for ct, size in ((1, 7), (2, 7), (3, 7), (4, 8)):
            q = TT.vi_tri_tam(size - 1, ct)
            nodes = np.arange(size) - q
            expected = [2.0, -3.0, 1.0, 5.0]
            c, _ = TT.he_so(TT.bang_sai_phan(np.polyval(expected, nodes)), -q, ct)
            result = TT.lap_P(c, size - 1, ct)
            t = np.linspace(-1, 1, 11)
            np.testing.assert_allclose(np.polyval(result["b"], t - result["lech"]),
                                       np.polyval(expected, t), atol=1e-11)

    def test_khoang_cach_ly_khong_mat_nghiem_nho(self):
        self.assertEqual(NSN.khoang_cach_ly([-1e-300, 1e-300], 0), ([], [0]))
        self.assertEqual(NSN.khoang_cach_ly([1e-300, 0, -1e-300], 0), ([1], []))
        self.assertEqual(NSN.khoang_cach_ly([-1e308, 1e308], 0), ([], [0]))

    def test_noi_suy_nguoc_ham_bac_nhat(self):
        x = np.arange(6, dtype=float)
        y = 3 * x + 2
        result = NSN.ham_nguoc(x, y, 6.5, 1, 0, 5, 4)
        self.assertAlmostEqual(result["xbar"], 1.5)
        result = NSN.lap(x, y, 6.5, 1, 1.0, 4, 1e-10, 100)
        self.assertTrue(result["hoi_tu"])
        self.assertAlmostEqual(result["xbar"], 1.5)

    def test_spline3_noi_suy_va_tron(self):
        x = [-1.0, -0.2, 0.7, 2.0]
        y = np.sin(x)
        *_, segments = SP.spline3(x, y, [(2, 0, 0.0), (2, 3, 0.0)])
        for i, coefficients in enumerate(segments):
            np.testing.assert_allclose(np.polyval(coefficients, x[i:i + 2]), y[i:i + 2], atol=1e-12)
        for i in range(1, len(segments)):
            for k in (1, 2):
                self.assertAlmostEqual(np.polyval(np.polyder(segments[i - 1], k), x[i]),
                                       np.polyval(np.polyder(segments[i], k), x[i]), places=12)


class TestChayDuLieuMau(unittest.TestCase):
    def test_sinh_markdown_tu_loi_giai(self):
        script = """
import importlib.util
from pathlib import Path
import shutil
import sys

root, output = map(Path, sys.argv[1:])
source = root / 'docs' / 'loi_giai'
spec = importlib.util.spec_from_file_location('generator', source / 'sinh_loi_giai.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
shutil.copy2(source / 'mau_loi_giai.tex', output)
generator.THU_MUC = str(output)
sys.argv = ['sinh_loi_giai.py', 'md', '3', '4', '5', '7', '8', '9', '12', '13', '14']
generator.main()
"""
        with tempfile.TemporaryDirectory() as output:
            run = subprocess.run([sys.executable, "-c", script, str(GOC), output],
                                 input="", capture_output=True, text=True, timeout=30, cwd=GOC)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            markdown = (Path(output) / "loi_giai_bai_tap.md").read_text(encoding="utf-8")
            self.assertIn("LỜI GIẢI BÀI TẬP", markdown)
            self.assertIn("Câu 12", markdown)
            self.assertNotRegex(markdown, r"<<[A-Za-z0-9_]+>>")

    def test_du_lieu_de_bai_va_du_lieu_ban(self):
        cases = {
            "horner": ["horner_cau4.txt", "horner_cau5.txt", "horner_ban.txt"],
            "moc_toi_uu": ["moc_cau3.txt", "moc_ban.txt"],
            "lagrange": ["lagrange_cau7.txt", "lagrange_vd.txt", "lagrange_ban.txt"],
            "newton": ["newton_cau8.txt", "newton_cau9.txt", "newton_ban.txt", "newton_cach_deu.txt"],
            "trung_tam": ["trung_tam_cau12.txt", "trung_tam_cau13.txt", "trung_tam_cau14.txt", "trung_tam_ban.txt"],
            "noi_suy_nguoc": ["noi_suy_nguoc_slide.txt"],
            "spline": ["spline_cau21a.txt", "spline_cau21b.txt", "spline_cau21c.txt", "spline_ban.txt"],
            "binh_phuong_toi_thieu": ["bptt_slide.txt", "bptt_ban.txt"],
        }
        for script, files in cases.items():
            for name in files:
                with self.subTest(script=script, data=name):
                    run = subprocess.run([sys.executable, str(GOC / "interpolation" / f"{script}.py"),
                                          str(GOC / "data" / name)], input="", capture_output=True,
                                         text=True, timeout=30, cwd=GOC)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertNotIn("Traceback", run.stderr)
                    if not name.endswith("_ban.txt"):
                        self.assertNotIn("Loi:", run.stdout)
                    self.assertIn("KET QUA", run.stdout)
                    self.assertIn("KIEM TRA", run.stdout)
                    if name.endswith("_ban.txt"):
                        self.assertIn("XU LY DU LIEU", run.stdout)


if __name__ == "__main__":
    unittest.main()
