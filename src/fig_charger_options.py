"""충전기 방식별로 '추가비용'과 '8년 동안 버는 돈'을 차 1대 기준으로 비교 → docs/그래프5_충전기방식별_본전.png

1대 1충전기 이익은 C의 손익 결과, 2대 공유 이익은 yearly_check.py(C와 같은 방식)에서 가져온다.
"""
import json, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from converter_cost import COST, PROFIT, L
R = pathlib.Path(__file__).resolve().parent.parent
Y = json.load(open(R / "out/yearly_check.json", encoding="utf-8"))
SHARE = {k: Y[f"{k}|2대 공유(합계)"]["이득 날만"][1] / 2 for k in PROFIT}      # 차 1대 몫
WALL = (1930000, 7144330, 12950000)
OPT = [("벽 충전기를 1대씩\n(지금 방식)", WALL, PROFIT), ("벽 충전기 1대를\n2대가 나눠 쓰기*", tuple(v / 2 for v in WALL), SHARE),
       ("컨버터를 차에 탑재\n(미래 시나리오)", tuple(COST[f"차 탑재 {k}"] for k in ("저", "기준", "고")), PROFIT)]

if __name__ == "__main__":
    key = "1년 전체"
    for n, c, p in OPT:
        n = n.replace("\n", " ")
        print(n, "추가비용", round(c[1] / 1e4, 1), {k: f"8년 {v*L/1e4:.1f}만, 차이 {(v*L-c[1])/1e4:+.1f}만, 연 {(v-c[1]/L)/1e4:+.1f}만" for k, v in p.items()})
    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 11})
    fig, ax = plt.subplots(figsize=(10.6, 5.1)); A, B, INK = "#d95d00", "#0072b2", "#22303a"
    for i, (n, c, p) in enumerate(OPT):
        lo, mid, hi = (v / 1e4 for v in c); e = p[key] * L / 1e4; d = e - mid
        ax.barh(i - .17, mid, .28, color=A, label="추가비용 (기준값, 가는 선은 저~고)" if i == 0 else None); ax.barh(i + .17, e, .28, color=B, label="8년 동안 버는 돈" if i == 0 else None)
        ax.plot([lo, hi], [i - .17] * 2, color=INK, lw=1.3); [ax.plot([v, v], [i - .22, i - .12], color=INK, lw=1.3) for v in (lo, hi)]
        ax.text(hi + 14, i - .17, f"{mid:,.0f}만 원 ({lo:,.0f}만~{hi:,.0f}만)", va="center", color=INK, fontsize=10.5); ax.text(e + 14, i + .17, f"{e:,.0f}만 원  →  {abs(d):,.0f}만 원 " + ("남음" if d > 0 else "모자람"), va="center", color=INK, fontsize=10.5, fontweight="bold")
    ax.set_yticks(range(3), [o[0] for o in OPT]); ax.invert_yaxis(); ax.set_xlim(0, 1680); ax.set_xlabel("차 1대 기준 (만 원)"); ax.grid(axis="x", color="#e2e8ea"); ax.set_axisbelow(True); ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(axis="y", length=0); ax.legend(loc="lower right", frameon=False)
    ax.set_title("1년 내내 이득 나는 날만 운영할 때, 기준값으로 본전을 넘는 것은 차 탑재 방식뿐", loc="left", fontsize=13, fontweight="bold")
    fig.text(.01, .012, "EV9 99.8 kWh, 7 kW, 2026년 제주 SMP, 충전 9~16시·방전 17~23시, 열화 비용 기준값, 8년 사용.\n* 케이블을 늘리는 값과 전환 장치 값은 자료가 없어 뺐다. 실제로는 더 모자란다. 차 탑재 값은 연구진의 목표 가격을 바탕으로 한 추정치이다.", fontsize=9, color="#555")
    fig.tight_layout(rect=(0, .075, 1, 1)); fig.savefig(R / "docs/그래프5_충전기방식별_본전.png", dpi=170)
