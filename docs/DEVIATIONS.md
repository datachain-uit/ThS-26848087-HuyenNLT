# Sai lệch so với hồ sơ đã khóa (DEVIATIONS)

Lập 24/11/2026 theo quy tắc 7.7 và QĐ25 của kỳ đánh giá 21/11/2026. Toàn bộ thí nghiệm liệt kê dưới đây là **thăm dò** (QĐ22).

## 1. Tệp có SHA-256 hiện tại khác SHA ghi trong báo cáo sinh tự động

Bảng do script tự đối chiếu: với mỗi báo cáo `*_REPORT.md` có ghi SHA, tính lại SHA-256 (cùng số ký tự) của tệp hiện tại. Trong 53 tệp có SHA ghi trong báo cáo, 18 tệp khớp, các tệp còn lại như bảng.

**Nguyên nhân chung:** đêm 20/11/2026 (các tệp code sửa lúc 00:28 ngày 21/11) repo được đổi tên và gom thư mục (ví dụ `14_JK5_MDCP` → `2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK5_so_sanh_MDCP`); đường dẫn import trong code được sửa theo. Tối 20/11, 5 tệp kế hoạch được sửa phần chữ nêu người thực hiện và công cụ hỗ trợ (`DOI_CHIEU_SHA.md` chỉ ghi 5 tệp kế hoạch này, chưa ghi các tệp code).

**Cách kiểm chứng cho tệp code:** khi còn bản `__pycache__/*.cpython-310.pyc` biên dịch trước lần sửa, so sánh bytecode, hằng số và tên biến của từng hàm giữa bản `.pyc` cũ và bản biên dịch từ mã hiện tại. Giới hạn: `.pyc` có thể được tạo sau lần chạy chính, nên phép so sánh chỉ chứng minh mã không đổi giữa thời điểm biên dịch `.pyc` và nay, trừ đường dẫn.

| Tệp | SHA trong báo cáo | SHA hiện tại | Đối chiếu |
|---|---|---|---|
| `2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/PK2_PLAN.md` | ef7450b953e97898 | d897831edc77a595 | sửa phần chữ người thực hiện, công cụ hỗ trợ, đường dẫn ghi chú (xem DOI_CHIEU_SHA.md); bản gốc không được lưu |
| `2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/pk2.py` | 673b193456799010 | 894293c3b903c517 | .pyc biên dịch 18/11 21:07 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK_tap_du_doan_k/PK_PLAN.md` | 16c3365acb8d8c64 | f68297e3e0cc8f9d | sửa phần chữ người thực hiện, công cụ hỗ trợ, đường dẫn ghi chú (xem DOI_CHIEU_SHA.md); bản gốc không được lưu |
| `2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK_tap_du_doan_k/pk.py` | 89031bb511722d75 | dc6c7578a041a07a | .pyc biên dịch 18/11 08:41 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK10_tong_quat_mo_phong/jk10.py` | 1e1a3ebf008848ab | 673a915bb93d0c52 | .pyc biên dịch 18/11 15:30 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK11_do_thi_lon/jk11.py` | 13da6dc064575c30 | 928b83ac678454b9 | .pyc biên dịch 18/11 15:55 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK1_phu_theo_k/JK_PLAN.md` | 893a6642076ac3e9 | ecd91de602de902f | sửa phần chữ người thực hiện, công cụ hỗ trợ, đường dẫn ghi chú (xem DOI_CHIEU_SHA.md); bản gốc không được lưu |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK1_phu_theo_k/jk.py` | 005ba64d7e7aef4d | 9497490622531407 | .pyc biên dịch 18/11 18:09 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK2_lap_lai/jk2.py` | 1a327ff38f8079b3 | a0de0815ed32084c | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK3_do_ben_theo_pow/jk3.py` | e6c37655df379acb | 8a2ec84acc17a519 | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK4_KSU/jk4.py` | f9da392ac07daf97 | 7fb4d07dadbb1e61 | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK5_so_sanh_MDCP/jk5.py` | 13784f8982d1f565 | d6ca2e5472464432 | .pyc biên dịch 18/11 12:44 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK6_lech_prior/jk6.py` | 924b432260fe3b84 | 3f807d521a206062 | .pyc biên dịch 18/11 13:10 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK12_gia_theo_K/jk12.py` | d59235332e324411 | 4eacf04c9a13d4fa | .pyc biên dịch 18/11 16:39 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK13_LDCP/jk13.py` | 909fad1389ec6f63 | facd446948e0b481 | .pyc biên dịch 18/11 18:09 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK14_LDCP_v2/jk14.py` | 7db91c0a8113316e | 5b3b5026a96fd430 | .pyc biên dịch 18/11 21:07 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK7_KNCP/jk7.py` | 366f9f5701cf898d | 8cb2c09952918e47 | .pyc biên dịch 18/11 13:56 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py` | 56f5af0dd9764088 | d1bb43c8f59e9853 | .pyc biên dịch 18/11 14:11 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/5_chat_luong_diem/JK9_xep_hang_lai/jk9.py` | f2b869529a963e68 | 1a728af3ac851a1f | .pyc biên dịch 18/11 15:03 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/6_do_ben/JK15_backbone_do_thi_that_chia_alpha/jk15a.py` | e9a9741ed317e33f | 13d9350347733aea | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/6_do_ben/JK15_backbone_do_thi_that_chia_alpha/jk15b.py` | e3d276f023663a40 | e617244f57711b4a | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/6_do_ben/JK16_lap_10_seed/jk16.py` | 9a51b7cf7665be2c | 5bfd5feb2de88077 | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/6_do_ben/JK17_18_lech_mo_hinh_thieu_nut/jk17.py` | af42612bbd60930b | 1d24288be812579b | .pyc biên dịch 20/11 15:53 (giờ VN): mọi hàm trùng, chỉ khác hằng chuỗi đường dẫn thư mục |
| `2_huong_conformal_theo_so_nguon/7_KSU_mk_ho_co_che/JK19_JK19b/JK19_PLAN.md` | 5564ecf25a4427dd | 68de0722dbbb3f3e | sửa phần chữ người thực hiện, công cụ hỗ trợ, đường dẫn ghi chú (xem DOI_CHIEU_SHA.md); bản gốc không được lưu |
| `2_huong_conformal_theo_so_nguon/7_KSU_mk_ho_co_che/JK19_JK19b/jk19.py` | 8cdc914e6b441992 | 70b2f469a0395959 | không có bản .pyc cũ để đối chiếu |
| `2_huong_conformal_theo_so_nguon/7_KSU_mk_ho_co_che/JK19_JK19b/jk19b.py` | 91804ce4806a5220 | 78b69ddd7e5152ae | không có bản .pyc cũ để đối chiếu |

Các tệp ghi "không có bản .pyc cũ" chưa được kiểm chứng; sẽ kiểm bằng cách chạy lại và so số liệu với báo cáo (yêu cầu tái lập QĐ25).

## 2. Thư mục không được đưa lên trong commit ngày 21/11
- `2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/` (P-K2, NO-GO; chứa `pk2.py` mà J-K10, J-K11 và các thí nghiệm sau phụ thuộc): bổ sung 24/11, xem `GHI_CHU_HO_SO.md` trong thư mục.
- `2_huong_conformal_theo_so_nguon/5_chat_luong_diem/JK9_xep_hang_lai/` (J-K9): bổ sung 24/11.

## 3. Cách tính kích thước tập (phát hiện 13/12/2026)
Khi ngưỡng vượt số nút nhiễm, code cũ gán kích thước tập bằng n (số nút của cả đồ thị). Bản `*_cap.py` chặn kích thước bởi số nút nhiễm và chỉ đổi cách đếm kích thước; tập dùng để xét phủ giữ nguyên, nên mọi kết quả về phủ không đổi.
- Đã tính lại: J-K5 (KSU*/Union 0,52 → 0,60; C1, C2 vẫn 27/27; C3 1,41 → 1,43, vẫn trượt; kết luận vẫn MỘT PHẦN), J-K12 phần B (trung bình nhân KSU*/Union 0,562), TĐ1, TĐ2b.
- Chưa tính lại: J-K12 phần A (6/18 thiết lập), J-K15, J-K16. Số kích thước của các thí nghiệm này trong báo cáo cũ vẫn theo cách tính cũ.
## Cập nhật 20/12/2026 (QĐ31, Review 13/12)
- Đổi tên phương pháp "MD"/"MD-mk" thành "Union"/"Union-mk" trong các báo cáo `.md` (docs/ và các `*_REPORT.md`, `*_CAP.md` của J-K5–J-K19b). **Không sửa** các tệp `*_PLAN.md` (giao thức đã khóa SHA); trong giao thức, "MD" giữ nguyên nghĩa là Union.
- Sửa dòng kết luận của `JK19b_REPORT.md` (báo cáo sinh tự động): bỏ "J-K19 ĐẠT — đóng góp phương pháp cho bản journal", thay bằng nhãn thăm dò và cảnh báo số kích thước theo cách đếm cũ. SHA của báo cáo thay đổi do sửa sau khi chạy; nội dung số liệu không đổi.
- Gắn nhãn thăm dò ở đầu `docs/MUC_LUC_THI_NGHIEM.md` và `docs/BAO_CAO_HUONG_DI.md`.
- Thêm `thu_vien_chung/dem_kich_thuoc.py`: hàm đếm kích thước dùng chung có assert "nguồn ⊂ vùng đếm" và hàm phân vị conformal chuẩn.
- Áp dụng cùng các sửa (Union, nhãn thăm dò) cho `docs/BAO_CAO_HUONG_DI.docx`.
- 20/12: tạo các bản `*_cap.py` (jk19, jk19b, jk13, jk14, v3_K_gop) bằng `thu_vien_chung/tao_ban_cap.py`: kích thước = min(ngưỡng, |I|), assert nguồn ⊂ vùng nhiễm, kết quả ở `results_cap/` hoặc `V3_cap_KET_QUA.txt`. Ở jk13_cap, tiêu chí chọn λ cũng đếm theo cách mới. jk13_cap/jk14_cap phải sửa đường dẫn import (bản gốc trỏ `HERE/..`, chỉ đúng với cấu trúc thư mục cũ trước khi tổ chức lại). Lượt chạy lại dùng RandomForest đa luồng nên không trùng từng chữ số với lượt gốc (J-K19b: O ≥ 0,88 ở 34/36 thay vì 35/36).
- 20/12: báo cáo trong `results_cap/` do code sinh ra nên vẫn in tên cột "MD-m"/"MD-mk"; đã đổi thành "Union-m"/"Union-mk" sau khi sinh (chỉ đổi chữ).
- 20/12: đợt 3 PIc-FC (`11_PIcFC/picfc4.py`, giao thức `GIAO_THUC_DOT3_BASELINE.md`): Kandinsky và Ding là bản chuyển thể sang họ top-m (xem giao thức), không phải code gốc của tác giả.
- 20/12: đổi tên thư mục dùng chung `common/` → `thu_vien_chung/`, `qd23_bao_cao/` → `bao_cao/bao_cao_theo_yeu_cau/QD23/` (git mv, giữ lịch sử); sửa đường dẫn tương ứng: dòng sys.path trong các bản `*_cap.py` và `tao_ban_cap.py`, dòng ROOT trong `qd23_m4_chap_nhan.py`, `qd23_m6`, `qd23_m7`, `qd23_m9` (chạy lại m9 cho kết quả trùng). Không đổi tên thư mục thí nghiệm nào.

## Cập nhật 21/12/2026 (QĐ35, QĐ36, Review 20/12)

**Sửa chữ trong giao thức và ghi chú đã chạy.** Không đổi câu hỏi, dữ liệu, phương pháp hay tiêu chí. SHA trong `results/SHA_GIAO_THUC.txt` và trong nhật ký là SHA cũ, giữ nguyên; bản cũ xem ở commit 6f68eb4.

| Tệp | SHA cũ | SHA mới | Nội dung sửa |
|---|---|---|---|
| `2_huong_conformal_theo_so_nguon/10_PIcond/GIAO_THUC_PIcond.md` | e7e69cc9c76409a0 | 1c1a5125a10f819c | bỏ câu "Không commit/push" |
| `2_huong_conformal_theo_so_nguon/11_PIcFC/GIAO_THUC_PIcFC.md` | 6f94c82c4d0236f8 | 127e43dbc41137a1 | bỏ câu "Không commit/push"; rút câu dẫn thăm dò FC-KEQ trên mô phỏng |
| `2_huong_conformal_theo_so_nguon/11_PIcFC/GIAO_THUC_DOT2.md` | d9d63b812f3e0b44 | 55d375184c8188ed | bỏ câu "không commit/push" |
| `1_huong_cong_dong/7_HBc1_tham_do/GIAO_THUC_HBc1.md` | 15c758cc0786bd2f | 0ee36654b0bb5dd8 | rút câu dẫn bản nháp khung v2 (24/11) |
| `1_huong_cong_dong/7_HBc1_tham_do/GHI_CHU_DOC_KET_QUA.md` | c30f7aa41f58b53c | 00f9539c4f9488ef | rút câu dẫn bản nháp khung v2 (24/11), thay bằng QĐ34 |

**Các câu rút lại vì không có giao thức, code, kết quả trên repo:**
- "A1, A2 không cho lợi ích và cơ chế của chúng đã có trong tài liệu" (báo cáo tuần 20/12 và email 20/12). Tình trạng đúng: chưa có bằng chứng kiểm tra được về A1, A2. Nếu cần kết luận, phải chạy lại với giao thức push trước. Báo cáo tuần đã nộp giữ nguyên, không sửa.
- "Thăm dò trên mô phỏng FC-KEQ: hợp lệ hữu hạn mẫu chính xác, nhỏ hơn PI 6–11%" (`GIAO_THUC_PIcFC.md`).
- Các câu dẫn "bản nháp khung v2 (24/11)" (hai tệp H-Bc1 ở bảng trên).

**Viết lại câu tóm tắt lợi thế của PIc-FC (QĐ35).** Câu "nhỏ hơn NAPS và MDCP-M1 ở 9/9 ô" thay bằng: "Trên dữ liệu dev của tác giả, ở pow = 0,3, tập của PIc-FC nhỏ hơn PIc 1–12% và nhỏ hơn QR 4–15% (9 ô, thăm dò); NAPS trùng với Union ở các ô này. Ở pow = 1,0 không tuyên bố lợi ích." Nguồn: `11_PIcFC/KET_LUAN_DOT3.md`.

**Đợt 3:** nhãn "ĐẠT" trong `log_dot3_*.txt` theo tiêu chí đợt 1. Theo tiêu chí khóa của đợt 3: 0/18 ô đạt, kết luận "không" (`11_PIcFC/KET_LUAN_DOT3.md`).

**Issue GraphSL:** hai issue đã soạn (`1_huong_cong_dong/2_baseline_GraphSL/issues/`) nhưng không đăng, nên không có đường dẫn. Nội dung và script tái hiện vẫn ở thư mục này.

**fcport.py:** thêm tùy chọn `la` cho hàm `one` (mặc định tắt) để ghi lại các lá phục vụ kiểm tra lối tắt. SHA a7a1faf37e4d5db0 → f3ea0be0fa73fd1d. Đầu ra khi tắt trùng bản cũ trên 99 bài chạy thử; các kết quả đợt 1–3 dùng bản cũ.

## Cập nhật 23/12/2026 (ba kiểm tra PIc-FC, QĐ32)

- **KT1 của `fcport.py` không đạt** (`11_PIcFC/KIEM_TRA_PIcFC.md`): 10/400 bài nhiều hòa lệch giữa lối tắt và tính trực tiếp; 0/700 bài thường và bài biên lệch. Nguyên nhân: cùng một tổng tính ở float32 theo hai thứ tự cộng khác nhau. KT2 và KT3 đạt. Theo quy tắc đã khóa, chưa đóng băng PIc-FC; bản sửa và quy tắc chọn ở `GIAO_THUC_DOT5_NGUONG.md`.
- **Kết quả đợt 1–4 không tái lập chính xác giữa hai lần chạy cùng seed.** `predict_proba` của rừng ngẫu nhiên chạy đa luồng lệch cỡ 4·10^−16, làm mô hình F khớp khác đi. Ví dụ PIc-FC/PIc ở bkFratB R1-15, pow 0,3: 0,896 (đợt 3) và 0,866 (đợt 4). CI95 đã báo không gồm phần này. Các script từ đợt 5 gọi một luồng và làm tròn 10 chữ số; hai lần chạy thử trùng nhau.

## Cập nhật 27/12/2026 (QĐ37–QĐ41, Review 27/12)

- **H3 được tách thành H3a và H3b sau khi đã xem dữ liệu dev, trước khi khóa giao thức E1 (QĐ37).** H3a: PIc-FC nhỏ hơn bản tốt hơn trong TACH, TACH_X. H3b: không thua kém baseline hợp lệ tốt nhất, gồm QR_GB, biên 1,05. Lý do: ở đợt 8 và đợt 11, H3 cũ (cận trên < 0,95 so với đối thủ tốt nhất) chỉ đạt 1/9 ô vì QR_GB ngang PIc-FC. H3 cũ chỉ còn là chỉ số mô tả. Tuyên bố chính là H2 và H3a.
- **Sửa hai chỗ trong thiết kế v2 (27/12)** khi gom bằng chứng (`2_huong_conformal_theo_so_nguon/12_E1_xac_nhan/bang_chung/README.md`):
  - Lần chạy thử SD-STGCN 119 phút dùng Python 3.10 (theo log), không phải 3.12 như đã ghi.
  - Rút ước tính "khoảng 12–16 CPU-giờ" cho khối LFR. Số đo được: mô phỏng 0,16 CPU-giờ; gồm cả đặc trưng và khớp bộ chấm điểm khoảng 5 CPU-giờ.
- **Bộ Digg dựng từ bản sao trong repo topolstm chỉ dùng để kiểm quy trình dựng.** Kết quả ở E1 phải dùng bản gốc (QĐ39).

## Cập nhật 28/12/2026 (huấn luyện lại SD-STGCN)

- **Đổi nơi chạy của 4 trong 9 mô hình.** `12_E1_xac_nhan/GIAO_THUC_SINH_DU_LIEU.md` (Mục 4) ghi cả 9 mô hình chạy trên Colab T4. Năm mô hình đã xong trên Colab bản miễn phí: bkFratB (ba dải R0), sfhh R0 1–15 và 11–25. Khoảng 14:00 ngày 28/12 tài khoản hết hạn mức GPU. Bốn mô hình còn lại (sfhh R0 21–35, highSchool ba dải R0) chạy trên Kaggle, cũng GPU T4, bằng `12_E1_xac_nhan/huan_luyen_tren_Kaggle.py`. Script này gọi đúng `huan_luyen_tren_Colab.py` đã khóa (SHA bdac0fa5c2c31a9a), không đổi seed, dữ liệu, siêu tham số.
- **Điều kiện dùng Kaggle (Mục 7.3, Review 27/12).** Phiên bản trùng Colab: Python 3.12.3, TensorFlow 2.18.1, NumPy 1.26.4. Chạy lại `thu_GPU_Colab_27_12.py` trên Kaggle bằng dữ liệu thử: SHA-256 dữ liệu của ba đồ thị trùng Colab; trúng top-k sau một vòng trùng tới bốn chữ số ở sfhh (0,4626) và highSchool (0,5009). bkFratB đủ 15 vòng: 0,6428 so với 0,6473 trên Colab, chênh 0,0045, nhỏ hơn sai số chuẩn 0,0080 (`bang_chung/1_sd_stgcn/KET_QUA_GPU_KAGGLE_28_12.txt`). Huấn luyện đủ vòng trên GPU không trùng từng bit, nên năm mô hình đã xong trên Colab được giữ nguyên, không huấn luyện lại trên Kaggle. Lượt huấn luyện chính thức cố định 2 luồng CPU trên cả hai nơi (`huan_luyen_E1.py`, mặc định `--luong=2`); chỉ script chạy thử không đặt số luồng (Kaggle 4 lõi, Colab 2 lõi). Chưa huấn luyện đối chiếu trên máy cá nhân ở lượt này; máy cá nhân chỉ đối chiếu SHA-256 của dữ liệu.
- **Lượt bị ngắt.** Colab ngắt ba lần trong ngày (khoảng 12:17, 14:00 và 19:05). sfhh R0 11–25 và sfhh R0 21–35 bị ngắt khi đang huấn luyện nên chạy lại từ đầu, cùng seed. Không mô hình nào đã xong bị huấn luyện lại.
- **Thời gian huấn luyện cao hơn ước tính.** Giao thức ước 0,73 giờ mỗi mô hình sfhh; hai mô hình đã xong mất 1,16 và 1,20 giờ.
