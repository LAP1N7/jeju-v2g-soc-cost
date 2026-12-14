"""지금 팔리는 NCM 전기차에 열화 모델을 적용한 최적 SoC 범위와 연 이익 → out/ev_models.json

배터리 용량과 셀 모양은 현대차·기아가 공개한 배터리 셀 정보를 쓴다. 셀 모양이 같은 수명 시험 자료를 적용한다
(파우치 → Hosen 2026의 65 Ah 파우치, 각형 → 141 Ah 각형). 실제 탑재 셀의 시험값은 아니다.
2026년 제주 SMP, 7 kW, 왕복 효율 87%, SoC 30%에서 시작, 이득 나는 날만 운영. 계산 방식은 계산기와 같다.
"""
import json, pathlib
import numpy as np
import sensitivity as SS
from recommend import FT, G, fpos, surplus
from yearly_check import load
R = pathlib.Path(__file__).resolve().parent.parent
EV = [("아이오닉 9", 110.3, "pouch", "SK온"), ("EV9 롱레인지", 99.8, "pouch", "SK온"), ("아이오닉 5·EV6 롱레인지", 84.0, "pouch", "SK온"), ("EV3·EV4 롱레인지", 81.4, "pouch", "HLIGP"), ("EV5 롱레인지", 81.4, "prism", "CATL"), ("코나·니로 EV", 64.8, "prism", "CATL")]


def solve(cap, cell, J, S, P=7.):
    A, B = SS.curve(cell); SS.unit = lambda case, w, C, P, s=.3: 104 * SS.FX * A * w ** (B - 1) / .2 * fpos(s, w) * FT * np.exp(G * (P / C - .5))
    W, ev, pk, u = SS.run(J, S, cap, P, yrs=1)["기준"]; i = int(pk.argmax()); pos = np.where(ev > 0)[0]
    return dict(w=float(W[i]), year=float(pk[i]), c=float(u[i]), kwh=float(W[i] * cap), limit=float(W[pos[-1]]))


if __name__ == "__main__":
    d, J = load(); S = surplus(); out = []
    for n, cap, cell, mk in EV:
        r = dict(name=n, cap=cap, cell=cell, maker=mk, **solve(cap, cell, J, S)); out.append(r)
        print(f"{n:16s} {cap} {cell} SoC 30~{30+r['w']*100:.1f}% ({r['kwh']:.1f} kWh) 단가 {r['c']:.1f} 손해 시작 {r['limit']:.1%} 연 {r['year']:,.0f}원")
    json.dump(out, open(R / "out/ev_models.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
