"""4변수 열화 모델로 추천 운영 조건(SoC 창, 충전·방전 시간, 운영할 날)을 계산한다. 계산기(tool/template.html)의 파이썬 대조본.

열화: aging_model.py의 c(창) = 깊이 × SoC 위치 × 제주 기온 × 충·방전 속도. V2G가 더한 사이클 몫만 센다.
운영: 낮 잉여 시간(제주 재생에너지 발전량이 하루 최고의 50% 이상)에만 충전, 그 뒤 시간에 방전, 하루 1회
추천: SoC 창의 시작과 폭, 충전·방전을 나누는 시각 k를 모두 바꿔 보며 '그날 순이익이 0보다 큰 날만 운영'할 때의 합이 최대인 조합
"""
import pathlib
import numpy as np
import pandas as pd
from aging_model import PTS, position, rate
from fetch_smp_jeju_offdays import offdays

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK, FT = 104 * 1439.4, 1.62            # FT: 제주 대상일 기온 배수 (dod_fade_model.py)
_x = np.polyfit(np.log([p[0] for p in PTS]), np.log([p[1] for p in PTS]), 1)
B, A = _x[0], np.exp(_x[1])
FP, G = position()[0], rate()


def fpos(s, w):
    """창 [s, s+w] (0~1)의 위치 배수 평균"""
    e = np.linspace(0, 1, 11)
    q = np.clip(np.minimum(s + w, e[1:]) - np.maximum(s, e[:-1]), 0, None)
    return (q @ FP) / w


def cost(s, w, crate, pack=PACK, ft=FT):
    return pack * A * w ** (B - 1) / .2 * fpos(s, w) * ft * np.exp(G * (crate - .5))


def prices():
    s = pd.read_csv(ROOT / "data/smp/smp_hourly.csv", dtype={"date": str, "hour": int}).drop_duplicates(["date", "hour", "areaName"])
    d = [x.strftime("%Y%m%d") for x in offdays()]
    return s[(s.areaName == "제주") & s.date.isin(d)].pivot(index="date", columns="hour", values="smp").values  # 열 = 시작 시각 0~23


def surplus():
    g = pd.read_csv(ROOT / "data/raw_kpx_gen/kpx_solar_wind_2025.csv", encoding="cp949")
    g.columns = ["d", "h", "r", "f", "v"]
    days = {x.isoformat() for x in offdays()}
    m = g[(g.r.str.strip() == "제주도") & g.d.isin(days)].groupby(["d", "h"]).v.sum().groupby("h").mean().values
    return [h for h in range(24) if m[h] >= .5 * m.max()]


def cum(p, P, E):
    q = np.clip(E[:, None] - np.arange(len(p)) * P, 0, P)
    return q @ p


def recommend(J, S, C=99.8, P=7., eta=.87, lo=.3, hi=.9, on=range(24), pack=PACK, ft=FT, yrs=2):
    best = None
    for k in range(min(S) + 1, 24):
        ch = [h for h in S if h < k and h in on]; di = [h for h in range(k, 24) if h in on]
        if not ch or not di: continue
        Em = min(P * len(ch), P * len(di) / eta)
        W = np.arange(.005, min(hi - lo, Em / C) + 1e-9, .005); E = W * C
        R = np.array([cum(np.sort(r[di])[::-1], P, eta * E) - cum(np.sort(r[ch]), P, E) for r in J])
        for st in np.arange(lo, hi, .05):
            m = st + W <= hi + 1e-9
            if not m.any(): continue
            c = np.array([cost(st, w, P / C, pack, ft) for w in W[m]])
            N = R[:, m] - c * E[m]; F = np.maximum(N, 0).sum(0); i = int(F.argmax())
            if best is None or F[i] > best["sum"] + 1e-6:
                best = dict(sum=F[i], k=k, s=st, w=W[m][i], E=E[m][i], days=int((N[:, i] > 0).sum()), year=F[i] / yrs, c=c[i], every=N.mean(0), W=W[m])
    return best


if __name__ == "__main__":
    J, S = prices(), surplus(); print("낮 잉여 시간(시작 시각):", S, "일수", len(J))
    print("창별 단가(원/kWh, 99.8 kWh·7 kW·제주 기온):")
    for s in (.1, .2, .3, .4, .5, .6, .7, .8): print(f"  시작 {s:.0%}:", {f"{s+w:.0%}까지": round(cost(s, w, 7 / 99.8)) for w in (.1, .2, .3, .4, .5) if s + w <= 1.001})
    for n, C, P, on in (("렌터카 110.3", 110.3, 7, range(9, 22)), ("공항 99.8", 99.8, 7, range(24)), ("관공서 76.1", 76.1, 7, range(24)), ("공항 11kW", 99.8, 11, range(24))):
        r = recommend(J, S, C=C, P=P, on=on); e = r["every"]; i = int(e.argmax()); p = np.where(e > 0)[0]
        print(f"{n}: SoC {r['s']:.0%}→{r['s']+r['w']:.1%} (폭 {r['w']:.1%}, {r['E']:.1f} kWh), 나누는 시각 {r['k']}시, {r['days']}/{len(J)}일, 연 {r['year']:,.0f}원, 단가 {r['c']:.1f}원 | 매번: 최적 {r['W'][i]:.1%} {e[i]:.0f}원/일, 본전 {r['W'][p[-1]] if len(p) else 0:.1%}")
