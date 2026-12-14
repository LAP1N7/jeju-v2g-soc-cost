"""차량 탑재 컨버터의 비용 근거와 모델 적용 방법 → docs/컨버터_차량탑재_비용과_모델적용.docx"""
import pathlib
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from converter_cost import COST, PROFIT, L
from fig_charger_options import SHARE, WALL
R = pathlib.Path(__file__).resolve().parent.parent
d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2.3); s.top_margin = s.bottom_margin = Cm(2)
for n, z in (("Normal", 10.5), ("Title", 18), ("Heading 1", 13.5)):
    q = d.styles[n]; q.font.name = "맑은 고딕"; q.font.size = Pt(z); q.font.color.rgb = RGBColor(0x14, 0x24, 0x2E); f = q.element.get_or_add_rPr().get_or_add_rFonts(); f.set(qn("w:eastAsia"), "맑은 고딕")
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme"): f.attrib.pop(qn("w:" + a), None)
d.styles["Normal"].paragraph_format.line_spacing = 1.25; d.styles["Normal"].paragraph_format.space_after = Pt(6)
H = lambda t: d.add_heading(t, 1); P = lambda t: d.add_paragraph(t)


def T(rows, W, right=()):
    t = d.add_table(len(rows), len(rows[0])); t.style = "Light Grid Accent 1"
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j); c.width = Cm(W[j]); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.12; p.paragraph_format.keep_with_next = i < len(rows) - 1
            x = p.add_run(v); x.font.size = Pt(9.5); x.bold = i == 0 or j == 0; p.alignment = AL.RIGHT if j in right else AL.LEFT
    d.add_paragraph().paragraph_format.space_after = Pt(0)


man = lambda v: f"{v/1e4:,.1f}만"
d.add_heading("컨버터를 차에 미리 넣으면 V2G 비용이 얼마나 줄어드나", 0)
P(f"벽 충전기에 컨버터를 넣는 현재 방식의 추가비용은 714만 원이다. 차량에 원래 있는 완속충전 장치(OBC)를 공장에서 양방향으로 만들면 추가비용은 약 {COST['차 탑재 기준']/1e4:.0f}만 원으로 추정된다(범위 {COST['차 탑재 저']/1e4:.0f}만~{COST['차 탑재 고']/1e4:.0f}만 원). 이 경우 1년 내내 운영하면 이익이 나고, 봄·가을 주말만 운영하면 여전히 조금 손해이다.")
H("1. 왜 차에 넣으면 싼가")
P("전기차에는 완속 충전을 위해 교류를 직류로 바꾸는 OBC가 이미 있다. 따라서 컨버터를 새로 사는 것이 아니라 이 장치를 양방향으로 만드는 데 드는 차액만 부담하면 된다. 벽 충전기 방식은 같은 역할을 하는 컨버터를 집마다 하나 더 설치하는 셈이다.")
H("2. 실제로 가능한가")
P("이미 판매되는 사례가 있다. 르노는 프랑스에서 양방향 충전 장치를 내장한 르노 5, 르노 4, 세닉, 메간과 알핀 A290을 V2G용 벽 충전기, 전기요금제와 함께 판매한다[4]. 앞서 르노 조에 시제품으로 한 현장 실험에서는 왕복 효율이 85.1%로, 벽 충전기에 컨버터를 둔 방식과 통계적으로 차이가 없었다[5].")
P("모든 회사가 이 방식을 택한 것은 아니다. 폭스바겐이 2026년 6월에 발표한 V2G 상품은 직류 방식이고[6], EV9용 가정용 충전기도 직류 방식이다[3]. 프라운호퍼 연구는 직류 방식이 현재 기술 개발에서 앞서 있지만, 장기적으로는 교류 방식이 가정용에 더 경제적이라고 보았다[1]. 국내 판매 차량 가운데 이 방식으로 V2G가 되는 차가 있는지는 확인하지 못했다.")
P("차가 내보낸 전기는 충전 케이블과 건물 전기선을 거쳐 기존 배전선으로 나간다. 전선은 어느 방향으로든 전기를 보낼 수 있어 새로 깔 필요가 없지만, 다음은 함께 갖춰야 한다.")
for x in ("계량기: 내보낸 전력량을 따로 잴 수 있어야 한다.", "보호 장치: 정전이나 누전 때 전력망과 바로 분리되어야 한다.", "통신과 인증: 차와 충전기가 같은 표준(ISO 15118-20)을 쓰고, 차 안의 장치가 전력망 연결 기준을 만족해야 한다[1].", "배전망 관리: 여러 대가 한꺼번에 내보낼 때 동네 전압이 오르지 않도록 양을 조절해야 한다.", "정산 제도: 내보낸 전기의 가격과 보상 기준이 정해져야 한다."):
    p = d.add_paragraph(x, style="List Bullet"); p.paragraph_format.space_after = Pt(2)
H("3. 참고문헌은 비용을 어떻게 밝혔나")
T([("자료", "밝힌 내용", "구한 방법과 주의점"),
   ("Fraunhofer ISE·ISI (2024) 73쪽", "OBC를 양방향으로 만들 때 비용이 약 10% 오른다.", "배터리 저장장치에서 이미 쓰는 기술이라는 점을 근거로 한 연구진의 판단. 실제 부품 견적은 아니다."),
   ("같은 자료 75쪽 표 12", "교류 벽 충전기는 1,000유로에서 1,100유로로 100유로 오른다. 에너지 관리 장치 250유로가 따로 든다. 직류 방식은 3,000유로이다.", "표에 '연구진 가정'이라고 적혀 있는 목표 가격이다. 지금의 판매가가 아니다."),
   ("CPUC 제출 보고서 (2019) 15쪽 표 2", "10 kW급 양방향 OBC는 2,580달러, 벽 쪽 장치는 900달러이다. 완성차 회사가 대량으로 사면 OBC 값은 40%가 된다.", "델라웨어대가 업체 견적(10개 구매 기준), 공개 가격, 추정을 모은 값. 업체마다 조건이 달라 정확한 비교는 아니라고 밝혔다.")],
  (4.1, 6.4, 6.0))
H("4. 실제로 더 드는 돈")
P("차주가 V2G 때문에 더 내는 돈은 세 가지의 합이다. 환율은 2026년 1~11월 평균(1유로 1,660.1원, 1달러 1,439.4원)을 썼다.")
T([("항목", "저", "기준", "고"), ("OBC를 양방향으로 만드는 값", "14.9만", "14.9만", "148.5만"), ("양방향 벽 충전기 차액", "16.6만", "16.6만", "129.5만"), ("에너지 관리 장치", "0", "41.5만", "0"),
   ("추가비용 합계", *[man(COST[f"차 탑재 {k}"]) for k in ("저", "기준", "고")]), ("1년 부담(8년)", *[man(COST[f"차 탑재 {k}"] / L) for k in ("저", "기준", "고")])], (6.5, 3.3, 3.3, 3.3), (1, 2, 3))
P("저: 관리 장치가 이미 있는 경우. 기준: 관리 장치까지 새로 사는 경우. 두 값의 OBC 차액은 2,580달러 × 40% × 10%로 구했다. 고: OBC와 벽 쪽 장치 값을 모두 V2G 비용으로 본 경우(2,580달러 × 40% + 900달러). 인증, 계량기, 설치비는 자료가 없어 넣지 못했다.")
H("5. 우리 모델에 어떻게 넣나")
P("기획안 식에서 충전기 비용 항만 아래처럼 나누면 된다. 열화 비용, 왕복 효율, SoC 폭은 그대로 쓴다.")
q = P("연 순편익 = D × [η·E·p_high − E·p_low − E·c_deg(w)] − (C_OBC + C_EVSE + C_EMS) ÷ L"); q.alignment = AL.CENTER; q.runs[0].bold = True
T([("기호", "뜻", "벽 충전기(현재)", "차 탑재(기준)"), ("C_OBC", "차 안 장치를 양방향으로 만드는 값", "0", "14.9만 원"), ("C_EVSE", "벽 충전기 차액", "714만 원", "16.6만 원"), ("C_EMS", "에너지 관리 장치", "포함", "41.5만 원"), ("L", "사용 연수", "8년", "8년")], (2.2, 6.6, 3.8, 3.8), (2, 3))
P("C의 손익 결과(2026년 SMP, 이득 나는 날만 운영)에 이 비용을 넣은 결과는 다음과 같다.")
sg = lambda v: f"{v/1e4:+,.1f}만 원"
T([("운영 범위", "충전기 빼기 전 이익", "벽 충전기 714만", "차 탑재 저", "차 탑재 기준", "차 탑재 고")] + [(k, f"{p/1e4:.1f}만 원", *[sg(p - COST[c] / L) for c in ("벽 충전기(지금)", "차 탑재 저", "차 탑재 기준", "차 탑재 고")]) for k, p in PROFIT.items()], (3.6, 2.8, 2.7, 2.5, 2.6, 2.6), (1, 2, 3, 4, 5))
P("폭과 열화 비용은 그대로이므로 최적 SoC 폭(20~25%)은 바뀌지 않는다. 바뀌는 것은 충전기 비용을 넣었을 때의 손익이다. 기준값에서는 1년에 약 9.1만 원 이상 벌어야 본전이며, 봄·가을 주말만으로는 부족하고 1년 내내 이득 나는 날을 골라 운영해야 이익이 난다.")
H("6. 적용할 때 지킬 점")
for x in ("결과표에서 '벽 충전기(현재)'와 '차 탑재(미래 시나리오)'를 나눠 보여 준다. 현재 EV9용 가정용 양방향 충전기는 직류 방식이므로[3] 주된 결과는 714만 원으로 계산한다.",
          "차 탑재 비용은 목표 가격과 추정을 합친 값이다. '가능성이 있다'는 정도로 표현하고 저·기준·고를 함께 적는다.",
          "'1년 전체'는 평일 낮에도 차가 연결되어 있고 열화 비용이 봄·가을과 같다고 가정한 값이다. 2026년 1월 1일~12월 13일 제주 SMP로 다시 계산해 같은 결과를 확인했고(138,269원), 달마다 다른 기온을 넣으면 134,638원으로 약 3% 줄어든다."):
    p = d.add_paragraph(x, style="List Bullet"); p.paragraph_format.space_after = Pt(3)
H("7. 벽 충전기 1대를 여러 대가 나눠 쓰면")
P("아파트나 공영주차장에서는 전력변환 본체 1대에 케이블을 여러 개 연결할 수 있다. 미국 Rhombus는 본체 1대에 디스펜서를 5대까지 직렬로 잇고 V2G도 지원하는 제품을 2021년에 내놓았다[7]. 이미 팔린 직류 방식 차량에도 쓸 수 있다는 점이 차 탑재 방식과 다르다.")
P("7 kW 충전기 1대를 2대가 차례로 쓰면 차 1대가 부담하는 추가비용은 714만 원에서 357만 원으로 줄어든다. 이익도 함께 줄어든다. 혼자 쓸 때는 가장 싼 시간에 충전하고 가장 비싼 시간에 방전하지만, 나눠 쓰면 가격차가 작은 시간까지 써야 하기 때문이다.")
T([("운영 범위", "혼자 쓸 때 이익(1년)", "2대가 나눌 때 1대 몫", "줄어드는 비율", "비용을 뺀 연 손익(1대 몫)")] + [(k, f"{PROFIT[k]/1e4:.1f}만 원", f"{SHARE[k]/1e4:.1f}만 원", f"{SHARE[k]/PROFIT[k]-1:.0%}", sg(SHARE[k] - WALL[1] / 2 / L)) for k in PROFIT], (3.8, 3.3, 3.4, 2.6, 3.7), (1, 2, 3, 4))
P("이득 나는 날만 운영하고, 나눠 쓸 때 가장 유리한 폭(15%)으로 바꿔 계산한 값이다. 케이블을 늘리는 값과 전환 장치 값은 자료가 없어 넣지 못했으므로 실제 손익은 이보다 나쁘다. 2대 모두 낮부터 저녁까지 연결되어 있어야 한다는 조건도 붙는다.")
d.add_picture(str(R / "docs/그래프5_충전기방식별_본전.png"), width=Cm(16.2)); d.paragraphs[-1].alignment = AL.CENTER; d.paragraphs[-1].paragraph_format.keep_with_next = True
q = P("그림 1. 충전기 방식별 추가비용과 8년 동안 버는 돈(1년 전체, 이득 나는 날만 운영)"); q.alignment = AL.CENTER; q.runs[0].font.size = Pt(9.5)
P("공유 방식은 대당 설비비를 낮추지만 7 kW 1대로는 본전에 이르지 못한다. 추가비용을 저(193만 원)로 잡아도 1대 몫이 96만 원이어서 8년 이익 63만 원보다 많다. 50 kW 이상의 대형 본체는 kW당 가격이 크게 낮아지면 가능성이 있으나, 가격 자료를 찾지 못해 계산하지 않았다.")
H("보고서에 쓸 문장")
P("\"현재의 벽 충전기 방식(추가비용 714만 원)으로는 어떤 운영 조건에서도 비용을 회수하기 어렵다. 차량의 완속충전 장치를 출고 단계에서 양방향으로 만들면 추가비용은 약 73만 원(31만~278만 원)으로 추정되며, 이때는 1년 내내 이득이 나는 날을 골라 운영하면 연 약 4.7만 원의 이익이 가능하다.\"")
P("\"충전기 1대를 2대가 나눠 쓰면 대당 설비비는 절반이 되지만, 가격차가 작은 시간까지 써야 해 대당 이익도 1년 전체 기준 약 43% 줄어든다. 따라서 7 kW급 공유만으로는 비용을 회수하기 어렵다.\"")
H("참고문헌")
for i, x in enumerate(("Fraunhofer ISE·ISI, Study on the \"Potential of a full EV-power-system-integration in Europe & how to realise it\", Transport & Environment 의뢰, 2024-10-30, 73·75쪽. https://uploads.transportenvironment.org/production/files/2024_10_Study_V2G_EU-Potential_Final.pdf",
    "Final Report of the Vehicle to Grid Alternating Current Interconnection Subgroup, CPUC R.17-07-007, 2019-12-11, 15쪽. https://docs.cpuc.ca.gov/PublishedDocs/Efile/G000/M325/K636/325636696.PDF",
    "Wallbox, Quasar 2 사전 예약 보도자료(EV9용 직류 양방향 충전기, 설치비 별도 6,440달러부터), 2025-03-04. https://wallbox.com/en/newsroom/pre-order-quasar-2-bidirectional-ev-charger",
    "Renault Retail Group, La recharge bidirectionnelle : tout ce qu'il faut savoir. https://www.retail-renault-group.fr/blog/la-recharge-bidirectionnelle-tout-ce-quil-faut-savoir",
    "Schram 외, Empirical Evaluation of V2G Round-trip Efficiency, SEST 2020. https://doi.org/10.1109/SEST48500.2020.9203459",
    "Volkswagen Group, Volkswagen Group and Elli bring Vehicle-to-Grid offer to the volume market, 2026-06-23. https://www.volkswagen-group.com/en/press-releases/volkswagen-group-and-elli-bring-vehicle-to-grid-offer-to-the-volume-market-20489",
    "Rhombus Energy Solutions Announces the General Availability of its Breakthrough Serial Switching DC Fast Charger Dispenser, 보도자료, 2021-08-26. https://www.prweb.com/releases/rhombus-energy-solutions-announces-the-general-availability-of-its-breakthrough-serial-switching-dc-fast-charger-dispenser-880297174.html"), 1):
    p = P(f"[{i}] {x}"); p.runs[0].font.size = Pt(9); p.paragraph_format.space_after = Pt(3)
d.core_properties.author = ""; d.core_properties.title = "차량 탑재 컨버터 비용과 모델 적용"; d.save(R / "docs/컨버터_차량탑재_비용과_모델적용.docx"); print("saved")
