"""제주 하루전 SMP 중 봄(3~5월)·가을(9~10월) 주말·공휴일만 골라 받는다 (API 15131225, 하루 1회 호출).

한도 초과(429)가 나오면 바로 멈춘다. 이미 받은 날짜는 건너뛴다. 저장: data/smp/smp_hourly.csv
"""
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from collect_charger_status import items_of, load_key  # noqa: E402
from fetch_smp import FIELDS, OUT, URL  # noqa: E402

# 주말이 아닌 공휴일·대체공휴일 (봄·가을만)
HOLIDAYS = {"2025-03-03", "2025-05-05", "2025-05-06", "2025-10-03", "2025-10-06", "2025-10-07", "2025-10-08", "2025-10-09",
            "2026-03-02", "2026-05-05", "2026-05-25", "2026-09-24", "2026-09-25", "2026-10-05", "2026-10-09"}


def offdays(years=(2025, 2026)):
    out = []
    for y in years:
        d = dt.date(y, 3, 1)
        while d <= dt.date(y, 10, 31):
            if d.month in (3, 4, 5, 9, 10) and (d.weekday() >= 5 or d.isoformat() in HOLIDAYS):
                out.append(d)
            d += dt.timedelta(days=1)
    return out


def main():
    key = load_key()
    with OUT.open(encoding="utf-8") as fh:
        done = {r["date"] for r in csv.DictReader(fh)}
    todo = [d for d in offdays() if d.strftime("%Y%m%d") not in done]
    print("대상", len(offdays()), "일, 새로 받을", len(todo), "일", flush=True)
    ok = 0
    with OUT.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        for d in todo:
            q = {"serviceKey": key, "pageNo": 1, "numOfRows": 48, "dataType": "json", "date": d.strftime("%Y%m%d")}
            try:
                with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q), timeout=60) as r:
                    w.writerows(items_of(json.loads(r.read().decode("utf-8"))["response"]["body"]))
                ok += 1
            except urllib.error.HTTPError as e:
                print(d, "HTTP", e.code, flush=True)
                if e.code == 429:
                    break
            time.sleep(0.5)
    print("받음", ok, "일")


if __name__ == "__main__":
    main()
