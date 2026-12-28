"""Dựng bộ lan truyền nhiều nguồn từ Digg 2009 (Lerman & Ghosh, ICWSM 2010; bản sao trong repo vwz/topolstm của Wang et al., ICDM 2017).
Chỉ dựng dữ liệu và đếm, không chạy phương pháp nào.
Cách dùng: python dung_digg.py <thư mục chứa graph.txt, train.txt, test.txt> <thư mục ra>
Quy ước (đổi thì phải ghi lại):
  - Cạnh "u v" trong graph.txt: u theo dõi v, nên tin đi từ v sang u.
  - Ảnh chụp = M người bầu đầu tiên của một tin (M = 20, 30, 40), nên số người nhiễm luôn bằng M và không làm lộ k.
  - Nguồn = người bầu khi chưa có ai mà họ theo dõi bầu TRƯỚC HẲN đó (trùng thời điểm không tính là lây). Theo cách chọn seed của Bakshy et al., WSDM 2011.
  - Người đăng tin không có mốc giờ trong bản sao này: coi là sớm nhất, luôn là nguồn.
  - Bỏ tin đã tăng vọt trước người thứ M (dấu hiệu lên trang nhất, khi đó người ta thấy tin không qua bạn bè). Tăng vọt = số phiếu trong 1 giờ sau, cộng 1,
    chia số phiếu trong 1 giờ trước, cộng 1, đạt lớn nhất và ít nhất bằng 3, với ít nhất 30 phiếu trong 1 giờ sau."""
import sys, os, json, hashlib
import numpy as np
VAO, RA = sys.argv[1], sys.argv[2]; os.makedirs(RA, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
E = np.loadtxt(os.path.join(VAO, "graph.txt"), dtype=np.int64, skiprows=1); E = E[E[:, 0] != E[:, 1]]; NN = int(E.max()) + 1
ma = np.unique(E[:, 0] * NN + E[:, 1]); u, v = ma // NN, ma % NN; ptr = np.searchsorted(u, np.arange(NN + 1)); fol = lambda a: v[ptr[a]:ptr[a + 1]]          # những người mà a theo dõi
C = []
for t in ("train.txt", "test.txt"):
    for i, l in enumerate(open(os.path.join(VAO, t))):
        p = l.split(); x = np.array(p[1:], dtype=np.int64); C.append((f"{t[:-4]}_{i}", np.r_[int(p[0]), x[0::2]], x[1::2]))
def nhay(x):
    x = x.astype(float); n = len(x); i = np.arange(n); sau = np.searchsorted(x, x + 3600) - i; r = (sau + 1) / (i - np.searchsorted(x, x - 3600) + 1); r[sau < 30] = 0
    j = int(np.argmax(r)); return j + 1 if r[j] >= 3 else 10 ** 9
buoc = [nhay(x) for _, _, x in C]; bang = {}
for M in (20, 30, 40):
    ra = []
    for (ten, ng, x), b in zip(C, buoc):
        if b < M: continue
        S = [int(a) for a in ng[:M]]; t = [None] + [int(a) for a in x[:M - 1]]; vt = {a: i for i, a in enumerate(S)}; gio = [-1] + t[1:]; canh = [(vt[a], vt[int(w)]) for a in S for w in fol(a) if int(w) in vt]
        co = {a for a, w in canh if gio[w] < gio[a]}; nguon = [i for i in range(M) if i not in co]; tl = {a for a, _ in canh}
        ra.append(dict(id=ten, k=len(nguon), lo_san=M - len(tl), nguoi=S, t=t, nguon=nguon, canh_theo_doi=canh))
    with open(os.path.join(RA, f"digg_M{M}.jsonl"), "w", encoding="utf-8") as f: f.writelines(json.dumps(r) + "\n" for r in ra)
    k = np.array([r["k"] for r in ra]); bang[M] = np.bincount(k, minlength=M + 1).tolist(); print(M, len(ra), bang[M][1:16], sha(os.path.join(RA, f"digg_M{M}.jsonl")))
json.dump(dict(sha_vao={t: sha(os.path.join(VAO, t)) for t in ("graph.txt", "train.txt", "test.txt")}, so_tin=len(C), so_chuoi_theo_k=bang), open(os.path.join(RA, "tom_tat.json"), "w"))
