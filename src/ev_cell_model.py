"""실제 EV에서 떼어낸 NMC 셀(65 Ah 파우치, 141 Ah 각형)로 깊이 곡선 d(w)를 다시 구해 지금 곡선과 비교한다.

- FEC 1회당 손실 = 200~1,200 FEC 구간의 기울기. 세워 둘 때의 열화를 따로 뺄 자료가 없어 그대로 둔다 → 추가 열화를 많게 잡은 값
- 25도 1C(또는 0.78C) 조건만 쓴다. 위치·속도 배수로 나눠 0.5C, 평균 위치 기준으로 맞춘다
- 65 Ah의 N13·N26·N28은 400 FEC 안에 10%p 넘게 떨어진 셀이라 곡선 맞춤에서 뺐다(중고 셀)
"""
import pathlib
import numpy as np
import pandas as pd
from aging_model import CELLS, position, rate

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = 104 * 1439.4
FP, G = position()[0], rate()
fpos = lambda s, w: sum(max(0, min(s + w, (i + 1) / 10) - max(s, i / 10)) * FP[i] for i in range(10)) / w
d = pd.read_csv(ROOT / "out/ev_cell_soh.csv")
rows = []
for (c, i), g in d.groupby(["cell_Ah", "id"]):
    q = g[g.fec.between(200, 1200)]
    if len(q) >= 2: rows.append((c, i, g.dod.iloc[0], g.soc0.iloc[0], g["T"].iloc[0], g.crate.iloc[0], len(q), -np.polyfit(q.fec, q.soh_pct, 1)[0] / 100))
t = pd.DataFrame(rows, columns="cell id w s T C n per_fec".split()); t["원/kWh(시험조건)"] = P * t.per_fec / .2
BAD = {(65, "N13"), (65, "N26"), (65, "N28")}; t["제외"] = [(a, b) in BAD for a, b in zip(t.cell, t.id)]
print(t.round(7).to_string(index=False))
fits = {}
for c in (141, 65):
    q = t[(t.cell == c) & (t["T"] == 25) & ~t["제외"] & (t.C > .5)].copy()
    q["d"] = q.per_fec * q.w / [fpos(s, w) for s, w in zip(q.s, q.w)] / np.exp(G * (q.C - .5))
    m = q.groupby("w").d.mean(); B, a = np.polyfit(np.log(m.index), np.log(m.values), 1); fits[c] = (np.exp(a), B); print(c, "Ah  d점", {k: f"{v:.2e}" for k, v in m.items()}, f"A {np.exp(a):.3e} B {B:.2f}")
    s = t[(t.cell == c) & (t["T"] == 25) & ~t["제외"]].groupby(["w", "C"]).per_fec.mean().unstack(); print("  느린 충전/빠른 충전 손실비:", (s.iloc[:, 0] / s.iloc[:, 1]).dropna().round(2).to_dict(), "모델:", round(float(np.exp(G * (s.columns[0] - s.columns[1]))), 2))
x, y = np.log(np.array(CELLS["small"])).T; B, a = np.polyfit(x, y, 1); fits["소형 시험 셀"] = (np.exp(a), B)
for n, (A, B) in fits.items():
    print(n, {f"{s:.0%}→{s+w:.0%}": round(P * A * w ** (B - 1) / .2 * fpos(s, w) * 1.62 * np.exp(G * (7 / 99.8 - .5)), 1) for s, w in ((.3, .1), (.3, .21), (.3, .4), (.3, .6))})
