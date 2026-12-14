"""KPX 시간별 SMP·수요예측(공공데이터포털 15131225)을 날짜별로 받아 data/smp/smp_hourly.csv 에 모은다.

- 하루 1회 호출(48행: 육지·제주 × 24시간). 이미 받은 날짜는 건너뛴다(이어받기).
- hour는 구간 끝 시각이다(06 = 05:00~06:00).
- 개발계정 하루 호출 한도(약 1,000회)를 넘지 않게 --max 로 끊는다.

사용: python -I fetch_smp.py 2025-01-01 2026-12-11 --max 900
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from collect_charger_status import load_key, items_of  # noqa: E402

URL = "https://apis.data.go.kr/B552115/SmpWithForecastDemand/getSmpWithForecastDemand"
OUT = ROOT / "data" / "smp" / "smp_hourly.csv"
FIELDS = ["date", "hour", "areaName", "smp", "mlfd", "jlfd", "slfd"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("start")
    ap.add_argument("end")
    ap.add_argument("--max", type=int, default=900)
    a = ap.parse_args()
    key = load_key()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if OUT.exists():
        with OUT.open(encoding="utf-8") as fh:
            done = {r["date"] for r in csv.DictReader(fh)}
    d, end = dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end)
    days = []
    while d <= end:
        if d.strftime("%Y%m%d") not in done:
            days.append(d)
        d += dt.timedelta(days=1)
    days = sorted(days, reverse=True)[: a.max]  # 최근 날짜부터
    new = not OUT.exists()
    with OUT.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for i, day in enumerate(days, 1):
            q = {"serviceKey": key, "pageNo": 1, "numOfRows": 48, "dataType": "json", "date": day.strftime("%Y%m%d")}
            try:
                with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q), timeout=60) as r:
                    body = json.loads(r.read().decode("utf-8"))["response"]["body"]
                rows = items_of(body)
                w.writerows(rows)
                fh.flush()
            except Exception as e:
                print(day, "오류", e, flush=True)
            if i % 50 == 0:
                print(i, "/", len(days), day, flush=True)
            time.sleep(0.2)
    print("완료", len(days), "일")


if __name__ == "__main__":
    main()
