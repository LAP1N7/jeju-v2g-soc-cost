"""DoD별 1사이클 열화량 모델. '총 수명 ÷ 사용량' 대신, 깊이 w로 한 번 쓸 때 용량이 얼마나 줄어드는지를 본다.

1) 사이클 몫 = 시험에서 줄어든 용량 − 같은 온도·같은 기간 세워 둔 셀이 줄어든 용량(KIT 보관 셀 SoC 50%)
2) d(w) = 사이클 몫 ÷ 사이클 수            (1사이클당 용량 감소, %p)
3) c(w) = 팩 가격 × d(w) / 20% ÷ w          (깊이 w로 1 kWh 쓸 때 원)
세워 둘 때의 열화는 SoC 높이에 따른 보관 비용으로 따로 더한다(soc_position_cost.py).
"""
import json
import pathlib
import numpy as np
import pandas as pd
from deg_by_width import nmc
from deg_kit_split import cal

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = 104 * 1439.4
calloss = lambda T, d: float(np.interp(T, [0, 10, 25, 40], [np.interp(d, *cal[t, 50]) for t in (0, 10, 25, 40)]))
rows = []
# Sandia: 시험 시간은 원자료 time_series에서
D = json.load(open("C:/battery_data/snl_partial_soc/snl_nmc_25C_partialSOC_0p5C.json", encoding="utf-8"))
tmax = {s["name"].split("25C_")[1]: s["x"][-1] / 86400 for s in D["time_series"] if s["name"].startswith("Discharge capacity")}
for r in nmc():
    w = .6 if r["name"].startswith("20-80") else .2
    loss = 1 - r["ret_last"]
    rows.append(("HG2 Sandia 25도 0.5C", w, r["efc_last"] / w, tmax[r["name"]], loss, calloss(25, tmax[r["name"]])))
k = pd.read_csv(ROOT / "out/deg_kit_split.csv")
for (win, w) in (("10-90%", .8), ("10-100%", .9), ("0-100%", 1.0)):
    for _, r in k[(k["T"] == 25) & (k.win == win) & (k.rate == "1/3C-1/3C")].iterrows():
        rows.append(("HG2 KIT 25도 1/3C", w, r.efc / w, r.days, r.loss, r.cal50))
for w, wk in ((.259, 49.27), (.461, 26.49), (.678, 23.71), (.976, 16.11)):
    rows.append(("소형 파우치 ISU 30도 0.5C", w, wk * 168 / (w * 4), wk * 7, .2, calloss(30, wk * 7)))
t = pd.DataFrame(rows, columns=["자료", "w", "N", "일수", "총손실", "보관손실"])
t["사이클몫"] = t["총손실"] - t["보관손실"]
t["d"] = t["사이클몫"] / t.N
t["c"] = P * t.d / .2 / t.w
g = t.groupby(["자료", "w"]).mean(numeric_only=True).reset_index()
g["c"] = P * g.d / .2 / g.w
print(g.assign(d=g.d * 1e5).round({"N": 0, "일수": 0, "총손실": 3, "보관손실": 3, "사이클몫": 3, "d": 2, "c": 0}).rename(columns={"d": "d(×1e-3 %p)"}).to_string(index=False))


def fit(x, y):
    b, a = np.polyfit(np.log(x), np.log(y), 1)
    r = 1 - ((np.log(y) - a - b * np.log(x)) ** 2).sum() / ((np.log(y) - np.log(y).mean()) ** 2).sum()
    return np.exp(a), b, r


h = g[g["자료"].str.startswith("HG2") & (g.w < 1)]
i = g[g["자료"].str.startswith("소형")]
for n, x in (("HG2 (20~90%)", h), ("ISU", i)):
    a, b, r = fit(x.w, x.d)
    print(f"{n}: 1사이클 열화 d = {a:.3e} × w^{b:.2f}, R2 {r:.2f} → 폭 2배면 1사이클 열화 {2**b:.1f}배, c(w) = {P*a/.2:.1f} × w^{b-1:.2f}")
# 제주 기온 배수: KIT 사이클 몫(c_cyc) 25도 대비
import io, contextlib
w_ = json.load(open(ROOT / "data/weather/jeju_hourly_temp.json"))["hourly"]
from fetch_smp_jeju_offdays import offdays
T = pd.DataFrame({"ts": pd.to_datetime(w_["time"]), "T": w_["temperature_2m"]}).dropna()
T = T[T.ts.dt.date.isin(set(offdays())) & T.ts.dt.hour.between(9, 22)]["T"]
for win in ("10-90%", "10-100%"):
    s = k[(k.win == win) & (k.rate == "1/3C-1/3C")].groupby("T").c_cyc.mean()
    print(f"제주 기온 배수 {win}: {np.exp(np.interp(T, s.index, np.log(s))).mean()/s[25]:.2f}")
