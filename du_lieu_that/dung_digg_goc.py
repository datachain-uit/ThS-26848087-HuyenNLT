"""Dựng bộ lan truyền nhiều nguồn từ Digg 2009 bản gốc (Lerman & Ghosh, ICWSM 2010), lấy qua Netzschleuder digg_votes (từ trang của Lerman, bản lưu 26/11/2013).
Chỉ dựng dữ liệu và đếm, không chạy phương pháp nào. Dữ liệu chỉ dùng cho nghiên cứu, không đưa lên repo.
Cách dùng: python dung_digg_goc.py <thư mục chứa votes.csv.zip, friends.csv.zip> <thư mục ra> [<thư mục bản sao topolstm để đối chiếu>]
Quy ước như dung_digg.py (M người bầu đầu; nguồn = người bầu khi chưa ai họ theo dõi bầu trước hẳn đó; bỏ tin tăng vọt trước người thứ M). Khác hai điểm vì bản gốc có thêm thông tin:
  - Người đăng tin có mốc giờ, là người bầu đầu tiên.
  - Mỗi liên kết có ngày tạo. Bản "tinh": dùng mọi liên kết như bản sao. Bản "theo_gio": chỉ tính liên kết đã có khi người sau bầu (ngày tạo 0 = không rõ, coi như đã có)."""
import sys, os, json, zipfile, hashlib
import numpy as np, pandas as pd
VAO, RA = sys.argv[1], sys.argv[2]; os.makedirs(RA, exist_ok=True); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def doc(ten, tep): return pd.read_csv(zipfile.ZipFile(os.path.join(VAO, ten + ".csv.zip")).open(tep), skipinitialspace=True).rename(columns=lambda c: c.strip("# "))
nv, ev, nf, ef = doc("votes", "nodes.csv"), doc("votes", "edges.csv"), doc("friends", "nodes.csv"), doc("friends", "edges.csv")
la = nv.is_user.to_numpy().astype(bool); idv = nv.id.to_numpy(); s, t = ev.source.to_numpy(), ev.target.to_numpy(); dao = ~la[s]; s, t = np.where(dao, t, s), np.where(dao, s, t); assert la[s].all() and not la[t].any()
ng, tin, gio = idv[s], idv[t], ev.time.to_numpy(); idf = nf.id.to_numpy(); a, b, mt, tl = idf[ef.source.to_numpy()], idf[ef.target.to_numpy()], ef.mutual.to_numpy(), ef.time.to_numpy()
so = dict(tin=len(np.unique(tin)), luot_bau=len(ng), nguoi_bau=len(np.unique(ng)), lien_ket=len(a)); assert so == dict(tin=3553, luot_bau=3018197, nguoi_bau=139409, lien_ket=1731658), so
W = int(max(a.max(), b.max(), ng.max())) + 1; bau = np.unique(ng); mc = mt == 0; ma, mb = a * W + b, b * W + a
so.update(mot_chieu=int(mc.sum()), mot_chieu_cot1_co_bau=float(np.isin(a[mc], bau).mean()), mot_chieu_cot2_co_bau=float(np.isin(b[mc], bau).mean()), hai_chieu=int((~mc).sum()), hai_chieu_co_dong_nguoc=float(np.isin(mb[~mc], ma).mean()), khong_ro_ngay=int((tl == 0).sum())); print(json.dumps(so, ensure_ascii=False), flush=True)
u, v, w = np.r_[a, b[~mc]], np.r_[b, a[~mc]], np.r_[tl, tl[~mc]]; g = u != v; u, v, w = u[g], v[g], w[g]; o = np.lexsort((w, v, u)); u, v, w = u[o], v[o], w[o]; g = np.r_[True, (u[1:] != u[:-1]) | (v[1:] != v[:-1])]; u, v, w = u[g], v[g], w[g]; ptr = np.searchsorted(u, np.arange(W + 1))          # a theo dõi b; liên kết hai chiều tính cả hai chiều; giữ ngày sớm nhất
o = np.lexsort((np.arange(len(ng)), gio, tin)); ng, tin, gio = ng[o], tin[o], gio[o]; C = []
for i, j in zip(*(lambda c: (c, np.r_[c[1:], len(tin)]))(np.r_[0, np.nonzero(np.diff(tin))[0] + 1])):
    x, y = ng[i:j], gio[i:j]; _, d = np.unique(x, return_index=True); d.sort(); C.append((int(tin[i]), x[d], y[d]))          # người bầu lặp: giữ lượt đầu
def nhay(x):
    x = x.astype(float); n = len(x); i = np.arange(n); sau = np.searchsorted(x, x + 3600) - i; r = (sau + 1) / (i - np.searchsorted(x, x - 3600) + 1); r[sau < 30] = 0
    j = int(np.argmax(r)); return j + 1 if r[j] >= 3 else 10 ** 9
buoc = [nhay(y[1:]) for _, _, y in C]; bang = {}
for M in (20, 30, 40):
    for ban in ("tinh", "theo_gio"):
        ra = []
        for (ten, x, y), q in zip(C, buoc):
            if q < M or len(x) < M: continue
            S = x[:M]; t = y[:M].tolist(); gt = [-1] + t[1:]; vt = {int(p): i for i, p in enumerate(S)}; canh, lay = [], set()
            for i, p in enumerate(S):
                for z in range(ptr[p], ptr[p + 1]):
                    j = vt.get(int(v[z]))
                    if j is None or (ban == "theo_gio" and w[z] > t[-1]): continue
                    canh.append((i, j))
                    if gt[j] < gt[i] and (ban == "tinh" or w[z] <= t[i]): lay.add(i)
            nguon = [i for i in range(M) if i not in lay]; ra.append(dict(id=ten, k=len(nguon), lo_san=M - len({i for i, _ in canh}), nguoi=S.tolist(), t=t, nguon=nguon, canh_theo_doi=canh))
        f = os.path.join(RA, f"digg_goc_M{M}_{ban}.jsonl"); open(f, "w", encoding="utf-8", newline="\n").writelines(json.dumps(r) + "\n" for r in ra); k = np.array([r["k"] for r in ra]); l = np.array([r["lo_san"] for r in ra]); K8 = (k >= 1) & (k <= 8); T = pd.crosstab(l[K8], k[K8])
        bang[f"M{M}_{ban}"] = dict(so_chuoi=len(ra), theo_k=np.bincount(k, minlength=M + 1)[1:16].tolist(), so_muc_k_tu_100=int((np.bincount(k) >= 100).sum()), k1_8=int(K8.sum()), nguon_chac_chan=float((l / k).mean()), tuong_quan_hang=float(pd.Series(l).corr(pd.Series(k), method="spearman")), doan_dung_k_nhieu_nhat_k1_8=float(T.max(1).sum() / K8.sum()), sha256=sha(f)); print(f"M{M}_{ban}", json.dumps(bang[f"M{M}_{ban}"], ensure_ascii=False), flush=True)
kt = {}
if len(sys.argv) > 3:          # đối chiếu với bản sao: ghép tin theo dãy mốc giờ, suy ra ánh xạ người dùng rồi so liên kết
    D = sys.argv[3]; G = {}; 
    for n, (ten, x, y) in enumerate(C): G.setdefault((int(y[1]), int(y[-1])), []).append(n)
    TC = [np.array(l.split(), dtype=np.int64) for f in ("train.txt", "test.txt") for l in open(os.path.join(D, f))]; vi = {}
    for n, (ten, x, y) in enumerate(C):
        for z in set(y.tolist()): vi.setdefault(z, set()).add(n)
    khop = mt_ = lech = 0; anh = {}; goc_dau = 0
    for p in TC:
        r, h = p[1::2], p[2::2]; c = None
        for z in h.tolist():
            c = vi.get(z, set()) if c is None else c & vi.get(z, set())
            if len(c) <= 1: break
        if not c: mt_ += 1; continue
        n = min(c); _, x, y = C[n]; khop += 1; dem = dict(zip(*np.unique(y, return_counts=True))); cho = dict(zip(y.tolist(), x.tolist()))
        for q, z in zip(r.tolist(), h.tolist()):
            if dem.get(z) == 1:
                if anh.setdefault(q, cho[z]) != cho[z]: lech += 1
        anh.setdefault(("goc", int(p[0])), []).append(int(x[0]))
    dung = [(anh[k_[1]], z) for k_, L in anh.items() if isinstance(k_, tuple) and k_[1] in anh for z in L]; E = np.loadtxt(os.path.join(D, "graph.txt"), dtype=np.int64, skiprows=1); m = np.array([anh.get(i, -1) if not isinstance(anh.get(i, -1), list) else -1 for i in range(int(E.max()) + 1)]); e = m[E]; e = e[(e >= 0).all(1) & (e[:, 0] != e[:, 1])]; key = u * W + v
    kt = dict(tin_ghep_duoc=khop, tin_khong_ghep=mt_, nguoi_anh_xa=sum(not isinstance(i, tuple) for i in anh), anh_xa_mau_thuan=lech, nguoi_dang_la_nguoi_bau_dau=float(np.mean([p == q for p, q in dung])), so_lan_so=len(dung), lien_ket_so_duoc=len(e), lien_ket_co_trong_ban_goc=float(np.isin(e[:, 0] * W + e[:, 1], key).mean())); print("đối chiếu", json.dumps(kt, ensure_ascii=False))
json.dump(dict(sha_vao={f: sha(os.path.join(VAO, f)) for f in ("votes.csv.zip", "friends.csv.zip")}, kiem=so, bang=bang, doi_chieu_topolstm=kt), open(os.path.join(RA, "MANIFEST_DIGG_GOC.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
