"""손익 모델(C)과 같은 방식으로 2026년 손익을 다시 계산하고, 두 가지를 바꿔 본다.

1) 달마다 다른 기온을 열화 비용에 넣기 (봄·가을 주말 기온으로 구한 값에 월별 배수를 곱함)
2) 7 kW 충전기 1대를 N대가 순서대로 나눠 쓰기
충전 9~16시 가운데 싼 6시간, 방전 17~23시, 하루 1회, 왕복 효율 87%, EV9 99.8 kWh. 열화 비용표는 C가 쓴 값 그대로다.
"""
import datetime as dt
import json
import pathlib
import numpy as np
import pandas as pd
from aging_model import temperature
from fetch_smp_jeju_offdays import offdays

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAP, P, ETA, HOURS = 99.8, 7., .87, 6
TAB = ([.1, .2, .3, .4, .5, .6], [2.7, 7.1, 12.8, 19.9, 29.3, 41.])
W = np.arange(.05, .601, .05)
FT_BASE = 1.62


def unit(w):
    return np.where(w < .1, 2.7 * w / .1, np.interp(w, *TAB))


def load(year=2026):
    s = pd.read_csv(ROOT / "data/smp/smp_jeju_epsis.csv", dtype={"date": str})   # fetch_epsis_jeju.py로 받은 제주 시간별 SMP
    p = s[s.date.str[:4] == str(year)].pivot(index="date", columns="hour", values="smp").dropna()
    d = [dt.datetime.strptime(x, "%Y%m%d").date() for x in p.index]
    return d, p.values                                      # 열 0~23 = 구간 시작 시각


def month_factor():
    F = temperature(); k = sorted(F)
    w = json.load(open(ROOT / "data/weather/jeju_hourly_temp.json"))["hourly"]
    t = pd.DataFrame({"ts": pd.to_datetime(w["time"]), "T": w["temperature_2m"]}).dropna()
    t = t[t.ts.dt.hour.between(9, 22)]
    m = np.exp(np.interp(t["T"], k, [np.log(F[i]) for i in k]))
    return pd.Series(m, index=t.index).groupby(t.ts.dt.month).mean() / FT_BASE


def daily(p, fac, n=1):
    """날짜 × 폭: 충전기 1대에 n대가 차례로 꽂힐 때 n대를 합친 하루 이익(원)"""
    lo, hi = np.sort(p[:, 9:16], 1)[:, :HOURS], np.sort(p[:, 17:23], 1)[:, ::-1]   # 같은 순위의 싼 낮 시간과 비싼 저녁 시간을 짝짓는다
    out = np.full((len(p), len(W)), np.nan)
    for j, w in enumerate(W):
        e = w * CAP * n
        if n > 1 and e > P * HOURS + 1e-9: continue
        e = min(e, P * HOURS)
        q = np.clip(e - np.arange(HOURS) * P, 0, P)
        out[:, j] = (ETA * hi - lo) @ q - e * unit(w) * fac
    return out


def ranges(d):
    off = set(offdays()); mon = np.array([x.month for x in d]); sf = np.isin(mon, (3, 4, 5, 9, 10))
    return {"봄·가을 주말·공휴일": (np.array([x in off for x in d]), 51), "봄·가을 전체": (sf, 153), "1년 전체": (np.ones(len(d), bool), 365)}


def best(m, days):
    k = days / len(m); a, b = m.sum(0) * k, np.maximum(m, 0).sum(0) * k
    i, j = np.nanargmax(a), np.nanargmax(b)
    return {"매일": (W[i], a[i], days), "이득 날만": (W[j], b[j], (m[:, j] > 0).sum() * k)}


if __name__ == "__main__":
    d, p = load(); mon = np.array([x.month for x in d]); f = month_factor()
    print("받은 날", len(d), d[0], d[-1], "| 월별 배수", f.round(2).to_dict()); res = {}
    for name, (mask, days) in ranges(d).items():
        for lab, fac, n in (("C와 같음", np.ones(len(d)), 1), ("월별 기온", f[mon].values, 1), ("2대 공유(합계)", np.ones(len(d)), 2), ("월별 기온, 2대 공유", f[mon].values, 2)):
            r = best(daily(p[mask], fac[mask], n), days); res[f"{name}|{lab}"] = {k: [round(float(x), 3) for x in v] for k, v in r.items()}
            print(f"{name:12s} {lab:12s} ({mask.sum()}일)", " | ".join(f"{k} {v[0]:.0%} {v[1]:,.0f}원 {v[2]:.0f}일" for k, v in r.items()))
    json.dump(res, open(ROOT / "out/yearly_check.json", "w"), ensure_ascii=False, indent=1)
    g = daily(p, f[mon].values)[:, 3]; print("폭 20% 월별 이득 날만(원):", {int(k): round(float(np.maximum(g[mon == k], 0).sum())) for k in range(1, 13)})
