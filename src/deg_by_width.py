"""실측 수명시험에서 SoC 폭(방전 깊이)별 열화 속도를 구해 c_deg(w)로 바꾼다.

NMC: Sandia(SNL) LG HG2 18650, 25도, 0.5C/0.5C, SoC 20-80%(4셀), 40-60%(2셀). 출처 DOI 10.1149/1945-7111/abae37
     (로컬: C:/battery_data/snl_partial_soc/snl_nmc_25C_partialSOC_0p5C.json, batteryarchive.org 추출본)
LFP: Naumann et al. Sony/Murata 26650, 40도, 1C/1C, 중심 SoC 50%, DOD 5~100%. Mendeley 6hgyr25h8d

c_deg = 팩가격 ÷ (수명까지의 등가 완전 사이클 EFC). 수명 = 용량 80%.
기획 메모의 '팩가격 ÷ (사이클 수명 × 방전 깊이)'와 같은 값이다 (EFC = 사이클 수 × 방전 깊이).
"""
import json
import pathlib
import numpy as np
import scipy.io as sio

HERE = pathlib.Path(__file__).resolve().parent
KEN = HERE.parent.parent


def nmc():
    d = json.load(open("C:/battery_data/snl_partial_soc/snl_nmc_25C_partialSOC_0p5C.json", encoding="utf-8"))
    out = []
    for s in d["cycle_index"]:
        if not s["name"].startswith("Discharge capacity"):
            continue
        name = s["name"].split(": ")[1]
        win = 1.8 if "20-80" in name else 0.6
        cyc, q = np.array(s["x"], float), np.array(s["y"], float)
        efc = np.cumsum(np.minimum(q, 3.1)) / 3.0
        # 용량 확인 사이클: 완전 방전이 2회 이상 연속(값이 서로 2% 이내)인 곳의 중앙값
        full = (q > max(win * 1.15, 1.9)) & (q < 3.05)
        pts, i = [], 0
        while i < len(q):
            if not full[i]:
                i += 1; continue
            j = i
            while j < len(q) and full[j]:
                j += 1
            g = q[i:j]
            m = np.median(g)
            ok = np.abs(g - m) / m < 0.02
            if ok.sum() >= 2:
                pts.append((efc[i:j][ok].mean(), np.median(g[ok])))
            i = j
        p = np.array(pts); ret = p[:, 1] / p[0, 1]
        below = np.where(ret <= 0.80)[0]
        eol = None
        if len(below):
            k = below[0]
            eol = float(np.interp(0.80, [ret[k], ret[k - 1]], [p[k, 0], p[k - 1, 0]]))
        days = None
        out.append(dict(name=name.replace("SNL_18650_NMC_25C_", ""), n_check=len(p), efc_last=p[-1, 0], ret_last=ret[-1], eol=eol,
                        curve=[(round(a), round(b, 3)) for a, b in zip(p[:, 0], ret)]))
    return out


def lfp():
    m = sio.loadmat(str(KEN / "data/naumann_lfp/cycle/xDOD_1C1C_40°C_Capacity_CC_CV_FEC.mat"), squeeze_me=True)
    X, Y, L = m["X_Axis_Data_Mat"], m["Y_Axis_Data_Mat"], m["Legend_Vec"]
    out = []
    for i, n in enumerate(L):
        x, y = X[:, i].astype(float), Y[:, i].astype(float)
        ok = np.isfinite(x) & np.isfinite(y) & ((x > 0) | (np.arange(len(x)) == 0)) & (y > 0)
        x, y = x[ok], y[ok]
        row = dict(name=str(n).split("SOC_")[1], efc_last=x.max(), ret_last=y[x.argmax()], ret_min=y.min())
        for f in (1000, 2000, 4000):
            row[f"loss@{f}"] = 1 - float(np.interp(f, x, y)) if x.max() >= f else None
        b = np.where(y <= 0.8)[0]
        row["eol"] = float(np.interp(0.8, [y[b[0]], y[b[0] - 1]], [x[b[0]], x[b[0] - 1]])) if len(b) else None
        out.append(row)
    return out


if __name__ == "__main__":
    print("NMC (Sandia, 25도)")
    for r in nmc():
        print(f"  {r['name']}: 점검 {r['n_check']}회, 마지막 EFC {r['efc_last']:.0f} 용량 {r['ret_last']:.3f}, 80% 도달 EFC {r['eol'] and round(r['eol'])}")
        c = r["curve"]; print("     ", c[:: max(1, len(c) // 9)])
    print("LFP (Naumann, 40도)")
    for r in lfp():
        print("  ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
