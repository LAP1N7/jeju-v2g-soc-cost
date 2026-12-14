"""열화 비용 저·기준·고에 따라 SoC 사용 폭별 연 이익이 어떻게 달라지는지 계산한다 (기획안 ④ 민감도).

저   = EV 각형 셀 곡선 + 팩 88 $/kWh
기준 = EV 파우치 셀 곡선 + 팩 104 $/kWh
고   = 파우치 셀, 깊이 40%보다 얕게 써도 40% 시험값과 같은 비율로 닳는다고 봄 + 팩 130 $/kWh
SoC 30%에서 시작, 왕복 효율 87%, 충전은 낮 잉여 시간, 방전은 그 뒤. 충전기 비용은 넣지 않았다.
"""
import json
import pathlib
import numpy as np
from aging_model import CELLS
from recommend import FT, G, cum, fpos, prices, surplus
from fetch_smp_jeju_offdays import offdays

ROOT = pathlib.Path(__file__).resolve().parent.parent
FX = 1439.4


def curve(cell):
    p = np.log(np.array(CELLS[cell])); b, a = np.polyfit(p[:, 0], p[:, 1], 1); return np.exp(a), b


def unit(case, w, C, P, s=.3):
    """배터리에 담은 1 kWh당 열화 비용(원)"""
    cell, usd, flat = {"저": ("prism", 88, 0), "기준": ("pouch", 104, 0), "고": ("pouch", 130, 1)}[case]
    A, B = curve(cell); d = A * w ** (B - 1)
    if flat: d = max(d, CELLS[cell][0][1] / CELLS[cell][0][0])
    return usd * FX * d / .2 * fpos(s, w) * FT * np.exp(G * (P / C - .5))


def run(J, S, C, P, eta=.87, yrs=2, on=range(24)):
    """폭별로 나누는 시각을 가장 좋게 골랐을 때의 연 이익: 매번 운영 / 이익 나는 날만"""
    W = np.arange(.005, .6001, .005); out = {}
    for case in ("저", "기준", "고"):
        u = np.array([unit(case, w, C, P) for w in W]) * W * C; every = np.full(len(W), -np.inf); pick = every.copy()
        for k in range(min(S) + 1, 24):
            ch = [h for h in S if h < k and h in on]; di = [h for h in range(k, 24) if h in on]
            if not ch or not di: continue
            ok = W * C <= min(P * len(ch), P * len(di) / eta) + 1e-9; E = W * C
            R = np.array([cum(np.sort(r[di])[::-1], P, eta * E) - cum(np.sort(r[ch]), P, E) for r in J]) - u
            e, p = R.sum(0) / yrs, np.maximum(R, 0).sum(0) / yrs
            every[ok] = np.maximum(every, e)[ok]; pick[ok] = np.maximum(pick, p)[ok]
        out[case] = (W, every, pick, u / E)
    return out


if __name__ == "__main__":
    J, S = prices(), surplus(); res = {}
    mon = np.array([x.month for x in offdays()]); assert len(mon) == len(J)
    for name, C, on in (("공항 EV9", 99.8, range(24)), ("렌터카 아이오닉 9", 110.3, range(9, 22)), ("관공서 EV9 스탠다드", 76.1, range(24))):
        r = run(J, S, C, 7., on=on)
        for case, (W, ev, pk, c) in r.items():
            i, j = ev.argmax(), pk.argmax(); pos = np.where(ev > 0)[0]; be = W[pos[-1]] if len(pos) else 0; cap = np.isfinite(ev).sum()
            print(f"{name} {case}: 매번 최적 {W[i]:.1%} {ev[i]:,.0f}원 (단가 {c[i]:.1f}) 본전 {be:.1%}{' (충전 한계)' if pos[-1]==cap-1 else ''} | 골라 {W[j]:.1%} {pk[j]:,.0f}원 (단가 {c[j]:.1f})")
        if C == 99.8: res = {k: {"w": (v[0] * 100).round(1).tolist(), "every": [None if not np.isfinite(x) else round(float(x)) for x in v[1]], "pick": [None if not np.isfinite(x) else round(float(x)) for x in v[2]]} for k, v in r.items()}
    for n, m in (("봄(3~5월)", mon <= 5), ("가을(9~10월)", mon >= 9)):
        r = run(J[m], S, 99.8, 7.)["기준"]; W, ev, pk, _ = r; pos = np.where(ev > 0)[0]
        print(f"공항 EV9 기준 {n} {m.sum()}일: 매번 최적 {W[ev.argmax()]:.1%} {ev.max():,.0f}원 본전 {W[pos[-1]] if len(pos) else 0:.1%} | 골라 {W[pk.argmax()]:.1%} {pk.max():,.0f}원")
    json.dump(res, open(ROOT / "out/sensitivity.json", "w"))
    # 열화 비용이 폭에 상관없이 일정하다고 볼 때, V2G 이익이 0이 되는 단가 (매번 운영)
    for e in (.79, .87, .88):
        best = 0
        for k in range(min(S) + 1, 24):
            ch = [h for h in S if h < k]; di = list(range(k, 24)); E = np.array([7.])
            best = max(best, np.mean([cum(np.sort(r[di])[::-1], 7., e * E)[0] - cum(np.sort(r[ch]), 7., E)[0] for r in J]) / 7)
        v = run(J, S, 99.8, 7., eta=e)["기준"]; W, ev, pk, _ = v; pos = np.where(ev > 0)[0]
        print(f"효율 {e:.0%}: 하루 첫 7 kWh의 평균 차익 {best:.1f}원/kWh | 기준 열화에서 매번 최적 {W[ev.argmax()]:.1%} {ev.max():,.0f}원 본전 {W[pos[-1]]:.1%} | 골라 {W[pk.argmax()]:.1%} {pk.max():,.0f}원")
