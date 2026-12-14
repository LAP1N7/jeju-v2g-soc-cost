"""B 담당 비용 가정표 엑셀 생성 → docs/B_비용가정표_1214.xlsx
환율은 x-rates.com 2026년 1~11월 월평균의 단순평균을 다시 받아 쓴다."""
import pathlib
import re
import sys
import urllib.request
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/B_비용가정표_1214.xlsx"


def fx(cur):
    u = f"https://www.x-rates.com/average/?from={cur}&to=KRW&amount=1&year=2026"
    h = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode()
    m = dict(re.findall(r'avgMonth[^>]*>(\w{3})</td>.*?avgRate[^>]*>([\d.]+)</td>', h))
    v = [float(m[k]) for k in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov".split()]
    assert len(v) == 11
    return round(sum(v) / 11, 1), u


usd, usd_url = fx("USD"); gbp, gbp_url = fx("GBP")
print("USD", usd, "GBP", gbp)

F = "맑은 고딕"
BLUE, BLACK = Font(name=F, size=10, color="0000FF"), Font(name=F, size=10)
HEAD = Font(name=F, size=10, bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3A5F")
KEY = PatternFill("solid", fgColor="FFF6CC"); line = Side(style="thin", color="D0D0D0")
BOX = Border(top=line, bottom=line, left=line, right=line)
wrap = Alignment(wrap_text=True, vertical="top"); num = Alignment(horizontal="right", vertical="top")


def sheet(ws, title, note, heads, widths, start=4):
    ws["A1"] = title; ws["A1"].font = Font(name=F, size=14, bold=True)
    ws["A2"] = note; ws["A2"].font = Font(name=F, size=9, color="555555"); ws["A2"].alignment = wrap
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(heads)); ws.row_dimensions[2].height = 44
    for i, (h, w) in enumerate(zip(heads, widths), 1):
        c = ws.cell(start, i, h); c.font, c.fill, c.border = HEAD, HFILL, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = ws.cell(start + 1, 2); ws.sheet_view.showGridLines = False


wb = Workbook(); ws = wb.active; ws.title = "가정표"
sheet(ws, "V2G 비용 가정표 (B 담당, 2026-12-14)",
      "저·기준·고 읽는 법: 기준 = 계산에 실제로 쓰는 값. 저·고 = 믿을 만한 자료나 조건을 바꿨을 때 나올 수 있는 작은 값과 큰 값. 좋고 나쁨이 아니라 숫자의 크기 순서다(효율은 고가 유리하고, 비용은 저가 유리하다). "
      "파란 글씨 = 직접 넣은 값, 검은 글씨 = 수식, 노란 칸 = 결과를 크게 좌우하는 값. 열화 비용의 단계별 계산은 '계산 과정' 시트에 있다.",
      ["항목", "저", "기준", "고", "단위", "출처 URL", "어떻게 정했나 (저 / 기준 / 고)", "메모"], [27, 12, 12, 12, 11, 56, 62, 56])
SRC_BNEF = "https://about.bnef.com/insights/clean-transport/battery-pack-prices-rise-5-to-117-per-kilowatt-hour-as-storage-demand-and-policy-changes-push-up-costs-bloombergnef/"
KIT, SNL = "https://doi.org/10.35097/1969", "https://doi.org/10.1149/1945-7111/abae37"
rows = [
    ("배터리 용량 C_bat", 76.1, 99.8, 110.3, "kWh",
     "저·기준: 기아 EV9 제원 https://www.kia.com/kr/vehicles/ev9/specification\n고: 현대차그룹 https://www.hyundaimotorgroup.com/en/amp/CONT0000000000167118",
     "저: EV9 스탠다드 제원\n기준: EV9 롱레인지 제원\n고: 아이오닉 9 제원",
     "[원문 확인] 제주 V2G 실증이 이 두 차종으로 진행된다. 둘 다 NCM 배터리다. 기획안의 70 kWh보다 크다.", "0.0"),
    ("왕복 효율 η", 0.79, 0.87, 0.88, "비율",
     "Schram 외 2020, 표 II https://doi.org/10.1109/SEST48500.2020.9203459\n비교: JRC 2021 https://doi.org/10.2760/997207",
     "내보낸 전력량 ÷ 충전한 전력량 (충전기와 배터리 손실 모두 포함)\n저: 3×4 A로 약하게 충전, 79.2%\n기준: 3×16 A, SoC 25~75%, 15.3도, 4회 평균 87.0%\n고: 측정값 중 최대 87.8%",
     "[원문 확인] 기준 조건의 기온이 제주 봄·가을과 비슷하다. 절반 세기(3×8 A)는 84.6%, 5.5도에서는 85.6%였다. JRC 실험실 값은 약 80%다.", "0%"),
    ("환율 (원/달러)", usd, usd, usd, "원/$", "x-rates " + usd_url, "2026년 1~11월 월평균 11개를 단순평균\n저·고를 나누지 않음", "[원문 확인] 12월 1~14일 평균은 약 1,320원으로 더 낮다.", "#,##0.0"),
    ("환율 (원/파운드)", gbp, gbp, gbp, "원/£", "x-rates " + gbp_url, "위와 같은 방식", "[원문 확인]", "#,##0.0"),
    ("배터리 팩 가격 (달러)", 88, 104, 130, "$/kWh", "BloombergNEF 2026년 조사(2026-12-01) " + SRC_BNEF,
     "저: 중국 평균\n기준: 전기 승용차(BEV) 팩 세계 평균\n고: 유럽 평균",
     "[원문 확인] NCM 팩만의 2026년 값은 공개 자료에 없다. 2025년 조사에서는 NMC가 평균보다 비쌌다(LFP 81, NMC 128).", "#,##0"),
    ("배터리 팩 가격 (원)", "=B9*B7", "=C9*C7", "=D9*D7", "원/kWh", "위 두 행에서 계산", "팩 가격(달러) × 환율", "", "#,##0"),
    ("추천 구간에서 1회 사용 때 줄어드는 용량 d", "='열화 모델'!B51*'열화 모델'!B32^'열화 모델'!C51*'열화 모델'!C32*'열화 모델'!D32", "='열화 모델'!$E$32", "='열화 모델'!C6*'열화 모델'!B32/0.4*'열화 모델'!C32*'열화 모델'!D32", "비율",
     "저·기준·고: Hosen 외 2026 https://doi.org/10.3390/wevj17050244\n배수 출처는 '계산 과정' 시트",
     "깊이 28%의 감소량 × 위치 × 온도 × 속도 배수\n저: EV 각형 141 Ah 셀의 곡선\n기준: EV 파우치 65 Ah 셀의 곡선\n고: 파우치 셀에서 40%보다 얕게 써도 40% 때와 같은 비율로 닳는다고 본 값",
     "EV9 롱레인지를 7 kW로 SoC 30→58% 쓸 때. 깊이 40% 아래는 시험이 없어 고에서 이득을 없애 보았다. 세워 둘 때의 열화를 따로 뺄 수 없어 조금 많게 잡힌 값이다.", "0.00000%"),
    ("열화 비용 c_deg (NCM, SoC 30→58%)", "=B10*B11/0.2/'열화 모델'!$B$32", "=C10*C11/0.2/'열화 모델'!$B$32", "=D10*D11/0.2/'열화 모델'!$B$32", "원/kWh", "위 두 행에서 계산. 단계별 계산과 출처는 '계산 과정' 시트",
     "팩 가격 × d ÷ 20% ÷ 폭 28%\n저: 싼 팩 + 덜 닳는 셀\n기준: 기준 팩 + 파우치 셀\n고: 비싼 팩 + 얕게 써도 이득 없음",
     "용량이 20% 줄면 팩 값을 모두 쓴 것으로 봤다. 다른 SoC 구간의 값은 '열화 모델' 시트 E 표에 있다.", "#,##0.0"),
    ("참고: 열화 비용 (LFP일 때)", "", "=B9*C7/6410", "", "원/kWh",
     "Naumann LFP 시험 https://data.mendeley.com/datasets/6hgyr25h8d\n팩 가격: 위 BNEF 조사",
     "LFP 팩 88 $/kWh × 환율 ÷ 총수명 6,410회(깊이 100%, 40도, 1C)", "비교용. 총수명으로 나눈 값이라 위 행과 계산 방식이 다르고, 실증 차종은 NCM이다.", "#,##0"),
    ("충전기 추가비용 (외화)", 1000, 3700, 9000, "저·기준 £\n고 $",
     "저·기준: Cenex, Sciurus 실증 보고서 25쪽 https://www.cenex.co.uk/app/uploads/2021/05/Sciurus-Trial-Insights.pdf\n고: EnergySage가 인용한 SEPA 2023 https://www.energysage.com/ev-charging/bidirectional-ev-charging/",
     "양방향 충전기 − 일반 완속충전기 (장비 + 설치)\n저: 대량 생산할 때의 가정값, 실제 판매가 아님\n기준: 영국 가정용 V2G 실증의 추가비용\n고: 미국 8,500~9,000달러의 상단",
     "[원문 확인] 국내 가격은 찾지 못했다. 제주도는 2026년 전기차 구매 때 V2G 참여분 100만 원을 더 지원한다(https://m.go.seoul.co.kr/news/2026/04/22/20260422022002).", "#,##0"),
    ("양방향 충전기 추가비용 C_charger", "=B14*B8", "=C14*C8", "=D14*D7", "원/대", "위 행과 환율에서 계산", "저·기준: 파운드 × 원/파운드\n고: 달러 × 원/달러", "당시 금액에 2026년 환율만 곱했고 물가는 반영하지 않았다.", "#,##0"),
    ("충전기 수명 L", 5, 8, 10, "년",
     "저: 뉴스핌 2024 https://m.newspim.com/news/view/20240923000319\n기준: 머니투데이 2026 https://www.mt.co.kr/economy/2026/09/30/2026093011031929867\n고: Efficiency Vermont 2024 https://www.efficiencyvermont.com/Media/Default/docs/white-papers/2024_residential_bidirectional_charging_V2X_Integration.pdf",
     "저: 환경부가 교체 대상으로 본 사용 연한\n기준: 공공급속충전기 내구연한\n고: 미국 버몬트 V2X 분석의 가정",
     "[원문 확인] 양방향 완속충전기만의 수명 자료는 찾지 못했다.", "0"),
    ("충전 상한 SoC", 0.80, 0.90, 1.00, "%", "KIT 셀 수명시험 " + KIT,
     "저: 임시값\n기준: 90%까지만 충전한 셀이 100%까지 충전한 셀보다 오래 감\n고: 배터리의 끝", "[원자료 계산] 저는 근거가 약해 교체가 필요하다.", "0%"),
    ("출발 최소 SoC", 0.20, 0.30, 0.40, "%",
     "기준: UTS 보고서 23쪽 https://opus.lib.uts.edu.au/rest/bitstreams/955842e9-b47e-4e5d-a327-60a459000345/retrieve\n저: 파이낸셜뉴스(제주 주행거리) https://www.fnnews.com/news/202606291005221113",
     "저: 바닥 10% + 하루 주행 약 8%(43.0 km × 194 Wh/km ÷ 99.8 kWh)를 올림\n기준: 영국 옥토퍼스 Powerloop의 최소 잔량 보장\n고: 담당 메모의 예시값",
     "[원문 확인] 43.0 km는 제주 전체 차종 평균이다. 전기차 전국 평균은 69.4 km다.", "0%"),
    ("SoC 사용 폭의 상한", "=B17-D18", "=C17-C18", "=D17-B18", "%p", "위 두 행에서 계산",
     "저: 낮은 상한 − 높은 최소\n기준: 90% − 30%\n고: 높은 상한 − 낮은 최소", "이 안에서 이익이 가장 큰 폭은 계산기가 정한다. EV9 롱레인지·7 kW는 28%가 나왔다.", "0%"),
]
for r, row in enumerate(rows, 5):
    *vals, fmt = row
    for c, v in enumerate(vals, 1):
        cell = ws.cell(r, c, v if v != "" else None); cell.border = BOX
        isnum = 2 <= c <= 4
        cell.alignment = num if isnum else wrap
        cell.font = BLUE if isnum and not str(v).startswith("=") else BLACK
        if isnum: cell.number_format = fmt
    ws.cell(r, 1).font = Font(name=F, size=10, bold=True)
    ws.row_dimensions[r].height = max(32, 16 * max(len(vals[7]) // 30 + 1, sum(len(u) // 34 + 1 for u in vals[6].split("\n")), sum(len(u) // 46 + 1 for u in vals[5].split("\n"))))
    if vals[0].startswith(("열화 비용", "추천 구간", "양방향 충전기")):
        for c in (2, 3, 4): ws.cell(r, c).fill = KEY

def table(ws, r0, heads, data, fmts, inputs=(), h=32):
    for c, v in enumerate(heads, 1):
        x = ws.cell(r0, c, v); x.font, x.fill, x.border = HEAD, HFILL, BOX
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[r0].height = 32
    for r, row in enumerate(data, r0 + 1):
        for c, v in enumerate(row, 1):
            x = ws.cell(r, c, v); x.border = BOX; f = fmts.get(c)
            x.alignment = num if f else wrap; x.font = BLUE if c in inputs else BLACK
            if f: x.number_format = f
        ws.row_dimensions[r].height = h


def text(ws, r, t, bold=False, cols=7, h=20):
    x = ws.cell(r, 1, t); x.font = Font(name=F, size=11 if bold else 10, bold=bold); x.alignment = wrap
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=cols); ws.row_dimensions[r].height = h


sys.path.insert(0, str(ROOT / "src"))
from aging_model import CELLS, position, rate, temperature  # noqa: E402
FP, FT, G = position()[0], temperature(), rate()
WIK, ISU = "https://doi.org/10.3390/app8101825", "https://arxiv.org/abs/2307.08382"
w2 = wb.create_sheet("열화 모델")
for c, w in zip("ABCDEFGHIJK", (30, 13, 13, 13, 15, 13, 13, 13, 13, 13, 13)): w2.column_dimensions[c].width = w
w2.sheet_view.showGridLines = False
text(w2, 1, "V2G 때문에 추가로 닳는 몫의 계산", True, 11); w2["A1"].font = Font(name=F, size=14, bold=True)
text(w2, 2, "c_deg(원/kWh) = 팩 가격 × [A × 폭^B] ÷ 20% ÷ 폭 × 위치 배수 × 온도 배수 × 속도 배수. 네 영향이 서로 곱해진다고 본 것은 가정이다.", cols=11)
text(w2, 4, "A. 깊이: 1회 사용에 줄어드는 용량 (25도, 0.5C, 평균 위치로 맞춘 값)", True, 11)
pts = [(w, d, "EV 파우치 65 Ah") for w, d in CELLS["pouch"]]
table(w2, 5, ["자료", "방전 깊이", "d (1회당)", "ln(깊이)", "ln(d)"], [(n, w, f"=ROUND(AVERAGEIF('계산 과정'!$C$37:$C$42,B{r},'계산 과정'!$H$37:$H$42),7)", f"=LN(B{r})", f"=LN(C{r})") for r, (w, d, n) in enumerate(pts, 6)], {2: "0.0%", 3: "0.00000%", 4: "0.000", 5: "0.000"}, inputs=(2,), h=18)
for r, (k_, f_, fm) in enumerate([("A", "=EXP(INTERCEPT(E6:E9,D6:D9))", "0.000E+00"), ("B (2배 깊으면 2^B배 닳음)", "=SLOPE(E6:E9,D6:D9)", "0.000"), ("R² (로그)", "=RSQ(E6:E9,D6:D9)", "0.000")], 12):
    w2.cell(r, 1, k_).font = BLACK; x = w2.cell(r, 2, f_); x.font = BLACK; x.number_format = fm
text(w2, 15, "출처: Hosen 외 2026, https://doi.org/10.3390/wevj17050244 그림 3에서 읽음(0.78C, 25도). 중고 셀(처음 용량의 약 94%)이고, 25도 셀 12개 중 급격히 떨어진 3개는 뺐고, 곡선에는 0.78C로 시험한 셀만 썼다. 40%보다 얕은 쪽은 곡선을 늘린 값이다.", cols=11, h=32)
text(w2, 17, "B. SoC 위치 배수 (10% 구간별, 전체 폭 평균 = 1에 맞춘 값)", True, 11)
table(w2, 18, ["구간"] + [f"{i*10}~{i*10+10}%" for i in range(10)], [["배수"] + [round(float(x), 3) for x in FP]], {i: "0.00" for i in range(2, 12)}, inputs=range(2, 12), h=18)
text(w2, 20, f"10~90%는 Wikner 2018 표 2와 식 1~3 ({WIK}, 하이브리드차용 NMC+LMO 26 Ah 파우치), 양 끝은 KIT ({KIT}). 0~10%의 큰 값은 실리콘이 든 셀에서 나온 값이고, 10% 아래는 어차피 쓰지 않는다.", cols=11, h=32)
text(w2, 22, "C. 온도와 속도 배수", True, 11)
table(w2, 23, ["배터리 온도 (도)"] + [a for a, _ in sorted(FT.items())] + ["제주 대상일"], [["배수"] + [round(b, 3) for _, b in sorted(FT.items())] + [1.62]], {i: "0.00" for i in range(2, 7)}, inputs=range(2, 7), h=18)
text(w2, 25, f"KIT 10~90% 시험 ({KIT}). 제주 대상일(2025~2026 봄·가을 주말·공휴일 102일) 9~23시의 시간별 기온(평균 19.2도, Open-Meteo 재분석 자료)에 배수를 대입해 평균했다. 배터리 온도가 기온과 같다고 본 값이다.", cols=11, h=32)
w2.cell(26, 1, "속도 계수 G").font = BLACK; x = w2.cell(26, 2, round(G, 4)); x.font = BLUE; x.number_format = "0.000"
w2.cell(27, 1, "충전기 출력 (kW)").font = BLACK; x = w2.cell(27, 2, 7); x.font = BLUE
w2.cell(28, 1, "속도 배수").font = BLACK; x = w2.cell(28, 2, "=EXP(B26*(B27/'가정표'!C5-0.5))"); x.font = BLACK; x.number_format = "0.00"
text(w2, 29, "0.5C를 1로 본 배수. 7 kW는 약 0.07C인데 시험은 0.33C까지만 있어 그보다 느린 쪽은 곡선을 늘린 값이다.", cols=11)
text(w2, 30, "D. 추천 구간 (EV9 롱레인지, SoC 30→58%)", True, 11)
table(w2, 31, ["구간", "폭", "위치 배수", "온도 × 속도", "d (1회당)", "c_deg (원/kWh)"], [("30→58%", .28, "=(0.1*E19+0.1*F19+0.08*G19)/B32", "=F24*B28", "=B12*B32^B13*C32*D32", "='가정표'!C10*E32/0.2/B32")], {2: "0%", 3: "0.00", 4: "0.00", 5: "0.00000%", 6: "#,##0.0"}, inputs=(2,), h=18)
for c in (5, 6): w2.cell(32, c).fill = KEY
text(w2, 34, "E. SoC 창별 열화 비용 c_deg (원/kWh): 세로 = 시작 SoC, 가로 = 끝 SoC", True, 11)
w2.cell(35, 1)
table(w2, 35, ["시작 \\ 끝"] + [i / 100 for i in range(20, 101, 10)],
      [[s / 100] + [(f"='가정표'!$C$10*$B$12*({L}$35-$A{r})^($B$13-1)/0.2*AVERAGE(INDEX($B$19:$K$19,ROUND($A{r}*10,0)+1):INDEX($B$19:$K$19,ROUND({L}$35*10,0)))*$F$24*$B$28" if e > s else None) for e, L in zip(range(20, 101, 10), "BCDEFGHIJ")] for r, s in enumerate(range(10, 91, 10), 36)],
      {1: "0%", **{i: "#,##0" for i in range(2, 11)}}, h=18)
for c in range(2, 11): w2.cell(35, c).number_format = "0%"
text(w2, 46, "읽는 법: 폭이 좁고 SoC가 낮을수록 싸다. 계산 코드: src/aging_model.py, src/ev_cell_model.py", cols=11)
text(w2, 48, "F. 어떤 셀의 자료를 쓰느냐에 따른 차이 (같은 30→58% 구간)", True, 11)
import numpy as np
def ab(p):
    b_, a_ = np.polyfit(np.log([x[0] for x in p]), np.log([x[1] for x in p]), 1); return float(np.exp(a_)), float(b_)
table(w2, 49, ["셀", "A", "B", "c_deg (원/kWh)"], [(n, *ab(CELLS[k]), f"='가정표'!$C$10*B{r}*$B$32^(C{r}-1)/0.2*$C$32*$D$32") for r, (k, n) in enumerate([("pouch", "EV 파우치 65 Ah (기본)"), ("prism", "EV 각형 141 Ah"), ("small", "소형 시험 셀 (Sandia·ISU)")], 50)], {2: "0.00E+00", 3: "0.00", 4: "#,##0.0"}, inputs=(2, 3), h=18)
text(w2, 54, f"소형 셀: Sandia {SNL}, ISU {ISU}. 3 Ah 이하 시험용 셀은 EV 셀보다 훨씬 빨리 닳아 비용을 크게 잡는다.", cols=11)

w4 = wb.create_sheet("제주 조건")
for c, w in zip("ABCDEFG", (34, 13, 13, 13, 15, 15, 70)): w4.column_dimensions[c].width = w
w4.sheet_view.showGridLines = False
text(w4, 1, "제주 조건과 비교 자료", True); w4["A1"].font = Font(name=F, size=14, bold=True)
text(w4, 2, "제주 기온은 '열화 모델' 시트의 온도 배수(1.62)로 반영했다. 아래 A는 제주 봄·가을과 비슷한 20도에서 시험한 다른 셀로, 우리 값이 낙관적인지 비교하는 용도다.", h=34)
text(w4, 4, "A. 20도에서 느리게 시험한 자료", True)
table(w4, 5, ["방전 깊이", "C/50 손실(mAh)", "C/3 손실(mAh)", "C/3 손실률", "사용 몫 손실(mAh)", "사용 몫 (원/kWh)", "설명"],
      [(d, a_, b_, f"=C{r}/240", f"=C{r}-B{r}", (f"='가정표'!$C$10*E{r}/240/0.2/(2000-120)" if b_ > a_ else "구할 수 없음"), m) for r, (d, a_, b_, m) in enumerate([
          (0.25, 20.9, 17.7, "단결정 NMC811/흑연 파우치 셀 240 mAh, 20±2도, 상한 4.20 V, 12,000시간. 그림 4(c)의 점을 눈금으로 읽은 값이라 ±0.5 mAh 정도 오차가 있다."),
          (0.50, 16.5, 22.5, "사용 몫 = 같은 기간에 100% 깊이 환산 120회 쓴 셀과 2,000회 쓴 셀의 손실 차이. 25% 깊이는 차이가 음수라 구할 수 없다."),
          (0.75, 10.4, 20.7, "실험실용 고성능 셀이다. 온도·속도·위치 조건이 달라 크기만 견주는 참고값이다. https://doi.org/10.1149/1945-7111/ac99a6")], 6)],
      {1: "0%", 2: "0.0", 3: "0.0", 4: "0.0%", 5: "0.0", 6: "#,##0"}, inputs=(1, 2, 3), h=48)
text(w4, 10, "B. 그 밖의 제주 자료", True)
table(w4, 11, ["항목", "값", "단위", "시점", "쓰임", "확인", "출처와 주의"], [
    ("제주 자동차 일평균 주행거리", 43.0, "km/일", "2025", "출발 최소 SoC", "원문 확인", "전체 차종 평균이다. https://www.fnnews.com/news/202606291005221113"),
    ("제주 V2G 실증 차량", 100, "대", "2026~2027", "차종 선택", "원문 확인", "쏘카 20대 + 도민 40대 + 추가 모집 40대(계획). 아이오닉 9·EV9. https://www.fnnews.com/news/202610141511338132"),
    ("전기차 구매 시 V2G 참여 추가 지원", 100, "만 원", "2026", "충전기 비용 참고", "원문 확인", "충전기 가격이 아니라 차량 구매 지원이다. https://m.go.seoul.co.kr/news/2026/04/22/20260422022002"),
    ("제주도가 예상한 차주 편익", 84, "만 원/년", "2025", "결과 비교", "원문 확인", "V2G 도매시장 참여 편익 전망치. 계산 조건은 기사에 없고, 우리 과제처럼 주말만 본 값인지도 알 수 없다. https://www.electimes.com/news/articleView.html?idxno=358939"),
    ("제주대 사용후 배터리 열화시험", "25, 45", "도", "2026", "보조 근거", "초록 확인", "실제 전기차에서 쓴 모듈을 0.5C·1C로 시험. 온도·속도가 높고 쉬는 시간이 없을수록 빨리 열화된다고 보고. 수치는 본문을 구해야 쓸 수 있다. KCI ART003325102"),
], {2: "General"}, inputs=(2,), h=48)

import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from ev_cell_model import t as EV, fpos
w5 = wb.create_sheet("계산 과정", 1)
for c, w in zip("ABCDEFGH", (7, 34, 16, 14, 16, 16, 16, 16)): w5.column_dimensions[c].width = w
w5.column_dimensions["I"].width = 60; w5.column_dimensions["J"].width = 46
w5.sheet_view.showGridLines = False
M = "'열화 모델'!"; GA = "'가정표'!"
text(w5, 1, "열화 비용은 이렇게 계산했다 (공항 주차 EV9, SoC 30→58%, 기준값)", True, 10); w5["A1"].font = Font(name=F, size=14, bold=True)
text(w5, 2, "한 번 쓸 때 배터리 값이 얼마나 깎이는지 구해, 그때 쓴 전력량으로 나눈다. 검은 숫자는 수식이라 칸을 누르면 계산식이 보인다.", cols=10)


def steps(r0, data):
    for c, v in enumerate(["순서", "무엇을", "값", "단위", "계산 방법", None, None, None, None, "출처"], 1):
        x = w5.cell(r0, c, v); x.font, x.fill, x.border = HEAD, HFILL, BOX; x.alignment = Alignment(horizontal="center", vertical="center")
    w5.merge_cells(start_row=r0, start_column=5, end_row=r0, end_column=9)
    for r, (n, v, f, u, how, src, link) in enumerate(data, r0 + 1):
        for c, z in enumerate([r - r0, n, v, u, how, None, None, None, None, src], 1):
            x = w5.cell(r, c, z); x.border = BOX; x.font = BLACK; x.alignment = num if c == 3 else wrap
        w5.cell(r, 3).number_format = f; w5.merge_cells(start_row=r, start_column=5, end_row=r, end_column=9)
        if link: w5.cell(r, 10).hyperlink = link; w5.cell(r, 10).font = Font(name=F, size=10, color="0563C1", underline="single")
        w5.row_dimensions[r].height = 20 if len(how) < 62 and len(src) < 28 else 36


EVL = "https://doi.org/10.3390/wevj17050244"
text(w5, 4, "A. 1 kWh당 열화 비용", True, 10)
steps(5, [
    ("배터리 팩 가격", f"={GA}C9", "#,##0", "$/kWh", "전기 승용차 팩 세계 평균", "BloombergNEF 2026년 조사", SRC_BNEF),
    ("환율", f"={GA}C7", "#,##0.0", "원/$", "2026년 1~11월 월평균의 평균", "x-rates", usd_url),
    ("배터리 용량", f"={GA}C5", "0.0", "kWh", "EV9 롱레인지 제원", "기아 EV9 제원", "https://www.kia.com/kr/vehicles/ev9/specification"),
    ("배터리 전체 값", "=C6*C7*C8", "#,##0", "원", "① × ② × ③", "계산", None),
    ("쓰는 폭", f"={M}B32", "0%", "", "SoC 30→58%. 1년에 남는 돈이 가장 큰 폭을 계산기가 찾은 값", "제주 SMP, 전력거래소 (공공데이터포털)", "https://www.data.go.kr/data/15131225/openapi.do"),
    ("깊이 28%로 한 번 쓸 때 줄어드는 용량", f"={M}B12*C10^{M}B13", "0.00000%", "", "깊이 40·60·70·80% 시험값을 곡선 A × 폭^B로 이어 28%에서 읽음 (아래 C)", "Hosen 외 2026, 그림 3 (EV 파우치 65 Ah)", EVL),
    ("SoC 위치 배수", f"={M}C32", "0.00", "배", "SoC 10% 구간별 손실을 10~90% 평균으로 나눈 뒤, 30~58%에서 평균", "Wikner·Thiringer 2018, 식 1~3과 표 2", WIK),
    ("온도 배수", f"={M}F24", "0.00", "배", "25도를 1로 본 온도별 손실에 제주 봄·가을 휴일의 시간별 기온을 대입해 평균", "KIT 셀 수명시험 (기온: Open-Meteo)", KIT),
    ("충전 속도 배수", f"={M}B28", "0.00", "배", "7 kW ÷ 99.8 kWh = 0.07C. 0.5C를 1로 본 속도별 손실 곡선에서 읽음", "KIT 셀 수명시험", KIT),
    ("한 번 쓸 때 실제로 줄어드는 용량", "=C11*C12*C13*C14", "0.00000%", "", "⑥ × ⑦ × ⑧ × ⑨", "계산", None),
    ("배터리 값을 다 쓴 것으로 보는 용량 감소", 0.2, "0%", "", "용량이 처음의 80%로 줄면 수명이 끝난 것으로 봄 (배터리 시험에서 흔히 쓰는 기준)", "같은 기준을 쓴 예: ISU 2023, 표 4", ISU),
    ("한 번 쓸 때 깎이는 배터리 값", "=C9*C15/C16", "#,##0", "원", "④ × ⑩ ÷ ⑪", "계산", None),
    ("그때 쓰는 전력량", "=C8*C10", "0.0", "kWh", "③ × ⑤", "계산", None),
    ("1 kWh당 열화 비용 c_deg", "=C17/C18", "#,##0.0", "원/kWh", "⑫ ÷ ⑬. 가정표의 기준값과 같다", "계산", None)])
w5["C16"].font = BLUE; w5["C19"].fill = KEY
text(w5, 21, "B. 저·기준·고가 달라지는 이유", True, 10)
for c, v in enumerate(["", "", "저", "기준", "고"], 1):
    x = w5.cell(22, c, v or None); x.font, x.fill, x.border = HEAD, HFILL, BOX; x.alignment = Alignment(horizontal="center")
for r, (n, v, f) in enumerate([("팩 가격 ($/kWh)", "BCD", "#,##0"), ("배터리 셀 자료", ("각형 141 Ah", "파우치 65 Ah", "파우치, 얕은 이득 없음"), None), ("한 번에 줄어드는 용량", "BCD", "0.00000%"), ("열화 비용 (원/kWh)", "BCD", "#,##0.0")], 23):
    row = {23: 9, 25: 11, 26: 12}.get(r)
    for c, z in enumerate([None, n] + ([f"={GA}{L}{row}" for L in v] if row else list(v)), 1):
        x = w5.cell(r, c, z); x.border = BOX; x.font = BLACK; x.alignment = num if c > 2 and f else wrap
        if f and c > 2: x.number_format = f
w5.row_dimensions[24].height = 32
text(w5, 27, "기준값이 정답이라는 뜻은 아니다. 발표에서는 저~고 범위를 함께 말하는 것이 안전하다. 전에 쓰던 소형 시험 셀로 계산하면 44.8원으로 고보다도 크지만, 차량용 셀이 아니라 범위에서 뺐다.", cols=10, h=34)
text(w5, 29, "C. 깊이별 감소량을 논문 그림에서 구한 과정 (EV 파우치 65 Ah, 25도)", True, 10)
text(w5, 30, "① 논문 그림 3에서 셀마다 100회 간격의 남은 용량(SoH)을 색으로 구분해 읽었다(src/digitize_ev_cells.py). ② 200~1,200회 구간의 기울기를 구해 1회(FEC, 배터리 용량만큼 충·방전)당 손실로 삼았다.", cols=10, h=34)
text(w5, 31, "③ 방전 깊이를 곱해 '한 번 쓸 때'의 손실로 바꾸고, 시험의 SoC 위치와 속도(0.78C) 영향을 나눠 없앴다. ④ 깊이별로 평균해 '열화 모델' 시트 A의 네 점으로 썼다.", cols=10, h=34)
text(w5, 32, "뺀 셀: N13, N26, N28은 400회 안에 용량이 급격히 떨어졌다. N15는 이 구간에서 선이 겹쳐 2점 이상 읽히지 않았다. 온도가 다르거나 0.4C로 시험한 셀은 곡선에 넣지 않았다.", cols=10, h=34)
x = w5.cell(33, 1, "출처: Hosen, Samadi, Raza, Berecibar, A Data-Driven Approach to Map the Aging of Two Types of Dismantled Commercial High-Energy NMC Cells, World Electric Vehicle Journal 17(5), 244, 2026. " + EVL)
x.hyperlink = EVL; x.font = Font(name=F, size=10, color="0563C1", underline="single"); x.alignment = wrap; w5.merge_cells("A33:J33"); w5.row_dimensions[33].height = 34
table(w5, 36, ["셀", "시험 SoC 구간", "방전 깊이", "읽은 점 수", "FEC 1회당 손실", "위치 배수", "속도 배수", "맞춘 d (1회당)"],
      [(i, f"{s:.0%}~{s+w:.0%}", float(w), int(n), round(float(pf), 8), round(float(fpos(s, w)), 4), "=EXP('열화 모델'!$B$26*(0.78-0.5))", f"=E{r}*C{r}/F{r}/G{r}")
       for r, (i, w, s, n, pf) in enumerate(EV[(EV.cell == 65) & (EV["T"] == 25) & ~EV["제외"] & (EV.C > .5)][["id", "w", "s", "n", "per_fec"]].itertuples(index=False), 37)],
      {3: "0%", 4: "0", 5: "0.00000%", 6: "0.00", 7: "0.00", 8: "0.00000%"}, inputs=(3, 4, 5, 6), h=18)

w3 = wb.create_sheet("한국은행 보고서 확인")
sheet(w3, "차별점 확인: 한국은행 제주 출력제한 완화 보고서(제2025-35호)",
      "보고서 38쪽 전체 글자를 추출해 확인했다. 그림 안의 글자는 빠졌을 수 있다. 원문: https://www.bok.or.kr/portal/bbs/P0002353/view.do?nttId=10094617&menuNo=200433",
      ["확인 항목", "결과", "쪽", "우리 과제와의 관계"], [30, 70, 8, 60])
for r, row in enumerate([
    ("배터리 열화 비용을 돈으로 반영했나", "본문에서 찾지 못했다. '열화', '노화'라는 말이 한 번도 나오지 않는다.", "전체", "열화 비용을 원/kWh로 넣어 폭별 손익을 계산하는 것은 차별점이 된다."),
    ("열화를 다른 방식으로 다뤘나", "배터리 수명을 위해 방전심도(DOD)를 70%로 제한했다. 70%를 고른 비용 근거는 본문에서 찾지 못했다.", "16", "'왜 70%인가'를 비용으로 따져 보는 과제라고 설명할 수 있다."),
    ("V2G를 다뤘나", "다뤘다. 2038년 전기차의 44.4%가 접속하고, 그 용량의 50%가 부하이전에 참여한다고 가정했다.", "16, 22", "'V2G를 처음 다룬다'고 하면 안 된다."),
    ("편익을 돈으로 계산했나", "BESS는 계산했다(첫 BESS 최대 연 231.9억 원). 전기차의 원 단위 비용·편익은 찾지 못했다.", "26", "차량 1대 기준 손익은 겹치지 않는다."),
    ("낮에 차가 연결돼 있나", "제주 충전은 저녁 19~22시에 가장 많고, 낮 10~17시에는 주행이 일정 수준 유지된다고 봤다.", "16", "기획안의 '주말 낮 연결' 가정과 부딪힐 수 있다. 이 자료는 주말을 따로 나누지 않았으므로 별도 근거가 필요하다."),
], 5):
    for c, v in enumerate(row, 1):
        cell = w3.cell(r, c, v); cell.font = Font(name=F, size=10, bold=(c == 1)); cell.alignment = wrap; cell.border = BOX
    w3.row_dimensions[r].height = 50

for s in wb:
    s.page_setup.orientation = "landscape"; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(OUT); print("saved", OUT)
