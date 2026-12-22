# Phương pháp số MI3042

Các script Python trình bày công thức, bảng tính, kết quả và kiểm tra cho các bài tập MI3042: nội suy, đạo hàm, tích phân, phương trình vi phân, bài toán biên, giá trị riêng và phương trình nhiệt. Mỗi file thuật toán trong `interpolation/` chạy độc lập, có thể sao chép riêng sang máy khác.

## Chạy lời giải

Cần Python 3 và NumPy:

```bash
python -m pip install numpy
python interpolation/newton.py data/newton_cau8.txt
python interpolation/horner.py data/horner_cau4.txt
```

Chạy không kèm file để nhập bằng bàn phím; Enter hoặc EOF dùng ví dụ mặc định. File trả lời `.txt` chứa mỗi câu trả lời trên một dòng. File bảng `.csv` dùng `;` để phân cột; dấu phẩy giữa hai chữ số được hiểu là dấu thập phân.

Đọc `.xlsx` cần thêm `pandas` và `openpyxl`. Tài liệu thuật toán nằm trong `docs/thuat_toan/`; cách sinh lời giải bài tập và đề giữa kỳ nằm trong `docs/loi_giai/CLAUDE.md` và `docs/loi_giai/HUONG_DAN_THI.md`.

## Phần còn lại của đề: Câu 24–42

Lời giải gồm công thức, chứng minh, thuật toán và bảng kết quả trong [`docs/loi_giai/loi_giai_cau24_42.md`](docs/loi_giai/loi_giai_cau24_42.md). Tài liệu này sinh từ code, không sửa trực tiếp:

```bash
python docs/loi_giai/sinh_loi_giai_24_42.py
python docs/loi_giai/sinh_loi_giai_24_42.py --cau 24 25 26 --out /tmp/dao_ham.md
```

Theo yêu cầu, sáu module mới đều đặt trong `interpolation/`:

| Câu | Module | Ví dụ chạy |
|---|---|---|
| 24–26 | `dao_ham_so.py` | `python interpolation/dao_ham_so.py --cau 24` |
| 25 | `dao_ham_so.py` | `python interpolation/dao_ham_so.py data/dao_ham_cau25.csv --p 5` |
| 27–30 | `tich_phan_so.py` | `python interpolation/tich_phan_so.py --cau 27` |
| 28 | `tich_phan_so.py` | `python interpolation/tich_phan_so.py data/tich_phan_cau19.csv --cau 28 --den 60 --bien-doi` |
| 31 | `tich_phan_kep.py` | `python interpolation/tich_phan_kep.py --eps 1e-6` |
| 32–39 | `phuong_trinh_vi_phan.py` | `python interpolation/phuong_trinh_vi_phan.py --cau 38` |
| 33, 36, 39 | `phuong_trinh_vi_phan.py` | `python interpolation/phuong_trinh_vi_phan.py --y c --phuong-phap rk4 --csv` |
| 40–41 | `bai_toan_bien.py` | `python interpolation/bai_toan_bien.py --cau 41 --y b --r a --so-cap 3` |
| 42 | `phuong_trinh_nhiet.py` | `python interpolation/phuong_trinh_nhiet.py --y a --csv` |

Các module mới chỉ cần NumPy. Hai module đọc bảng mới có thể đọc `.xlsx` bằng thư viện chuẩn. Dữ liệu CSV trích từ bảng gốc và các file JSON ví dụ được giải thích trong `data/README_24_42.md`.

Để đổi bài toán, truyền biểu thức và tham số bằng đối số hoặc JSON; các hàm tính cũng nhận callable Python:

```bash
python interpolation/tich_phan_so.py --ham 'exp(-x*x)' --a 0 --b 2 --eps 1e-5 --M2 2 --M4 12
python interpolation/phuong_trinh_vi_phan.py data/ode_vd.json
python interpolation/bai_toan_bien.py data/bien_vd.json
python interpolation/phuong_trinh_nhiet.py data/nhiet_vd.json
```

Các điểm cần đọc cùng lời giải:

- Câu 33b tại `h=0.1`: một số phương pháp không đi được tới cuối đoạn; bảng báo đúng bước lỗi và có đối chiếu trên lưới mịn, không tự thay bước đề cho.
- Câu 41 thiếu điều kiện biên; bản áp dụng ghi rõ giả thiết thuần nhất hóa điều kiện của từng ý Câu 40 và xét đủ 18 tổ hợp.
- Câu 42a dùng `h=π/315` để giữ đúng miền; Câu 42b,c ưu tiên điều kiện biên tại các góc không tương thích ở `t=0`.
- Sai số Richardson của bảng số liệu hoặc tích phân kép được ghi là ước lượng; Câu 27 dùng chặn đạo hàm để kiểm soát sai số lý thuyết.

## Kiểm thử

Từ thư mục `numerical-method`, chạy:

```bash
python -m unittest discover -s tests -v
```

Bộ kiểm thử chỉ cần NumPy, sử dụng `unittest` có sẵn trong Python:

- Đối chiếu Horner, Lagrange, Newton, Gauss I/II, Stirling, Bessel và bình phương tối thiểu với NumPy hoặc đa thức đã biết.
- Kiểm tra spline nội suy đúng tại mốc và liên tục đến đạo hàm bậc hai.
- Kiểm tra các hàm Horner giữ nguyên mảng đầu vào, kể cả mảng chỉ đọc; kiểm tra chọn mốc ở biên, hòa khoảng cách và trên bảng dài.
- Kiểm tra cơ sở khác thang đo, trọng số và dữ liệu không hợp lệ; khoảng chứa nghiệm với số rất nhỏ.
- Chạy 23 ca dữ liệu đề bài và dữ liệu bẩn trong `data/`, kiểm tra chương trình trả kết quả và báo xử lý dữ liệu.
- Kiểm tra hệ số đạo hàm và Newton–Cotes bằng mômen chính xác; kiểm tra các chặn sai số Câu 27 và tích phân kép với công thức đối chiếu độc lập.
- Kiểm tra bậc hội tụ Euler/RK, hệ số Adams, nghiệm suy giảm rất nhỏ, bài toán biên Robin tự tạo, phổ Dirichlet giải tích, đủ 18 tổ hợp Câu 41 và ba bài phương trình nhiệt.
- Sao chép riêng từng module mới sang thư mục tạm và chạy để bảo đảm không phụ thuộc import chéo; kiểm tra dữ liệu bẩn và tính đầy đủ của bản lời giải sinh ra.

Các tối ưu giữ nguyên cách trình bày lời giải: chọn mốc dùng tìm kiếm nhị phân trên bảng đã sắp xếp; Horner bỏ việc lập bảng khi `verbose=False`; hệ chuẩn dùng lại ma trận đã nhân trọng số. Các script vẫn độc lập, không import chéo.
