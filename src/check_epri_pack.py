"""셀로 만든 식이 실제 차량 팩의 V2G 시험과 맞는지 확인한다.

EPRI 3002024770 (2023): 크라이슬러 퍼시피카 PHEV 팩(LG화학, 공칭 17.6 kWh) 2개를 30도에서 같은 기간 시험.
  주행만: 100→73% 뒤 100%로 충전 / 주행+V2G: 100→73→25%(7.6 kW 방전) 뒤 100%로 충전. 출근 쪽 주행·충전은 두 팩이 같다.
  남은 용량 95.28% 대 89.70% (그림 14), V2G로 더 내보낸 전력량 6,719 kWh (표 3)
"""
import numpy as np
from aging_model import CELLS, position, rate, temperature
FP, G = position()[0], rate(); F = temperature(); T30 = float(np.exp(np.interp(30, sorted(F), [np.log(F[k]) for k in sorted(F)])))
CAP0 = 15.18 / .8970                                   # 그림 14: 15.18 kWh = 89.70%
extra, kwh = .9528 - .8970, 6719.
meas = extra / (kwh / CAP0)                            # V2G로 배터리 용량 1회분(FEC)을 쓸 때 더 줄어든 비율
fp = lambda a, b, f: sum(max(0, min(b, (i + 1) / 10) - max(a, i / 10)) * f[i] for i in range(10)) / (b - a)
print(f"측정: 처음 {CAP0:.2f} kWh, V2G 추가 손실 {extra:.2%}p, V2G {kwh/CAP0:.0f} FEC → FEC당 {meas:.2e}, 팩 104달러로 환산 {104*1439.4*meas/.2:.0f}원/kWh")
for c in ("pouch", "prism", "small"):
    p = np.log(np.array(CELLS[c])); B, a = np.polyfit(p[:, 0], p[:, 1], 1)
    for nm, f in (("90~100% 구간 5.9배", FP), ("90~100%도 80~90%와 같은 1.95배", np.r_[FP[:9], FP[8]])):
        d = lambda lo, hi: np.exp(a) * (hi - lo) ** B * fp(lo, hi, f) * T30 * np.exp(G * (7.6 / CAP0 - .5))
        m = (d(.25, 1.) - d(.73, 1.)) / .48
        print(f"  {c:6s} {nm}: 예측 FEC당 {m:.2e}, {104*1439.4*m/.2:.0f}원/kWh, 예측÷측정 {m/meas:.2f}")
