"""EV에서 떼어낸 셀의 수명시험 그림을 읽어 수치로 바꾼다.
Hosen 외 2026, World Electric Vehicle Journal 17(5) 244, https://doi.org/10.3390/wevj17050244 (CC BY 4.0) 그림 2(141 Ah 각형), 그림 3(65 Ah 파우치)
축 눈금 위치는 그림에서 격자선을 찾아 정했다. 범례 색으로 선을 찾고 100 FEC마다 찍힌 점의 중심 높이를 읽는다. → out/ev_cell_soh.csv
"""
import csv
import pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data/large_cell"
# 파일, (x=0, x=200 FEC 화소), (위 눈금 화소, 값), (아래 눈금 화소, 값), 범례 첫 점 (x, y), 범례 간격, 최대 FEC
CFG = {141: ("fig002.png", (341, 729), (78, 105), (2201, 85), (3685, 645), 77.5, 1600),
       65: ("fig003.png", (341, 777), (78, 100), (2170, 50), (3700, 891), 76.4, 1500)}
# 논문 표 1·2: 조건 8개, 셀 2개씩, 번호 순서대로 (DoD, 시작 SoC, 온도, C-rate)
COND = [(.8, .1, 25), (.7, .2, 25), (.6, .2, 25), (.4, .3, 25), (.8, .1, 35), (.8, .1, 15), (.8, .1, 25), (.6, .2, 25)]
RATE = {141: [1.] * 6 + [.35] * 2, 65: [.78] * 6 + [.4] * 2}


def main():
    out = []
    for cell, (fn, (x0, x2), (ya, va), (yb, vb), (lx, ly), dy, fm) in CFG.items():
        a = np.asarray(Image.open(D / fn).convert("RGB")).astype(int)
        cols = []
        for n in range(16):
            y = int(ly + dy * n); box = a[y - 14:y + 15, lx - 40:lx + 40].reshape(-1, 3)
            box = box[box.max(1) - box.min(1) > 60]; cols.append(np.median(box, 0))
        cols = np.array(cols)
        for n in range(16):
            w, s, T = COND[n // 2]; row = []
            for f in range(0, fm + 1, 100):
                x = int(x0 + (x2 - x0) * f / 200); q = abs(a[70:2300, x - 5:x + 6, None, :] - cols).sum(-1); m = ((q.argmin(-1) == n) & (q.min(-1) < 40)).mean(1) > .6
                idx = np.where(m)[0]
                if not len(idx): continue
                runs = np.split(idx, np.where(np.diff(idx) > 2)[0] + 1); r = max(runs, key=len)
                if 12 <= len(r) <= 34: row.append((f, round(va + (70 + r.mean() - ya) * (vb - va) / (yb - ya), 2)))
            out += [(cell, f"N{13+n}", w, s, T, RATE[cell][n // 2], f, v) for f, v in row]
            print(cell, f"N{13+n}", w, T, RATE[cell][n // 2], row[:1], row[-1:], len(row))
    with open(ROOT / "out/ev_cell_soh.csv", "w", encoding="utf-8", newline="") as h:
        c = csv.writer(h); c.writerow("cell_Ah id dod soc0 T crate fec soh_pct".split()); c.writerows(out)


if __name__ == "__main__":
    main()
