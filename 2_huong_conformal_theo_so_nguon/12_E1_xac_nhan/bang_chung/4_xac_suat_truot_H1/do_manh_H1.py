"""Độ mạnh của tiêu chí H1 trong E1: xác suất một phương pháp HỢP LỆ vẫn trượt H1 do nhiễu.
Mô hình: một điểm số vô hướng liên tục, split conformal theo k, mỗi thế giới có 320 mẫu/k (160 hiệu chỉnh, 160 kiểm tra), chia lại B lần.
Phủ của mỗi cặp (thiết lập, k) được coi là độc lập. Đây là phép tính thiết kế, không dùng dữ liệu nào. Chạy: python do_manh_H1.py"""
import numpy as np
from scipy.stats import t as tdist

N, ALPHA, J, NGUONG = 320, 0.10, 13 * 3 * 15, 0.89            # J = 13 cấu hình × 3 mức pow × 15 giá trị k


def the_gioi(r, nw, B, du):
    """Phủ trung bình của từng thế giới. du = số bậc cộng thêm vào thứ hạng phân vị, để mô phỏng phủ dư."""
    n = N // 2; rk = int(np.ceil((n + 1) * (1 - ALPHA))) + du; out = np.empty(nw)
    for w in range(nw):
        s = r.random(N); c = 0.0
        for _ in range(B):
            p = r.permutation(N); q = np.partition(s[p[:n]], rk - 1)[rk - 1]; c += (s[p[n:]] <= q).mean()
        out[w] = c / B
    return out


if __name__ == "__main__":
    r = np.random.default_rng(51000); print(f"Số cặp (thiết lập, k): {J}\n| B | Số thế giới | Phủ thật | SD giữa thế giới | P(một cặp đạt) | P(mọi cặp đạt) | Chi phí tương đối |\n|" + "---|" * 7)
    for du in (0, 1):
        for B, Ws in ((5, (30, 60)), (10, (30, 40)), (20, (20, 30))):
            x = the_gioi(r, 20000, B, du)
            for W in Ws:
                y = r.choice(x, (400000, W)); p = (y.mean(1) - tdist.ppf(0.975, W - 1) * y.std(1, ddof=1) / W ** 0.5 >= NGUONG).mean()
                print(f"| {B} | {W} | {x.mean():.4f} | {x.std():.4f} | {p:.5f} | {p ** J:.3f} | {B * W / 600:.2f} |".replace(".", ","), flush=True)
