"""EPSIS(전력통계정보시스템) '시간별SMP' 조회 화면에서 제주 시간별 SMP를 한 번에 받는다 → data/smp/smp_jeju_epsis.csv

공공데이터포털 API는 하루 1회 호출에 하루치만 주고 호출 한도가 있어, 1년 전체는 이쪽이 빠르다.
화면 주소: https://epsis.kpx.or.kr/epsisnew/selectEkmaSmpShdChart.do?menuId=040202 (제주 선택)
사용: python src/fetch_epsis_jeju.py 20260101 20261213
"""
import pathlib, re, sys, urllib.parse, urllib.request
import pandas as pd
R = pathlib.Path(__file__).resolve().parent.parent


def fetch(a, b):
    q = urllib.parse.urlencode({"beginDate": a, "endDate": b, "selYear": "", "selMonth": "", "selKind": "jeju", "locale": ""}).encode()
    return urllib.request.urlopen("https://epsis.kpx.or.kr/epsisnew/selectEkmaSmpShd.ajax", q, timeout=120).read().decode("utf-8", "replace")


def parse(t):
    """하루가 블록 하나: c1~c24 = 1~24시(구간 끝), c25~c27 = 최대·최소·평균, 날짜는 yyyy/mm/dd"""
    out = []
    for b in re.split(r"(?=c1 = textFormmat)", t)[1:]:
        v = [float(x.replace(",", "")) for x in re.findall(r"c\d+ = textFormmat\(\"([-\d.,]+)\"", b)[:24]]; m = re.search(r"20\d\d/\d\d/\d\d", b)
        if len(v) == 24 and m: out += [(m.group().replace("/", ""), h + 1, x) for h, x in enumerate(v)]
    return pd.DataFrame(out, columns=["date", "hour", "smp"]).sort_values(["date", "hour"])


if __name__ == "__main__":
    d = parse(fetch(*sys.argv[1:3])); d.to_csv(R / "data/smp/smp_jeju_epsis.csv", index=False); print(d.date.nunique(), "일", d.date.min(), "~", d.date.max())
    a = pd.read_csv(R / "data/smp/smp_hourly.csv", dtype={"date": str, "hour": int}).query("areaName == '제주'").drop_duplicates(["date", "hour"])
    m = d.merge(a, on=["date", "hour"]); x = (m.smp_x - m.smp_y).abs(); print("공공데이터포털 값과 겹침", m.date.nunique(), "일, 최대 차이", x.max(), ", 0.01 넘게 다른 시간", (x > .011).sum())
