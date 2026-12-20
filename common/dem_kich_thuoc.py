"""Hàm dùng chung (QĐ29): đếm kích thước tập dự đoán và phân vị conformal chuẩn.

Quy ước: tập dự đoán là top-m của một thứ tự nút trong tập nhiễm I.
Kích thước = số nút nhiễm thuộc tập dự đoán = min(m, |I|) — chỉ đúng khi mọi nguồn thuộc I (assert bắt buộc).
"""
import numpy as np


def kiem_tra_nguon_trong_vung(nguon, vung_nhiem):
    """Assert 'nguồn ⊂ vùng đếm'. nguon, vung_nhiem: mảng chỉ số nút."""
    ok = np.isin(np.asarray(nguon), np.asarray(vung_nhiem)).all()
    assert ok, "có nguồn nằm ngoài vùng nhiễm: không dùng được cách đếm min(m, |I|)"
    return True


def kich_thuoc(m, n_nhiem):
    """Kích thước tập top-m: min(m, |I|); m có thể là +inf (tập = toàn bộ I). Hỗ trợ mảng."""
    m = np.maximum(np.asarray(m, float), 0.0)
    n = np.asarray(n_nhiem, float)
    out = np.minimum(m, n)
    assert np.all(out >= 0) and np.all(out <= n)
    return out


def phan_vi_conformal(diem, alpha):
    """Ngưỡng conformal chuẩn: phần tử thứ r = ceil((n+1)(1-alpha)) của điểm đã sắp; +inf nếu r > n (kể cả n = 0)."""
    z = np.sort(np.asarray(diem, float)); n = len(z)
    if n == 0:
        return np.inf
    r = int(np.ceil((n + 1) * (1 - alpha) - 1e-12))
    return np.inf if r > n else z[r - 1]


def kiem_tra_tap_mau(S):
    """Assert cho cả bộ mẫu [(vùng nhiễm, nguồn), ...]: mọi nguồn thuộc vùng nhiễm. Trả về số mẫu đã kiểm."""
    bad = sum(1 for inf, src in S if not np.isin(np.asarray(src), np.asarray(inf)).all())
    assert bad == 0, f"{bad}/{len(S)} mẫu có nguồn nằm ngoài vùng nhiễm"
    return len(S)


if __name__ == "__main__":
    assert phan_vi_conformal([1, 2, 3, 4, 5], 0.1) == np.inf          # n = 5, alpha = 0,1: r = 6 > 5
    assert phan_vi_conformal(range(1, 20), 0.1) == 18                  # n = 19: r = 18
    assert kich_thuoc(np.inf, 30) == 30 and kich_thuoc(5, 30) == 5
    kiem_tra_nguon_trong_vung([3, 7], [1, 3, 5, 7])
    print("kiểm tra ok")
