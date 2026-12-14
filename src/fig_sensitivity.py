"""기획안 ④ 민감도 그래프: 열화 비용 저·기준·고에 따른 SoC 사용 폭별 연 순편익 → docs/그래프4_열화비용_민감도.png"""
import json, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = pathlib.Path(__file__).resolve().parent.parent
D = json.load(open(R / "out/sensitivity.json")); plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 11})
C = {"저": "#2a9d8f", "기준": "#0b5f7d", "고": "#d95d00"}; U = {"저": "5.5", "기준": "11.6", "고": "25.5"}
fig, ax = plt.subplots(1, 2, figsize=(12.4, 5), sharey=True)
for a, key, t in ((ax[0], "every", "대상일마다 매번 운영 (1년 51일)"), (ax[1], "pick", "이익이 나는 날만 골라 운영")):
    for n in ("저", "기준", "고"):
        w, y = [0] + D[n]["w"], [0] + D[n][key]; p = [(x, v) for x, v in zip(w, y) if v is not None]; x, v = zip(*p); a.plot(x, v, color=C[n], lw=2.6)
        i = max(range(len(v)), key=v.__getitem__); a.plot(x[i], v[i], "o", color=C[n], ms=9, mec="white", mew=1.5, zorder=5)
        a.annotate(f"{n}: 최적 {x[i]:g}%, {v[i]/1e4:.1f}만 원", (x[i], v[i]), xytext=(0, 10 if n == "저" else (-34 if key == "every" else -22)), textcoords="offset points", ha="center", color=C[n], fontsize=10.5, fontweight="bold")
        if key == "every":
            z = [q for q, r_ in zip(x, v) if r_ > 0][-1]; a.plot(z, 0, "X", color=C[n], ms=10, mec="white", zorder=6); a.annotate(f"{z:g}%", (z, 0), xytext=(6, 7), textcoords="offset points", color=C[n], fontsize=10.5)
    a.axhline(0, color="#333", lw=1); a.set_title(t, loc="left", fontsize=12.5, fontweight="bold"); a.set_xlabel("SoC 사용 폭 (배터리의 %)"); a.set_xlim(0, 50); a.grid(axis="y", color="#e2e8ea"); a.spines[["top", "right"]].set_visible(False); a.set_axisbelow(True)
ax[0].set_ylim(-22000, 54000); ax[0].set_ylabel("연 순편익 (원/대, 충전기 비용 제외)"); ax[0].yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax[0].text(.02, .03, "× = 손익분기 폭", transform=ax[0].transAxes, fontsize=10, color="#444")
fig.text(.01, .012, "EV9 롱레인지 99.8 kWh, 7 kW, SoC 30%에서 시작, 왕복 효율 87%, 제주 봄·가을 주말·공휴일 102일(2025~2026년). 열화 비용은 저 5.5 / 기준 11.6 / 고 25.5원/kWh(폭 28%일 때).", fontsize=9, color="#555")
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(R / "docs/그래프4_열화비용_민감도.png", dpi=170); print("ok")
