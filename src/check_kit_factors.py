"""KIT(3 Ah 원통형)에서 구한 온도·속도 배수를 EV 셀(Hosen 2026) 시험과 대조하고, 배수를 바꿨을 때의 결과를 본다."""
import contextlib, io
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from ev_cell_model import t as EV
from aging_model import temperature, rate
from recommend import prices, surplus, cum
import sensitivity as SS

F, G = temperature(), rate(); fT = lambda x: float(np.exp(np.interp(x, sorted(F), [np.log(F[k]) for k in sorted(F)])))
g = lambda c, w, T, r: EV[(EV.cell == c) & (EV.w == w) & (EV["T"] == T) & (EV.C == r) & ~EV["제외"]].per_fec
print("[온도] 깊이 80%, FEC당 손실, 25도 대비")
for c, r in ((65, .78), (141, 1.)):
    b = g(c, .8, 25, r).mean()
    for T in (15, 35): q = g(c, .8, T, r); print(f"  {c} Ah {T}도: 셀별 {[round(x / b, 2) for x in q]} 평균 {q.mean() / b:.2f} | KIT {fT(T):.2f}")
print("[속도] 25도, 느린 충전 ÷ 빠른 충전")
for c, lo, hi in ((65, .4, .78), (141, .35, 1.)):
    for w in (.8, .6): print(f"  {c} Ah 깊이 {w:.0%}: {g(c, w, 25, lo).mean() / g(c, w, 25, hi).mean():.2f} | KIT {np.exp(G * (lo - hi)):.2f}")
J, S = prices(), surplus(); base = SS.FT, SS.G, SS.unit
def show(n, mult):
    SS.unit = lambda case, w, C, P, s=.3: base[2](case, w, C, P, s) * mult
    W, ev, pk, c = SS.run(J, S, 99.8, 7.)["기준"]; pos = np.where(ev > 0)[0]
    print(f"  {n}: 단가(폭 28%) {c[55]:.1f}원 | 매번 최적 {W[ev.argmax()]:.1%} {ev.max():,.0f}원 손익분기 {W[pos[-1]]:.1%} | 골라 {W[pk.argmax()]:.1%} {pk.max():,.0f}원")
r0 = np.exp(G * (7 / 99.8 - .5)); print(f"[결과] 온도 {SS.FT}, 속도 {r0:.2f}")
show("지금", 1); show("느린 충전 이득 없음(속도 1.0)", 1 / r0); show("온도 2.1 (65 Ah의 15도 값)", 2.1 / 1.62); show("온도 영향 없음(1.0)", 1 / 1.62)
show("속도 1.0 + 온도 2.1", 2.1 / 1.62 / r0)
for k in (1.24, 1.5, 2.0): show(f"팩이 셀보다 {k}배 빨리 닳음", k)
