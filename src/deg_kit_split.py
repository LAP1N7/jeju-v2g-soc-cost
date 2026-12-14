"""KIT RADAR(10.35097/1969): 사이클 셀의 용량 손실에서 같은 온도·같은 기간 보관 셀의 손실을 빼 '사이클 몫'을 구한다.

총 손실 기준 EFC 환산  c_total = P × (총손실/0.2) / EFC
사이클 몫만          c_cyc   = P × ((총손실 − 보관손실)/0.2) / EFC
평가 시점: 총손실이 20%에 닿은 때, 닿지 않으면 시험 끝. 보관 셀은 SoC 50%(기준), 90%·10%(범위).
보관 셀도 3주마다 점검 사이클을 겪으므로 '보관손실'에는 점검 몫이 조금 섞여 있다.
"""
import glob
import json
import pathlib
import re
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
D = HERE.parent.parent / "data/kit_radar/result_v2/Unnamed entity/cell_eocv2"
PRICE = 104 * 1439.4
WIN, RATE = ["0-100%", "10-100%", "10-90%"], ["1/3C-1/3C", "1/3C-1C", "1C-1C", "5/3C-1C"]
USE = ["timestamp_s", "cyc_condition", "cyc_charged", "age_type", "age_temp", "age_soc", "cap_aged_est_Ah", "delta_q_Ah"]


def load(P):
    out = []
    for f in sorted(glob.glob(str(D / f"cell_eocv2_P{P:03d}_*.csv"))):
        d = pd.read_csv(f, sep=";" if ";" in open(f, encoding="utf-8").readline() else ",", usecols=USE)
        dis = d[d.cyc_charged == 0]
        q = dis.delta_q_Ah.abs().cumsum() / 3.0
        cu = dis[(dis.cyc_condition == 2) & dis.cap_aged_est_Ah.notna()]
        day = (cu.timestamp_s.values - cu.timestamp_s.values[0]) / 86400
        c = cu.cap_aged_est_Ah.values
        out.append((day, q.loc[cu.index].values - q.loc[cu.index].values[0], 1 - c / c[0], d.age_temp.iloc[0], d.age_soc.iloc[0]))
    return out


TEMPS = [0, 10, 25, 40]
cal = {}
for i, T in enumerate(TEMPS):
    for j, soc in enumerate([10, 50, 90, 100]):
        cs = load(1 + 4 * i + j)
        assert all(round(c[3]) == T and round(c[4]) == soc for c in cs), (T, soc, [(c[3], c[4]) for c in cs])
        g = np.linspace(0, min(c[0][-1] for c in cs), 60)
        cal[T, soc] = (g, np.mean([np.interp(g, c[0], c[2]) for c in cs], axis=0))
print("보관 셀 손실(약 1년 / 시험 끝)")
for k, (g, l) in cal.items():
    print(f"  {k[0]}도 SoC {k[1]}%: {np.interp(365, g, l):.3f} / {l[-1]:.3f} ({g[-1]:.0f}일)")

rows = []
for i, T in enumerate(TEMPS):
    for w in range(3):
        for r in range(4):
            for cell in load(17 + 12 * i + 4 * w + r):
                day, efc, loss = cell[:3]
                assert round(cell[3]) == T
                b = np.where(loss >= 0.2)[0]
                if len(b):
                    k = b[0]; s = (0.2 - loss[k - 1]) / (loss[k] - loss[k - 1])
                    t, e, L = day[k - 1] + s * (day[k] - day[k - 1]), efc[k - 1] + s * (efc[k] - efc[k - 1]), 0.2
                else:
                    t, e, L = day[-1], efc[-1], loss[-1]
                cl = {s_: float(np.interp(t, *cal[T, s_])) for s_ in (10, 50, 90)}
                rows.append(dict(T=T, win=WIN[w], rate=RATE[r], days=t, efc=e, loss=L, reached=bool(len(b)), cal50=cl[50],
                                 c_total=PRICE * L / 0.2 / e, c_cyc=PRICE * (L - cl[50]) / 0.2 / e,
                                 c_cyc_hi=PRICE * (L - cl[10]) / 0.2 / e, c_cyc_lo=PRICE * (L - cl[90]) / 0.2 / e))
t = pd.DataFrame(rows)
t.to_csv(HERE.parent / "out/deg_kit_split.csv", index=False, encoding="utf-8-sig")
g = t.groupby(["T", "win", "rate"]).agg(n=("efc", "size"), 도달=("reached", "sum"), days=("days", "mean"), efc=("efc", "mean"), loss=("loss", "mean"),
                                       cal50=("cal50", "mean"), c_total=("c_total", "mean"), c_cyc=("c_cyc", "mean"), c_lo=("c_cyc_lo", "mean"), c_hi=("c_cyc_hi", "mean"))
print(g.round({"days": 0, "efc": 0, "loss": 3, "cal50": 3, "c_total": 0, "c_cyc": 0, "c_lo": 0, "c_hi": 0}).to_string())
