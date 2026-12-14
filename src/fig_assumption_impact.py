"""비용 가정을 하나씩 저·고로 바꿨을 때 연 순편익(충전기 비용 포함)이 얼마나 달라지는지 → docs/그래프6_가정별_영향.png

2026년 1년 전체, 이득 나는 날만 운영, 폭은 그때마다 가장 유리한 값. 가격·시간대는 yearly_check.py와 같다.
"""
import pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sensitivity import unit
from yearly_check import load
R = pathlib.Path(__file__).resolve().parent.parent
D, PR = load(); LO, HI = np.sort(PR[:, 9:15], 1), np.sort(PR[:, 17:23], 1)[:, ::-1]


def profit(C=99.8, eta=.87, case="기준", s=.3, top=.9, P=7.):
    best = (-1, 0)
    for w in np.arange(.01, top - s + 1e-9, .01):
        e = w * C
        if e > P * 6: break
        q = np.clip(e - np.arange(6) * P, 0, P); r = np.clip(eta * e - np.arange(6) * P, 0, P)
        v = np.maximum(HI @ r - LO @ q - e * unit(case, w, C, P, s), 0).sum() * 365 / len(PR); best = max(best, (v, w))
    return best


if __name__ == "__main__":
    K, L = 7144330, 8; b, w0 = profit(); base = b - K / L; print(f"기준 이익 {b:,.0f} 폭 {w0:.0%} 순편익 {base:,.0f}")
    rows = [("양방향 충전기 추가비용", "193만 원", b - 1930000 / L, "1,295만 원", b - 12950000 / L), ("충전기 수명", "5년", b - K / 5, "10년", b - K / 10)]
    for n, l, a, h, c in (("열화 비용", "저", dict(case="저"), "고", dict(case="고")), ("배터리 용량", "76.1 kWh", dict(C=76.1), "110.3 kWh", dict(C=110.3)), ("왕복 효율", "79%", dict(eta=.79), "88%", dict(eta=.88)),
                          ("출발 최소 SoC", "20%", dict(s=.2), "40%", dict(s=.4)), ("충전 상한 SoC", "80%", dict(top=.8), "100%", dict(top=1.))):
        x, y = profit(**a), profit(**c); rows.append((n, l, x[0] - K / L, h, y[0] - K / L)); print(n, l, f"이익 {x[0]:,.0f} 폭 {x[1]:.0%}", h, f"이익 {y[0]:,.0f} 폭 {y[1]:.0%}")
    g = profit(C=110.3, eta=.88, case="저", s=.2)[0]; print(f"모두 유리하게: 이익 {g:,.0f}, 충전기 714만·8년 {g-K/L:,.0f}, 193만·10년 {g-193000:,.0f} | 기준 이익에 193만·10년 {b-193000:,.0f}")
    rows.sort(key=lambda r: -abs(r[4] - r[2]))
    for r in rows: print(r[0], f"{r[1]} {r[2]/1e4:+.1f}만 | {r[3]} {r[4]/1e4:+.1f}만 | 차이 {abs(r[4]-r[2])/1e4:.1f}만")
    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 11}); fig, ax = plt.subplots(figsize=(10.6, 5.2)); INK = "#22303a"; b0 = base / 1e4
    for i, (n, l, x, h, y) in enumerate(rows):
        x, y = x / 1e4, y / 1e4; ax.barh(i, x - b0, .5, left=b0, color="#0072b2", label="저 값" if i == 0 else None); ax.barh(i, y - b0, .5, left=b0, color="#d95d00", label="고 값" if i == 0 else None)
        small = abs(x - y) < 12; worse, better = sorted(((x, l), (y, h)))
        if small: ax.text(max(x, y, b0) + 2, i, f"{l} {x:+.1f}만 / {h} {y:+.1f}만", va="center", color=INK, fontsize=10)
        else: ax.text(worse[0] - 2, i, f"{worse[1]}\n{worse[0]:+.1f}만", va="center", ha="right", color=INK, fontsize=10); near = better[0] > -20; ax.text(better[0] + (-2 if near else 2), i, f"{better[1]}{', ' if near else chr(10)}{better[0]:+.1f}만", va="center", ha="right" if near else "left", color="white" if near else INK, fontsize=10)
    ax.plot([b0, b0], [-.42, len(rows)], color=INK, lw=1.2); ax.plot([0, 0], [-.42, len(rows)], color="#777", lw=1, ls="--"); ax.text(0, -.62, "본전", ha="center", color="#555", fontsize=10); ax.text(b0, -.62, f"기준 {b0:+.1f}만", ha="center", color=INK, fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows]); ax.set_ylim(len(rows) - .5, -.85); ax.set_xlim(-175, 15); ax.set_xlabel("연 순편익 (만 원/대, 충전기 비용 포함)"); ax.grid(axis="x", color="#e2e8ea"); ax.set_axisbelow(True); ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(axis="y", length=0); ax.legend(loc="lower left", frameon=False)
    ax.set_title("결론을 가장 크게 바꾸는 가정은 충전기 비용", loc="left", fontsize=13, fontweight="bold", pad=10)
    fig.text(.01, .012, "가정을 하나씩만 바꾸고 나머지는 기준값으로 둠. 2026년 1년 전체, 이득 나는 날만 운영, 벽 충전기 714만 원·8년 기준. 폭은 그때마다 가장 유리한 값.", fontsize=9, color="#555")
    fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(R / "docs/그래프6_가정별_영향.png", dpi=170)
