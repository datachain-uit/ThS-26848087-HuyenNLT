"""QĐ23 Mục 4: vì sao IC trên một đồ thị có thể không mô phỏng được.
Số con trung bình của một nút nhiễm (xấp xỉ nhánh) với IC xác suất p:  R = p * (E[d^2] - E[d]) / E[d].
R < 1: lan truyền gần như chắc chắn tắt sớm -> lấy mẫu loại bỏ không đạt kích thước target.
Dùng: python qd23_m4_branching.py duong_dan_edgelist [duong_dan_khac ...] --p 0.2
(file edgelist: mỗi dòng 'u v'; đọc bằng networkx.read_edgelist)
"""
import argparse
import networkx as nx
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--p", type=float, default=0.2)
A = ap.parse_args()
for f in A.files:
    G = nx.read_edgelist(f, nodetype=str)
    d = np.array([x for _, x in G.degree()], dtype=float)
    Ed, Ed2 = d.mean(), (d ** 2).mean()
    R = A.p * (Ed2 - Ed) / Ed
    print(f"{f}: n = {G.number_of_nodes()}, E[d] = {Ed:.3f}, E[d^2] = {Ed2:.3f}, R = {R:.3f} -> {'dễ tắt sớm' if R < 1 else 'có thể bùng phát'}")
