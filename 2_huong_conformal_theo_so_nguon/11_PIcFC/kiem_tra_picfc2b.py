"""KT1b: lối tắt của fcport2.py so với tính trực tiếp trên các bài có điểm hòa chính xác. Giao thức: GIAO_THUC_KT1B_HOA_CHINH_XAC.md.
Bản tham chiếu, cách gọi fcport2.py và cách đếm điểm hòa lấy nguyên từ kiem_tra_picfc2.py (không sửa tệp đó).
Chạy chính thức (chỉ sau khi giao thức và script đã push): python kiem_tra_picfc2b.py
Chạy thử (seed 1–99, không tính kết quả): python kiem_tra_picfc2b.py --thu
Tùy chọn: --bo_sung chạy thêm 200 bài với gốc 61002, chỉ dùng khi lượt chính có dưới 200 bài hòa."""
import os, sys, json, time, hashlib, subprocess
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); av, sys.argv = sys.argv, sys.argv[:1]
import kiem_tra_picfc2 as KT  # noqa: E402
sys.argv = av; F = KT.F; THU, BS = "--thu" in sys.argv, "--bo_sung" in sys.argv; RES = os.path.join(HERE, "results"); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16]
TEP = os.path.join(RES, f"kiem_tra2b_kt1b{'_thu' if THU else ''}.jsonl"); SO, CAN = 400, 200


def bai(seed):
    """F là bội 1/q (q = 2, 4, 8), w là bội 1/s và lưới θ là bội của buoc (s, 1/buoc thuộc {1, 2, 4, 8}), nên F, w, θ đều là bội 1/8. Mọi tích θ·w·F là bội 2^−9, giữ đúng sau khi lượng tử hóa: hai giá trị bằng nhau thì bằng nhau tuyệt đối.
    Seed chẵn dùng bậc thô (s, 1/buoc ≤ 2) để có nhiều điểm hòa; seed chia hết cho 4 dùng nhóm nhỏ (5–12 điểm)."""
    r = np.random.default_rng(seed); K = int(r.integers(3, 6)); nk = r.integers(5, 13, K) if seed % 4 == 0 else r.integers(15, 31, K); k = r.permutation(np.repeat(np.arange(1, K + 1), nk)); n = len(k); tho = seed % 2 == 0
    nI = r.integers(5, 31, n + 1); M = int(nI.max()) + 1; m = np.arange(M)[None, None, :]; q = int(r.choice([2, 4] if tho else [2, 4, 8])); s = int(r.choice([1, 2] if tho else [2, 4, 8])); buoc = float(r.choice([0.5, 1.0] if tho else [0.125, 0.25, 0.5]))
    a = np.exp(r.normal(-1.2, 0.35, (n + 1, K)) + np.linspace(-0.5, 0.5, K)[None, :]); Fm = np.round(np.minimum(m / nI[:, None, None], 1.0) ** a[:, :, None] * q) / q; Fm[np.broadcast_to(m >= nI[:, None, None], Fm.shape)] = 1.0; Fm[:, :, 0] = 0.0
    w = np.maximum(np.round(np.exp(r.normal(0, 0.5, (n + 1, K))) * s), 1) / s; u = r.random(n); d = np.array([max(1, int(np.argmax(Fm[i, k[i] - 1] >= u[i]))) for i in range(n)])
    luoi = np.arange(193) * buoc; g0 = tuple(int(v) for v in np.round(r.integers(2, 25, K) / buoc)); S = np.minimum(np.arange(M)[None, :], nI[:, None]).astype(float); G = w[:, :, None] * Fm
    assert all(np.array_equal(x * c, np.round(x * c)) for x, c in ((Fm, 8), (w, 8), (luoi, 8), (G, 64)))                                  # bội chính xác của lũy thừa âm của 2
    return dict(K=K, G=G[:-1], S=S[:-1], d=d, k=k, Gx=G[-1], Sx=S[-1], nIx=int(nI[-1]), luoi=luoi, g0=g0, loai="hoa_dung")


def mot(seed):
    b = bai(seed); t = time.time(); fc = KT.chay_fc(b); tc = [KT.tc_tap(b, j) for j in range(b["K"])]; co = [max(v, default=0) for v in tc]
    return dict(seed=int(seed), K=b["K"], n=len(b["k"]), nIx=b["nIx"], hoa=KT.so_hoa(b), la_max=max(len(v[2]) for v in fc), lech_tap=sum(a[0] != v for a, v in zip(fc, tc)), lech_max=sum(a[1] != v for a, v in zip(fc, co)), lech_m=int(max(a[1] for a in fc) != max(co)), m_x=int(max(co)), thung=sum(v != list(range(1, c + 1)) for v, c in zip(tc, co)), giay=round(time.time() - t, 2))


def main():
    seeds = range(1, 100) if THU else [(61002 if BS else 61001) * 10000 + i for i in range(200 if BS else SO)]; cu = {json.loads(l)["seed"] for l in open(TEP, encoding="utf-8")} if os.path.exists(TEP) else set()
    with open(TEP, "a", encoding="utf-8", newline="\n") as f:
        for i, s in enumerate([s for s in seeds if s not in cu]):
            f.write(json.dumps(mot(s)) + "\n"); f.flush(); (i + 1) % 50 == 0 and print(i + 1, flush=True)
    A = [json.loads(l) for l in open(TEP, encoding="utf-8")]; dem = lambda c: sum(x[c] > 0 for x in A); hoa, nhieu, lech = dem("hoa"), sum(x["la_max"] > 1 for x in A), sum(x["lech_tap"] + x["lech_max"] + x["lech_m"] > 0 for x in A)
    ket = "chạy thử, không tính kết quả" if THU else "KHÔNG ĐẠT" if lech else "chưa đủ bài" if len(A) < SO else f"chưa đủ {CAN} bài hòa hoặc 100 bài có > 1 lá" if hoa < CAN or nhieu < 100 else "ĐẠT"
    cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip() or "không rõ"
    L = ["# Kết quả KT1b: lối tắt so với tính trực tiếp trên bài có hòa chính xác" + (" (CHẠY THỬ)" if THU else ""), "", f"Sinh tự động bởi `kiem_tra_picfc2b.py`, commit {cm}. SHA: giao thức {sha('GIAO_THUC_KT1B_HOA_CHINH_XAC.md')}; script {sha('kiem_tra_picfc2b.py')}; kiem_tra_picfc2.py {sha('kiem_tra_picfc2.py')}; fcport2.py {sha('fcport2.py')}.", "", f"**KT1b: {ket}.** {len(A)} bài, {lech} bài lệch.", "", "| Đại lượng | Số bài |", "|---|---|"]
    L += [f"| {t} | {v} |" for t, v in (("Có điểm hòa tại θ khởi đầu", hoa), ("Có ≥ 5% số điểm hòa tại θ khởi đầu", sum(x["hoa"] >= 0.05 * x["n"] for x in A)), ("Lệch tập d̃ được nhận", dem("lech_tap")), ("Lệch d̃ lớn nhất theo k̃", dem("lech_max")), ("Lệch m(x)", dem("lech_m")), ("Có > 1 lá", nhieu), ("Có m(x) < \\|I\\|", sum(x["m_x"] < x["nIx"] for x in A)), ("Có tập nhận không liền khối", dem("thung")))]
    L += ["", f"Thời gian tính: {sum(x['giay'] for x in A) / 60:.1f} phút.".replace(".", ",", 1)]; open(os.path.join(RES if THU else HERE, f"KIEM_TRA_PIcFC2_KT1B{'_thu' if THU else ''}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
