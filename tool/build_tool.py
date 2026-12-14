"""template.html에 2026년 제주 하루전 SMP와 2025년 제주 태양광·풍력 발전량을 넣어 한 파일짜리 계산기를 만든다 → V2G_열화비용_계산기.html"""
import json, pathlib, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
s = pd.read_csv(H.parent / "data/smp/smp_jeju_epsis.csv", dtype={"date": str, "hour": int})   # 2026년 제주 시간별 SMP (src/fetch_epsis_jeju.py)
p = s.pivot(index="date", columns="hour", values="smp").dropna()
assert list(p.columns) == list(range(1, 25))
d = {f"{k[:4]}-{k[4:6]}-{k[6:]}": [round(v, 2) for v in r] for k, r in zip(p.index, p.values.tolist())}
pd.DataFrame([[k, *r] for k, r in d.items()], columns=["날짜"] + [f"{h}시" for h in range(1, 25)]).to_csv(H / "예시자료/2_제주_시간별SMP.csv", index=False, encoding="utf-8-sig")
g = pd.read_csv(H.parent / "data/raw_kpx_gen/kpx_solar_wind_2025.csv", encoding="cp949")
g.columns = ["d", "h", "r", "f", "v"]; g["f"] = g["f"].str.strip(); g = g[g["r"].str.strip() == "제주도"]
w = {f: x.pivot_table(index="d", columns="h", values="v", aggfunc="sum") for f, x in g.groupby("f")}
gen = {k: [[round(max(v, 0), 1) for v in w[f].loc[k].tolist()] for f in ("태양광", "풍력")] for k in w["태양광"].index}
assert len(gen) == 365
sys.path.insert(0, str(H.parent / "src"))
from aging_model import CELLS, position, rate, temperature  # noqa: E402
fp, ft, kr = position()[0], temperature(), rate()
t = (H / "template.html").read_text(encoding="utf-8")
assert t.count("/*__SMP__*/{}") == 1
assert t.count("/*__GEN__*/{}") == 1
for k, v in (("/*__DOD__*/{}", {c: [[round(w * 100, 1), round(x * 1e5, 3)] for w, x in p] for c, p in CELLS.items()}), ("/*__FP__*/[]", [round(float(x), 3) for x in fp]), ("/*__FT__*/[]", [[a, round(b, 3)] for a, b in sorted(ft.items())]), ("/*__KR__*/0", round(kr, 4))):
    assert t.count(k) == 1
    t = t.replace(k, json.dumps(v))
out = H / "V2G_열화비용_계산기.html"
out.write_text(t.replace("/*__SMP__*/{}", json.dumps(d, separators=(",", ":"))).replace("/*__GEN__*/{}", json.dumps(gen, separators=(",", ":"))), encoding="utf-8", newline="\n")
print(len(d), "일", out.stat().st_size, "bytes")
(H.parent / "index.html").write_text(out.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")   # GitHub Pages 첫 화면
