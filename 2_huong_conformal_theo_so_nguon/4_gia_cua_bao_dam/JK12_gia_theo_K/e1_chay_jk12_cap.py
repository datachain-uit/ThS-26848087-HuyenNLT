"""E1: chạy jk12_cap.py theo từng phần (lưu kết quả từng thiết lập), rồi dựng báo cáo bằng chính main() của jk12_cap.py."""
import os, sys, time, pickle
sys.argv = [sys.argv[0]]
import jk12_cap as J
OUT = os.path.join(J.HERE, "results_cap", "parts"); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); B = float(os.environ.get("TD_BUDGET_S", "130")); cache = {}
def f(name): return os.path.join(OUT, name + ".pkl")
done = True
for i, s in enumerate(J.SET_A):
    fn = f("A_" + "_".join(map(str, s)))
    if os.path.exists(fn): continue
    if time.time() - T0 > B: done = False; break
    pickle.dump(J.jk11.run(100 + i, *s, cache), open(fn, "wb"))
for c in J.CONFIGS:
    fn = f("B_" + "_".join(map(str, c)))
    if os.path.exists(fn) or not done: continue
    if time.time() - T0 > B: done = False; break
    pickle.dump(J.part_b(*c, reps=J.jk.REPS, seed=20261118), open(fn, "wb"))
if not done: print("chưa xong, chạy lại", flush=True); sys.exit(0)
J.jk11.run = lambda si, *s: pickle.load(open(f("A_" + "_".join(map(str, s[:3]))), "rb"))
J.part_b = lambda *c, **kw: pickle.load(open(f("B_" + "_".join(map(str, c))), "rb"))
J.main()
