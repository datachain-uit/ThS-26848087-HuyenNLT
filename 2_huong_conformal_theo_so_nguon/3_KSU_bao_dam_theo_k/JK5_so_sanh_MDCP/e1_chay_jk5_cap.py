"""E1: chạy jk5_cap.py từng cấu hình (lưu từng phần) rồi dựng báo cáo bằng main()."""
import os, sys, time, pickle
sys.argv = [sys.argv[0]]
import jk5_cap as J
OUT = os.path.join(J.HERE, "results_cap", "parts"); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); B = float(os.environ.get("TD_BUDGET_S", "130"))
f = lambda c: os.path.join(OUT, "_".join(c) + ".pkl")
for c in J.CONFIGS:
    if os.path.exists(f(c)): continue
    if time.time() - T0 > B: print("chưa xong, chạy lại", flush=True); sys.exit(0)
    pickle.dump(J.run(*c), open(f(c), "wb"))
J.run = lambda *c: pickle.load(open(f(c), "rb"))
J.main()
