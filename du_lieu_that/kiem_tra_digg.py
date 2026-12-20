"""Kiểm tra bộ Digg 2009 (Lerman & Ghosh, ICWSM 2010) sau khi tải về (Mục 7.1 Review 13/12: khả năng tải và giấy phép).
Tải thủ công (máy chủ chạy thí nghiệm không truy cập được các trang này):
  - trang gốc: https://www.isi.edu/~lerman/downloads/digg2009.html (zip có mật khẩu ghi trên trang tải);
  - bản sao: Academic Torrents "Lerman Digg 2009 Dataset" (digg_votes.zip, digg_friends.zip), hoặc Netzschleuder `digg_votes`.
  Giấy phép: chỉ dùng cho mục đích nghiên cứu (ghi trên trang tải).
Đặt digg_votes.csv và digg_friends.csv vào thư mục du_lieu_that/digg/, rồi chạy: python kiem_tra_digg.py
Ghi ra du_lieu_that/digg/KIEM_TRA_DIGG.txt: SHA-256, số dòng, kích thước đồ thị bạn bè, và mức độ cascade đi theo cạnh bạn bè."""
import os, sys, csv, hashlib, collections
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "digg"); L = []
def say(s): print(s, flush=True); L.append(s)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rows(p):
    with open(p, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.reader(f):
            if r and r[0].strip().strip('"').lstrip("-").isdigit(): yield [x.strip().strip('"') for x in r]
V, F = os.path.join(D, "digg_votes.csv"), os.path.join(D, "digg_friends.csv")
for p in (V, F):
    if not os.path.exists(p): sys.exit(f"Thiếu {p}")
    say(f"{os.path.basename(p)}: {os.path.getsize(p)} byte, SHA-256 {sha(p)}")
votes = collections.defaultdict(list)
for t, u, s in (r[:3] for r in rows(V)): votes[s].append((int(t), u))
adj = collections.defaultdict(set); nf = 0
for r in rows(F):  # mutual, friend_date, user_id, friend_id
    u, v = r[2], r[3]; adj[u].add(v); nf += 1
    if r[0] == "1": adj[v].add(u)
say(f"Phiếu: {sum(map(len, votes.values()))} trên {len(votes)} bài; liên kết bạn bè: {nf}, người dùng có bạn: {len(adj)}")
frac = []
for s, lst in votes.items():
    lst.sort(); seen = set(); hit = 0
    for _, u in lst:
        # u bầu sau khi thấy bài từ một người u theo dõi (cạnh u → v nghĩa là u theo dõi v)
        if seen and (adj[u] & seen): hit += 1
        seen.add(u)
    frac.append(hit / max(len(lst) - 1, 1))
frac.sort(); n = len(frac)
say(f"Tỉ lệ phiếu (trừ người đăng) có bạn đã bầu trước: trung vị {frac[n // 2]:.2f}; phân vị 25% {frac[n // 4]:.2f}, 75% {frac[3 * n // 4]:.2f}")
for th in (0.3, 0.5, 0.7):
    say(f"  số bài có ≥ {th:.0%} phiếu đi theo cạnh bạn bè: {sum(f >= th for f in frac)}")
say("Đọc: chỉ những bài có tỉ lệ cao mới coi là cascade lan trên đồ thị bạn bè; người đăng (phiếu đầu) là nguồn (k = 1). "
    "k > 1 phải dựng bằng cách gộp nhiều bài cùng thời gian, cần ghi rõ là thiết kế của luận văn.")
open(os.path.join(D, "KIEM_TRA_DIGG.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
