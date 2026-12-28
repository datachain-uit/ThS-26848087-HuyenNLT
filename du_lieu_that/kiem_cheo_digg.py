"""Kiểm chéo bộ Digg do dung_digg.py dựng, bằng cách tính viết riêng (không gọi hàm nào của dung_digg.py), rồi ghi MANIFEST_DIGG.json.
Kiểm từng chuỗi: người bầu và mốc giờ trùng tệp gốc, không ai lặp, giờ không giảm; nguồn tính lại từ định nghĩa; tin bị bỏ đúng là tin tăng vọt trước người thứ M.
Chỉ đếm, không chạy phương pháp nào. Chạy: python kiem_cheo_digg.py <thư mục chứa graph.txt, train.txt, test.txt> <thư mục chứa digg_M*.jsonl>"""
import os, sys, json, hashlib, collections
import numpy as np

VAO, RA = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# cạnh "u v": u theo dõi v. Mã hóa thành một số nguyên, tra bằng tìm nhị phân
E = np.loadtxt(os.path.join(VAO, "graph.txt"), dtype=np.int64, skiprows=1); GOC = 1 << 32; MA = np.unique(E[:, 0] * GOC + E[:, 1]); del E
theo_doi = lambda u, v: MA[np.minimum(np.searchsorted(MA, u * GOC + v), len(MA) - 1)] == u * GOC + v
TIN = {}
for t in ("train", "test"):
    with open(os.path.join(VAO, t + ".txt")) as f:
        for i, l in enumerate(f):
            p = [int(x) for x in l.split()]; TIN[f"{t}_{i}"] = ([p[0]] + p[1::2], p[2::2])


def vot(gio):
    """Vị trí (1 là phiếu đầu sau người đăng) có tỉ số phiếu 1 giờ sau / 1 giờ trước lớn nhất, đếm bằng vòng lặp thường."""
    tot, vt, n = -1.0, None, len(gio); a = b = 0
    for i in range(n):
        while a < n and gio[a] < gio[i] - 3600: a += 1
        b = max(b, i)
        while b < n and gio[b] < gio[i] + 3600: b += 1
        sau, truoc = b - i, i - a; r = (sau + 1) / (truoc + 1) if sau >= 30 else 0.0
        if r > tot: tot, vt = r, i + 1
    return vt if tot >= 3 else None


VOT = {t: vot(g) for t, (_, g) in TIN.items()}; loi, bang, chac = [], {}, {}
for M in (20, 30, 40):
    dem = collections.Counter(); thay = set(); ti = []
    for l in open(os.path.join(RA, f"digg_M{M}.jsonl"), encoding="utf-8"):
        r = json.loads(l); ng, gio = TIN[r["id"]]; S = np.array(ng[:M], np.int64); t = np.array([-1] + gio[: M - 1], np.int64); thay.add(r["id"])
        W = theo_doi(S[:, None], S[None, :]) & ~np.eye(M, dtype=bool); nguon = np.nonzero(~(W & (t[None, :] < t[:, None])).any(1))[0].tolist(); san = int((~W.any(1)).sum())
        ok = r["nguoi"] == S.tolist() and r["t"][1:] == gio[: M - 1] and len(set(S.tolist())) == M and (np.diff(t) >= 0).all() and r["nguon"] == nguon and r["k"] == len(nguon) and r["lo_san"] == san and 0 in nguon; loi += [] if ok else [f"M{M} {r['id']}"]; dem[len(nguon)] += 1; ti.append(san / len(nguon))
    dung = {i for i, (ng, _) in TIN.items() if VOT[i] is None or VOT[i] >= M}; loi += [f"M{M} bỏ sai {x}" for x in sorted(thay ^ dung)[:5]]; bang[M] = {k: dem[k] for k in range(1, 16)}; chac[M] = round(float(np.mean(ti)), 3); print(f"M = {M}: {sum(dem.values())} chuỗi, k = 1..15: {list(bang[M].values())}; tỉ lệ nguồn chắc chắn trung bình {chac[M]}", flush=True)
print(f"Lỗi: {len(loi)}", loi[:5])
json.dump(dict(ghi_chu="Dựng từ bản sao trong repo vwz/topolstm (commit 518b7894). Chỉ để kiểm quy trình dựng; kết quả chính thức phải dùng bản gốc (QĐ39).", so_tin=len(TIN), so_canh=len(MA), kiem_cheo_so_loi=len(loi), sha256_vao={t: sha(os.path.join(VAO, t)) for t in ("graph.txt", "train.txt", "test.txt")}, sha256_ra={f"digg_M{M}.jsonl": sha(os.path.join(RA, f"digg_M{M}.jsonl")) for M in bang}, so_chuoi={M: sum(1 for _ in open(os.path.join(RA, f"digg_M{M}.jsonl"))) for M in bang}, so_chuoi_theo_k_1_den_15=bang, M20_k_1_den_8=sum(bang[20][k] for k in range(1, 9)), ti_le_nguon_chac_chan_trung_binh=chac), open(os.path.join(HERE, "MANIFEST_DIGG.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
sys.exit(bool(loi))
