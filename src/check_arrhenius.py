"""온도와 충전 속도가 함께 작용할 때의 형태를 KIT(SoC 10~90%) 사이클 몫으로 비교한다."""
import json, pathlib
import numpy as np, pandas as pd
from aging_model import temperature, rate
from fetch_smp_jeju_offdays import offdays
R = pathlib.Path(__file__).resolve().parent.parent; Rg = 8.314
k = pd.read_csv(R / "out/deg_kit_split.csv"); k = k[(k.win == "10-90%")].copy(); k["C"] = k.rate.str.split("-").str[0].map({"1/3C": 1/3, "1C": 1., "5/3C": 5/3}); k["D"] = k.rate.str.split("-").str[1].map({"1/3C": 1/3, "1C": 1.})
c = k.groupby(["T", "C", "D"]).c_cyc.mean()
print("[겉보기 활성화 에너지, 추운 쪽] 음수 = 추울수록 빨리 닳음 (kJ/mol)")
for C, D in ((1/3, 1/3), (1/3, 1.), (1., 1.), (5/3, 1.)):
    e = lambda a, b: -Rg * (np.log(c[b, C, D]) - np.log(c[a, C, D])) / (1 / (b + 273.15) - 1 / (a + 273.15)) / 1000
    print(f"  충전 {C:.2f}C 방전 {D:.2f}C: 0→10도 {e(0,10):.0f}, 10→25도 {e(10,25):.0f}, 25→40도 {e(25,40):.0f}")
print("[충전 속도 기울기] 방전 1C, ln(열화) per 1C: 앞 구간(1/3→1C) / 뒤 구간(1→5/3C)")
S = {}
for T in (0, 10, 25, 40):
    y = [np.log(c[T, x, 1.]) for x in (1/3, 1., 5/3)]; S[T] = ((y[1] - y[0]) / (2/3), (y[2] - y[1]) / (2/3)); print(f"  {T}도: {S[T][0]:.2f} / {S[T][1]:.2f}")
# 형태 비교: 추운 쪽(0,10,25도) 9개 조합, 방전 1C
X = [(T, C, np.log(c[T, C, 1.])) for T in (0, 10, 25) for C in (1/3, 1., 5/3)]; T_, C_, y = map(np.array, zip(*X)); u = 1 / (T_ + 273.15) - 1 / 298.15
one = np.ones(len(y))
def fit(n, M):
    b, *_ = np.linalg.lstsq(M, y, rcond=None); loo = []
    for i in range(len(y)):
        j = np.arange(len(y)) != i; q, *_ = np.linalg.lstsq(M[j], y[j], rcond=None); loo.append(y[i] - M[i] @ q)
    print(f"  {n}: 계수 {b.round(2)}, 맞춤 오차 {np.exp(np.sqrt(np.mean((y-M@b)**2)))-1:.0%}, 하나 빼고 예측 오차 {np.exp(np.sqrt(np.mean(np.square(loo))))-1:.0%}"); return b
print("[형태 비교] ln(열화) = …, 0~25도")
fit("곱셈(상호작용 없음)", np.c_[one, u * 1e3, C_ - 1/3]); b = fit("곱셈 + 상호작용", np.c_[one, u * 1e3, C_ - 1/3, u * 1e3 * (C_ - 1/3)]); fit("상호작용 + 속도 포화(C²)", np.c_[one, u * 1e3, C_ - 1/3, u * 1e3 * (C_ - 1/3), (C_ - 1/3) ** 2])
# 우리 조건: 시간별 제주 기온, 0.07C. 1/3C 온도 배수에 '속도가 느릴수록 온도 영향이 약해지는' 항을 더한다
F, G = temperature(), rate(); ks = sorted(F); w = json.load(open(R / "data/weather/jeju_hourly_temp.json"))["hourly"]; t = pd.DataFrame({"ts": pd.to_datetime(w["time"]), "T": w["temperature_2m"]}).dropna(); t = t[t.ts.dt.date.isin(set(offdays())) & t.ts.dt.hour.between(9, 22)]["T"].values
lf = np.interp(t, ks, [np.log(F[i]) for i in ks]); x = 7 / 99.8; uu = np.clip((1 / (t + 273.15) - 1 / 298.15) * 1e3, 0, None); mul = np.exp(lf).mean() * np.exp(G * (x - .5))
itc = np.exp(lf + b[3] * uu * (x - 1/3)).mean(); sp25 = np.exp(b[2] * (x - .5))
print(f"[우리 조건 0.07C, 제주 봄·가을] 온도 배수 {np.exp(lf).mean():.2f} → 상호작용 넣으면 {itc:.2f}; 온도×속도 곱셈 {mul:.2f} → {itc*np.exp(G*(x-.5)):.2f} (변화 {itc/np.exp(lf).mean()-1:+.0%})")
for m in (("11 kW", 11/99.8), ("50 kW 급속", 50/99.8), ("100 kW 급속", 100/99.8)): print(f"  {m[0]} ({m[1]:.2f}C): 온도 배수 {np.exp(lf + b[3]*uu*(m[1]-1/3)).mean():.2f}")
