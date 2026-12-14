"""V2G가 '추가로' 만드는 열화 비용 모델. 변수 4개: 깊이(w), SoC 창의 위치, 온도, 충·방전 속도.

c [원/kWh] = 팩 가격 × d(w) / 20% ÷ w × f위치 × f온도 × f속도
  d(w)   1사이클 용량 감소. 기본은 EV에서 떼어낸 65 Ah 파우치 NMC 셀 (Hosen 2026, 10.3390/wevj17050244, 그림에서 읽음).
         세워 둘 때의 열화를 뺄 자료가 없어 실제보다 조금 많게 잡힌다. 소형 셀은 뺀 값이다
  f위치  SoC 10% 구간별 배수. Wikner & Thiringer 2018 (10.3390/app8101825, NMC+LMO 26 Ah PHEV 파우치) 식 (1)~(3), 표 2, 25도 1C, 2,000 FCE 뒤 손실
         평균(10~90%) = 1. 90~100%는 KIT 10~90% 대 10~100% 시험 차이에서, 0~10%는 KIT 0~100% 시험에서 구함
  f온도  KIT 10~90%, 1/3C의 사이클 몫. 25도 = 1. 제주 대상일 9~23시 기온별 값의 평균을 쓴다
  f속도  KIT 10~90%, 25도에서 충전 1/3C와 1C의 사이클 몫 비. 0.5C = 1. 1/3C보다 느린 쪽은 늘린 값
"""
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = 104 * 1439.4
# 깊이별 1사이클 용량 감소 d (25~30도, 0.5C, 평균 위치로 맞춘 값). EV 셀은 ev_cell_model.py, 소형 셀은 dod_fade_model.py에서 구했다
CELLS = {
    "pouch": [(.4, 1.23e-5), (.6, 1.99e-5), (.7, 2.51e-5), (.8, 6.91e-5)],      # EV에서 떼어낸 65 Ah 파우치 NMC
    "prism": [(.4, 7.21e-6), (.6, 1.53e-5), (.7, 2.03e-5), (.8, 4.63e-5)],      # EV에서 떼어낸 141 Ah 각형 NMC
    "small": [(.2, 1.04e-5), (.6, 6.30e-5), (.259, 1.52e-5), (.461, 5.99e-5), (.678, 1.009e-4), (.976, 2.300e-4)],  # 시험용 소형 셀
}
PTS = CELLS["pouch"]
D25 = np.array([6.620, 3.210, 2.410, 3.700, 5.000, 2.550, .100, .010, .001]) * -1e-6


def wikner_loss(i, C, F=2000):
    s = 10.0 * (i + 1)
    a = 6.2 * s / 90 + .093
    b = (.98 * (C / 2) ** 3.3 + .01741 * s / 20) * (-.6045 / s ** 2.4 - 5.512e-4) * (s / 20) ** (.05 * C ** 3 - .35 * C ** 2 + 1)
    return 1 - (a * np.exp(b * F) + (26 - a) * np.exp(D25[i] * F)) / 26


def position():
    L = np.array([wikner_loss(i, 1.) for i in range(9)])
    f = L / L[1:9].mean()
    k = pd.read_csv(ROOT / "out/deg_kit_split.csv")
    c = k[(k["T"] == 25) & (k.rate == "1/3C-1/3C")].groupby("win").c_cyc.mean()
    c89, c90, c100 = c["10-90%"], c["10-100%"], c["0-100%"]
    top = (.9 * c90 - .8 * c89) / .1 / c89          # 구간 손실이 더해진다고 볼 때 90~100% 구간의 배수
    bot = (1. * c100 - .9 * c90) / .1 / c89
    return np.r_[bot, f[1:9], top], L, f[0]


def temperature():
    k = pd.read_csv(ROOT / "out/deg_kit_split.csv")
    s = k[(k.win == "10-90%") & (k.rate == "1/3C-1/3C")].groupby("T").c_cyc.mean()
    return {int(t): float(v / s[25]) for t, v in s.items()}


def rate():
    k = pd.read_csv(ROOT / "out/deg_kit_split.csv")
    q = k[(k.win == "10-90%") & (k["T"] == 25)].groupby("rate").c_cyc.mean()
    slow = (q["1/3C-1/3C"] + q["1/3C-1C"]) / 2
    g = np.log(q["1C-1C"] / slow) / (1 - 1 / 3)
    return float(g)                                  # f속도 = exp(g × (C − 0.5))


if __name__ == "__main__":
    x, y = np.log([p[0] for p in PTS]), np.log([p[1] for p in PTS]); B, a = np.polyfit(x, y, 1)
    f, L, f0w = position(); T = temperature(); g = rate()
    print(f"d(w) = {np.exp(a):.4e} × w^{B:.3f}")
    print("Wikner 2,000 FCE 손실(%) 0~90%:", (L * 100).round(2).tolist(), " 0.5C:", [round(wikner_loss(i, .5) * 100, 2) for i in range(9)], " 2C:", [round(wikner_loss(i, 2.) * 100, 2) for i in range(9)])
    print("f위치 0-10 … 90-100:", f.round(2).tolist(), f"(0~10%는 Wikner 셀에서는 {f0w:.2f})")
    print("f온도:", {k: round(v, 2) for k, v in T.items()}); print(f"f속도 기울기 {g:.3f} → 0.07C {np.exp(g*(.07-.5)):.2f}, 0.11C {np.exp(g*(.11-.5)):.2f}, 1C {np.exp(g*.5):.2f}")
