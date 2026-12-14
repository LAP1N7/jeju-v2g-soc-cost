"""컨버터를 어디에 두느냐(충전기=직류 방식, 차=교류 방식)에 따라 이익과 본전 추가비용이 어떻게 달라지는지 계산한다.
공항 주차 EV9, 2025~2026년 봄·가을 주말·공휴일 102일(1년 51일), 기준 열화 비용, 충전 7 kW"""
import numpy as np
from recommend import prices, surplus, cum
import sensitivity as SS
J, S = prices(), surplus(); W = np.arange(.005, .6001, .005); C = 99.8


def best(Pd, eta, Pc=7.):
    out = []
    for k in range(min(S) + 1, 24):
        ch = [h for h in S if h < k]; di = list(range(k, 24)); E = W * C; ok = (E <= Pc * len(ch)) & (eta * E <= Pd * len(di))
        if not ok.any(): continue
        N = np.array([cum(np.sort(r[di])[::-1], Pd, eta * E) - cum(np.sort(r[ch]), Pc, E) for r in J]) - np.array([SS.unit("기준", w, C, Pc) for w in W]) * E
        for nm, v in (("매번", N.sum(0)), ("골라", np.maximum(N, 0).sum(0))):
            v = np.where(ok, v, -np.inf); i = int(v.argmax()); out.append((nm, v[i] / 2, W[i], k, int((N[:, i] > 0).sum()) / 2))
    return {n: max((o for o in out if o[0] == n), key=lambda o: o[1]) for n in ("매번", "골라")}


if __name__ == "__main__":
    for n, Pd, eta in (("직류 또는 교류, 방전 7 kW, 효율 87%", 7., .87), ("차량 내장 11 kW급, 방전 11 kW", 11., .87), ("V2L 출력만 활용, 방전 3.68 kW, 효율 87%", 3.68, .87), ("V2L 출력만 활용, 방전 3.68 kW, 효율 81%", 3.68, .81)):
        r = best(Pd, eta); print(n); [print(f"   {k}: 폭 {v[2]:.1%}, 1년 {v[4] if k=='골라' else 51:.0f}일, 연 {v[1]:,.0f}원 → 본전 추가비용 8년 {v[1]*8/1e4:.0f}만 / 10년 {v[1]*10/1e4:.0f}만 원") for k, v in r.items()]
