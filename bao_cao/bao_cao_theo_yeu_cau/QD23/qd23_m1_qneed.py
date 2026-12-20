"""QĐ23 Mục 1: bảng qneed(k) = ceil(pow*k) và tỉ lệ nguồn phải bắt, k = 1..15."""
import math

def qneed(k, pw):
    # giống jk8.py: số q nhỏ nhất với q/k >= pow (trừ 1e-12 để tránh sai số dấu phẩy động)
    return math.ceil(pw * k - 1e-12)

for pw in (0.3, 0.5, 1.0):
    print(f"\npow = {pw}")
    print("| k | " + " | ".join(str(k) for k in range(1, 16)) + " |")
    print("|---|" + "---|" * 15)
    print("| qneed | " + " | ".join(str(qneed(k, pw)) for k in range(1, 16)) + " |")
    print("| tỉ lệ phải bắt | " + " | ".join(f"{qneed(k, pw)/k:.2f}" for k in range(1, 16)) + " |")
