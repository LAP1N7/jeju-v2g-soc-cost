"""온도·속도·SoC 범위의 영향을 곱해도 되는지 KIT 시험(세 조건을 함께 바꿈)으로 검사한다.
실제 열화 ÷ (각 영향을 따로 구해 곱한 값). 1이면 곱셈이 맞고, 1보다 크면 함께 있을 때 더 나쁘다."""
import pathlib
import pandas as pd
k = pd.read_csv(pathlib.Path(__file__).resolve().parent.parent / "out/deg_kit_split.csv")
c = k.groupby(["T", "win", "rate"]).c_cyc.mean(); B = c[25, "10-90%", "1/3C-1/3C"]
print("기준: 25도, SoC 10~90%, 1/3C")
print("\n[온도 × 속도] SoC 10~90%")
for T in (0, 10, 40):
    print(f"  {T}도:", {r: f"실제 {c[T,'10-90%',r]/B:.1f}배, 곱셈 {c[T,'10-90%','1/3C-1/3C']/B*c[25,'10-90%',r]/B:.1f}배 → {c[T,'10-90%',r]*B/c[T,'10-90%','1/3C-1/3C']/c[25,'10-90%',r]:.2f}" for r in ("1/3C-1C", "1C-1C", "5/3C-1C")})
print("\n[온도 × SoC 범위] 1/3C")
for T in (0, 10, 40):
    print(f"  {T}도:", {w: f"실제 {c[T,w,'1/3C-1/3C']/B:.1f}배, 곱셈 {c[T,'10-90%','1/3C-1/3C']/B*c[25,w,'1/3C-1/3C']/B:.1f}배 → {c[T,w,'1/3C-1/3C']*B/c[T,'10-90%','1/3C-1/3C']/c[25,w,'1/3C-1/3C']:.2f}" for w in ("10-100%", "0-100%")})
