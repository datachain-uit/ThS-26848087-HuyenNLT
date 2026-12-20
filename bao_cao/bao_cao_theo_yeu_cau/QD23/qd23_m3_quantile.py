"""QĐ23 Mục 3: so sánh hai quy ước tính ngưỡng conformal.
  (a) kiểu tác giả: cpquantile(z, (1-a)(1+1/n)) -> phần tử thứ ceil(tau*n), chỉ số vượt n thì trả phần tử lớn nhất
  (b) kiểu đúng (jk5.py / qconf): phần tử thứ r = ceil((1-a)(n+1)), r > n -> +inf
"""
import math
import numpy as np

def q_author(z, a):
    z = np.sort(np.asarray(z)); n = len(z)
    tau = (1 - a) * (1 + 1 / n)
    idx = math.ceil(tau * n)            # không trừ epsilon, như code gốc
    return z[min(idx, n) - 1], idx

def q_correct(z, a):
    z = np.sort(np.asarray(z)); n = len(z)
    r = math.ceil((1 - a) * (n + 1) - 1e-12)
    return (z[r - 1] if r <= n else math.inf), r

rng = np.random.default_rng(2026)

print("== Ví dụ 1: n = 20, a = 0.10 (hai cách trùng nhau)")
z = rng.integers(1, 40, size=20)
print("độ sâu (đã sắp):", sorted(z.tolist()))
print("tác giả: (ngưỡng, chỉ số) =", q_author(z, 0.10))
print("đúng   : (ngưỡng, chỉ số) =", q_correct(z, 0.10))

print("\n== Ví dụ 2: n = 5, a = 0.10 (r > n)")
z = rng.integers(1, 40, size=5)
print("độ sâu (đã sắp):", sorted(z.tolist()))
print("tác giả:", q_author(z, 0.10), " <- trả phần tử lớn nhất")
print("đúng   :", q_correct(z, 0.10), " <- +inf (cả đồ thị)")

print("\n== Ví dụ 3: sai số dấu phẩy động")
for a in (0.10, 0.05, 0.02):
    bad = [n for n in range(1, 301)
           if math.ceil((1 - a) * (1 + 1 / n) * n) != math.ceil((1 - a) * (n + 1) - 1e-12)]
    print(f"a = {a}: các n ≤ 300 mà hai cách lệch chỉ số: {bad[:15]}{' ...' if len(bad) > 15 else ''} (tổng {len(bad)})")
n = 29
print(f"n = {n}, a = 0.10: (1-a)(1+1/n)*n = {repr((1-0.10)*(1+1/n)*n)};  (1-a)(n+1) = {repr((1-0.10)*(n+1))}")

print("\n== Ngưỡng nhóm nhỏ: n lớn nhất mà r > n")
for a in (0.10, 0.05, 0.02):
    nmax = max(n for n in range(1, 500) if math.ceil((1 - a) * (n + 1) - 1e-12) > n)
    print(f"a = {a}: r > n khi n ≤ {nmax}")
