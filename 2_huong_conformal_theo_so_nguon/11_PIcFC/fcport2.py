# FC-KEQ bản 2. Khác fcport.py ở hai chỗ (giao thức: GIAO_THUC_DOT5_NGUONG.md):
# (1) Ngưỡng: r_j = ⌈N_j(1−α)⌉ thay cho ⌈(N_j+1)(1−α)⌉; N_j là số điểm nhóm j trong đa tập đưa vào Θ (nhóm k̃ đã gồm điểm kiểm tra).
#     Áp dụng cho mọi nhóm nên Θ vẫn đối xứng. nguong="cu" giữ mức của fcport.py (chỉ dùng để tách ảnh hưởng của (2)).
# (2) Số học chính xác: G làm tròn về bội 2^−20, lưới θ về bội của một lũy thừa của 2, rồi tính bằng số nguyên int64
#     (assert mọi tổng < 2^62). Tổng Σ_k θ_k G_k − S vì vậy không phụ thuộc thứ tự cộng hay số luồng: mọi bước dùng đúng một hàm m(x; θ).
#     fcport.py tính tổng này ở float32 theo hai thứ tự khác nhau, nên khi hai độ sâu hòa nhau số đếm phủ có thể lệch giữa hai bước.
import numpy as np

K, ALPHA = 15, 0.10
U2 = np.linspace(-10.0, 6.0, 193)


def grid2(th0):
    return np.concatenate([[0.0], float(np.max(th0)) * np.exp(U2)])


def _idx_of(S, v):
    return int(np.argmin(np.abs(np.log(np.maximum(S, 1e-300)) - np.log(max(v, 1e-300))))) if v > 0 else 0


def rneed(n, a=ALPHA, nguong="toi_thieu"):
    """Số điểm phải phủ trong nhóm có n điểm của đa tập. Mức tối thiểu ⌈n(1−α)⌉: điểm kiểm tra không được phủ thì số điểm không phủ
    ≤ ⌊αn⌋ nên p ≤ α và bị bác bỏ."""
    return int(np.ceil((n + (nguong == "cu")) * (1 - a) - 1e-12))


BG = 20                                      # G làm tròn về bội 2^−BG
BT = 28                                      # θ có BT bit tính từ giá trị lớn nhất của lưới


def luong_tu(G, S, luoi):
    """Đưa (G, S, lưới θ) về số nguyên int64 sao cho θ·G − S giữ đúng tỉ lệ: G·2^BG, θ/đv, S·2^BG/đv, đv là lũy thừa của 2."""
    dv = 2.0 ** (np.ceil(np.log2(float(np.max(luoi)))) - BT)
    Gn = np.round(np.asarray(G, float) * 2.0 ** BG); Ln = np.round(np.asarray(luoi, float) / dv); Sn = np.asarray(S, float) * (2.0 ** BG / dv)
    assert np.array_equal(Sn, np.round(Sn)), "S phải là số nguyên sau khi đổi đơn vị"
    assert max(np.abs(Gn).max(), Ln.max(), np.abs(Sn).max()) < 2.0 ** 53, "giá trị không biểu diễn đúng trong float64 trước khi đổi sang int64"
    assert Gn.shape[-2] * max(np.abs(Gn).max(), 1.0) * Ln.max() + np.abs(Sn).max() < 2.0 ** 62, "tràn int64"
    return Gn.astype(np.int64), Sn.astype(np.int64), Ln.astype(np.int64)


def am(V):
    return V.shape[-1] - 1 - np.argmax(V[..., ::-1], axis=-1)


class Tens:
    """G[i,k,m] = w_ik F_ik(m); S[i,m] = min(m, nI_i); d, k."""
    def __init__(self, G, S, d, k):
        self.G, self.S, self.d, self.k = G, S, d, k; self.n = len(k)


C_SC = np.array([1.0], np.float32)

class FC:
    def __init__(self, Tcal, th0, a=ALPHA, S=None, CS=C_SC, sweeps=4, eta=0.5, repair=False, score="scale", nguong="toi_thieu"):
        self.S64 = grid2(th0) if S is None else np.asarray(S, float)
        self.nguong = nguong; self.NG = len(self.S64)
        Gq, Sq, self.L = luong_tu(Tcal.G, Tcal.S, self.S64)        # L: lưới θ dạng số nguyên
        assert len(CS) == 1 and CS[0] == 1.0; self.CS = np.ones(1, np.int64); self.NC = 1; self.a = a; self.eta = eta
        self.sched = [(j, 0) for _ in range(sweeps) for j in range(K)] + ([(j, 1) for j in range(K)] if repair else [])
        self.repair, self.score = repair, score
        self.Gg = [Gq[Tcal.k == j + 1] for j in range(K)]
        self.Sg = [Sq[Tcal.k == j + 1] for j in range(K)]
        self.dg = [Tcal.d[Tcal.k == j + 1] for j in range(K)]
        self.ng = [len(d) for d in self.dg]
        self.gi0 = tuple(int(_idx_of(self.S64, v)) for v in th0)
        self.base, self.mc, self.mbr, self.mtr, self.me, self.mco = {}, {}, {}, {}, {}, {}
        self.nleaf = []

    # ---------------- đại lượng chỉ phụ thuộc tập hiệu chỉnh (memo)
    def _base(self, j, key, gi):
        b = self.base.get(key)
        if b is None:
            t = self.L[list(gi)].copy(); t[j] = 0.0
            if len(self.base) > 256:                 # giới hạn bộ nhớ: base chỉ cần cho vài phép thử liên tiếp
                self.base.clear()
            b = self.base[key] = np.einsum("ikm,k->im", self.Gg[j], t) - self.Sg[j]
        return b

    def c(self, j, gi, g):
        key = (j,) + gi[:j] + gi[j + 1:]
        kk = key + (g,)
        v = self.mc.get(kk)
        if v is None:
            b = self._base(j, key, gi)
            v = self.mc[kk] = int((self.dg[j] <= am(b + self.L[g] * self.Gg[j][:, j, :])).sum())
        return v

    def br_cal(self, j, gi):                 # = coord_idx2 trên nhóm j của tập hiệu chỉnh (không có điểm test)
        key = (j,) + gi[:j] + gi[j + 1:]
        v = self.mbr.get(key)
        if v is None:
            n = self.ng[j]; r = rneed(n, self.a, self.nguong); NG = self.NG
            if r > n or self.c(j, gi, NG - 1) < r:
                v = NG
            elif self.c(j, gi, 0) >= r:
                v = 0
            else:
                lo, hi = 0, NG - 1
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    if self.c(j, gi, mid) >= r:
                        hi = mid
                    else:
                        lo = mid
                v = hi
            self.mbr[key] = v
        return v

    def _upd(self, gi, j, br):
        br = min(br, self.NG - 1)
        new = int(np.round((1 - self.eta) * gi[j] + self.eta * br))
        return gi[:j] + (new,) + gi[j + 1:]

    def advance(self, step, gi, kt):         # chạy các bước tất định (j ≠ k̃) tới lần cập nhật k̃ kế tiếp
        key = (step, kt) + gi
        v = self.mtr.get(key)
        if v is None:
            s, g = step, gi
            while s < len(self.sched) and self.sched[s][0] != kt:
                j, rep = self.sched[s]
                if not rep:
                    g = self._upd(g, j, self.br_cal(j, g))
                elif self.c(j, g, g[j]) < rneed(self.ng[j], self.a, self.nguong):        # sửa khả thi: chỉ nâng nhóm đang thiếu phủ
                    g = g[:j] + (min(self.br_cal(j, g), self.NG - 1),) + g[j + 1:]
                s += 1
            v = self.mtr[key] = (s, g)
        return v

    def escores_cal(self, j, gi):
        key = (j,) + gi
        e = self.me.get(key)
        if e is None:
            A = np.einsum("ikm,k->im", self.Gg[j], self.L[list(gi)])
            m = am(self.CS[None, :, None] * A[:, None, :] - self.Sg[j][:, None, :])      # n x NC
            cov = self.dg[j][:, None] <= m
            e = self.me[key] = np.where(cov.any(1), cov.argmax(1), self.NC)
        return e

    def escores_coord(self, j, gi):          # e_i = min{g : d_i ≤ m(x_i; θ̂_{−j}, S_g)} (NG nếu không bao giờ)
        key = (j,) + gi[:j] + gi[j + 1:]
        e = self.mco.get(key)
        if e is None:
            b = self._base(j, key, gi)
            cov = np.empty((self.ng[j], self.NG), bool)
            for s in range(0, self.NG, 49):
                V = b[:, None, :] + self.L[None, s:s + 49, None] * self.Gg[j][:, j, None, :]
                cov[:, s:s + 49] = self.dg[j][:, None] <= am(V)
            e = self.mco[key] = np.where(cov.any(1), cov.argmax(1), self.NG)
        return e

    # ---------------- FC cho một điểm test, một ứng viên k̃ (0..K−1): d̃ lớn nhất được nhận (0 nếu không có)
    def one(self, Gx, Sx, nIx, kt, la=None):   # la: nếu là list, ghi thêm (chỉ số lưới θ̂, lo, hi, d̃ lớn nhất được nhận trong lá); dùng cho kiểm tra
        n1 = self.ng[kt] + 1; r = rneed(n1, self.a, self.nguong); NG = self.NG
        Gx, Sx, _ = luong_tu(Gx, Sx, self.S64); leaves = []

        def mx(gi, g):                        # m(x; θ với toạ độ k̃ = S_g)
            t = self.L[list(gi)].copy(); t[kt] = 0.0
            b = np.einsum("ikm,k->im", Gx[None], t)[0] - Sx
            return int(am(b + self.L[g] * Gx[kt]))

        def pred(gi, g, lo, hi):              # [(lo', hi', cnt_aug(g) ≥ r)]
            cg = self.c(kt, gi, g)
            if cg >= r:
                return [(lo, hi, True)]
            if cg < r - 1:
                return [(lo, hi, False)]
            v = mx(gi, g); out = []
            if v >= lo:
                out.append((lo, min(hi, v), True))
            if v + 1 <= hi:
                out.append((max(lo, v + 1), hi, False))
            return out

        def bisect(gi, lo_g, hi_g, lo, hi, acc):
            if hi_g - lo_g <= 1:
                acc.append((lo, hi, hi_g)); return
            mid = (lo_g + hi_g) // 2
            for a, b, ok in pred(gi, mid, lo, hi):
                if ok:
                    bisect(gi, lo_g, mid, a, b, acc)
                else:
                    bisect(gi, mid, hi_g, a, b, acc)

        def br_aug(gi, lo, hi):               # = coord_idx2 trên nhóm k̃ ∪ {x}, theo từng khoảng d̃
            if r > n1:
                return [(lo, hi, NG)]
            acc = []
            for a, b, ok in pred(gi, NG - 1, lo, hi):
                if not ok:
                    acc.append((a, b, NG)); continue
                for a2, b2, ok2 in pred(gi, 0, a, b):
                    if ok2:
                        acc.append((a2, b2, 0))
                    else:
                        bisect(gi, 0, NG - 1, a2, b2, acc)
            return acc

        def rec(step, gi, lo, hi):
            step, gi = self.advance(step, gi, kt)
            if step == len(self.sched):
                leaves.append((gi, lo, hi)); return
            if not self.sched[step][1]:
                for a, b, br in br_aug(gi, lo, hi):
                    rec(step + 1, self._upd(gi, kt, br), a, b)
                return
            for a, b, ok in pred(gi, gi[kt], lo, hi):                     # bước sửa khả thi cho nhóm k̃ ∪ {x}
                if ok:
                    rec(step + 1, gi, a, b)
                else:
                    for a2, b2, br in br_aug(gi, a, b):
                        rec(step + 1, gi[:kt] + (min(br, NG - 1),) + gi[kt + 1:], a2, b2)

        rec(0, self.gi0, 1, int(nIx))
        self.nleaf.append(len(leaves))
        best = 0; thr = self.a * (self.ng[kt] + 1)
        for gi, lo, hi in sorted(leaves, key=lambda z: -z[2]):
            if la is None and hi <= best:
                continue
            if self.score == "coord":
                e = self.escores_coord(kt, gi); NP = self.NG
            else:
                e = self.escores_cal(kt, gi); NP = self.NC
            cnt_ge = np.bincount(e, minlength=NP + 1)[::-1].cumsum()[::-1]             # #{e_i ≥ v}, v = 0..NP
            ok = np.nonzero(1 + cnt_ge > thr)[0]
            if len(ok) == 0:
                continue
            qmax = int(ok[-1])
            if qmax >= NP:
                Ds = np.inf
            elif self.score == "coord":
                t = self.L[list(gi)].copy(); t[kt] = 0.0
                b = np.einsum("ikm,k->im", Gx[None], t)[0] - Sx
                Ds = am(b[None, :] + self.L[:qmax + 1, None] * Gx[kt][None, :]).max()
            else:
                Ax = np.einsum("ikm,k->im", Gx[None], self.L[list(gi)])[0]
                Ds = am(self.CS[:qmax + 1, None] * Ax[None, :] - Sx[None, :]).max()
            if Ds >= lo:
                best = max(best, int(min(hi, Ds)))
            if la is not None:
                la.append((gi, lo, hi, int(min(hi, Ds)) if Ds >= lo else lo - 1))
        return best

    def predict(self, Tte, idx, ks=range(K)):
        """m(x) = max_k̃ (d̃ lớn nhất được nhận); trả về m và ma trận theo k̃."""
        Mk = np.zeros((len(idx), K))
        for t, i in enumerate(idx):
            nIx = int(Tte.S[i, -1])                       # S[i, m] = min(m, nI) ⇒ cột cuối = nI
            for kt in ks:
                Mk[t, kt] = self.one(Tte.G[i], Tte.S[i], nIx, kt)
        return Mk.max(1), Mk


