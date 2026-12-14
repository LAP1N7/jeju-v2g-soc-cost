"""보고서용 '가정 근거'와 '한계' 문단 초안 → docs/B_보고서문단_가정근거_한계.docx"""
import pathlib
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

R = pathlib.Path(__file__).resolve().parent.parent
d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.3)
for n, z in (("Normal", 10.5), ("Heading 1", 15), ("Heading 2", 12)):
    q = d.styles[n]; q.font.name = "맑은 고딕"; q.font.size = Pt(z); q.font.color.rgb = RGBColor(0x14, 0x24, 0x2E); q.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "맑은 고딕")
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme"): q.element.rPr.rFonts.attrib.pop(qn("w:" + a), None)
d.styles["Normal"].paragraph_format.line_spacing = 1.25; d.styles["Normal"].paragraph_format.space_after = Pt(7)
H = lambda t, l=2: d.add_heading(t, l); P = lambda t: d.add_paragraph(t)

H("가정 근거", 1)
P("손익 계산에 쓴 값은 표 1과 같다. 기준은 계산에 쓴 값이고, 저와 고는 자료나 조건을 바꿨을 때 나올 수 있는 작은 값과 큰 값이다.")
c = d.add_paragraph("표 1. 비용 가정"); c.paragraph_format.space_after = Pt(3); c.runs[0].bold = True
T = [("항목", "저", "기준", "고", "단위"), ("배터리 용량", "76.1", "99.8", "110.3", "kWh"), ("왕복 효율", "79", "87", "88", "%"), ("배터리 팩 가격", "88", "104", "130", "$/kWh"), ("열화 비용(SoC 30→58%)", "5.5", "11.6", "25.5", "원/kWh"), ("양방향 충전기 추가비용", "193", "714", "1,295", "만 원"), ("충전기 수명", "5", "8", "10", "년"), ("충전 상한 SoC", "80", "90", "100", "%"), ("출발 최소 SoC", "20", "30", "40", "%")]
t = d.add_table(len(T), 5); t.style = "Light Grid Accent 1"; t.alignment = 1
for i, row in enumerate(T):
    for j, v in enumerate(row):
        x = t.cell(i, j); x.width = Cm((6, 2.2, 2.2, 2.2, 2.4)[j]); p = x.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.15
        r = p.add_run(v); r.font.size = Pt(9.5); r.bold = i == 0 or j in (0, 2); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if 0 < j < 4 else WD_ALIGN_PARAGRAPH.LEFT
d.add_paragraph().paragraph_format.space_after = Pt(0)

H("차량과 SoC 범위")
P("배터리 용량은 제주 V2G 실증 차종의 제원에서 가져왔다. EV9 롱레인지의 99.8 kWh를 기준으로 하고, EV9 스탠다드와 아이오닉 9의 값을 각각 저와 고로 두었다. 출발 최소 SoC 30%는 영국 옥토퍼스의 V2G 요금제가 보장하는 최소 잔량을 따랐다[1]. 충전 상한 90%는 수명시험에서 90%까지만 충전한 셀이 100%까지 충전한 셀보다 오래 간 결과를 근거로 정했다[2]. 따라서 V2G에 쓸 수 있는 SoC 폭은 최대 60%이다.")
H("왕복 효율")
P("왕복 효율은 충전기와 배터리 손실을 함께 잰 현장 실험의 87.0%를 썼다[3]. 닛산 리프를 3×16 A로 SoC 25~75% 구간에서 충·방전한 값이며, 시험 당시 평균 기온이 15.3도로 제주의 봄·가을과 비슷하다. 같은 실험에서 충전 세기를 4분의 1로 낮추면 79.2%까지 떨어졌으므로 이를 저로 두었다.")
H("열화 비용")
P("열화 비용은 V2G로 한 번 충·방전할 때 줄어드는 용량을 배터리 가격으로 환산한 뒤 그때 쓴 전력량으로 나누어 구했다. 총 수명을 사용량으로 나누는 방식은 얕게 쓰든 깊게 쓰든 1 kWh당 비용이 같아지므로, 방전 깊이에 따라 달라지는 열화를 직접 반영했다. 용량이 20% 줄면 배터리 팩의 가치를 모두 쓴 것으로 보았고, 팩 가격은 BloombergNEF의 2026년 조사에서 전기 승용차 평균인 104달러/kWh를 적용했다[4].")
P("방전 깊이의 영향은 전기차에서 떼어낸 65 Ah 파우치형 NMC 셀의 수명시험에서 구했다[5]. EV9도 NCM 파우치 셀을 쓰며, 이 시험은 깊이 40, 60, 70, 80%를 비교했다. 논문의 그래프에서 값을 읽어 곡선으로 이은 결과, 깊이가 2배가 되면 한 번에 줄어드는 용량은 약 4.4배가 되었다. 여기에 SoC 위치[6], 온도와 충전 속도[2]의 영향을 배수로 곱했다. 온도는 제주 봄·가을 주말·공휴일 102일의 시간별 기온을 대입했고, 속도는 7 kW 완속 충전을 기준으로 했다. 그 결과 SoC 30→58% 구간의 열화 비용은 11.6원/kWh로 계산되었다.")
P("저 5.5원은 같은 논문의 각형 셀 자료와 중국 평균 팩 가격을, 고 25.5원은 유럽 평균 팩 가격과 함께 깊이 40%보다 얕게 써도 열화가 더 줄지 않는다는 조건을 적용한 값이다.")
P("셀에서 구한 이 식이 차량 팩에도 맞는지는 미국 EPRI의 시험으로 확인했다[10]. 이 시험은 같은 하이브리드차 팩 2개를 같은 기간 동안 30도에서 사용하면서, 한쪽은 주행만, 다른 쪽은 주행과 V2G를 함께 했다. V2G를 한 팩의 용량이 5.6%p 더 줄었다. 같은 조건을 식에 넣으면 이 감소량의 81%가 예측되며, 소형 시험 셀로 만든 식은 2.3배로 크게 예측했다.")
H("양방향 충전기")
P("추가비용은 일반 완속충전기와의 차액이며, 직류를 교류로 바꾸는 컨버터가 벽 충전기에 들어가는 직류 방식을 기준으로 했다. 영국 가정용 V2G 실증에서 보고된 3,700파운드(약 714만 원)를 기준으로 했다[7]. 수명은 국내 공공급속충전기의 내구연한인 8년을 적용했다[8]. 이를 나누면 1년에 약 89만 원이다.")
H("선행 연구와의 차이")
P("한국은행의 제주 출력제한 완화 보고서는 V2G를 다루면서 배터리 수명을 위해 방전 깊이를 70%로 제한했지만, 열화를 금액으로 환산한 부분은 본문에서 찾지 못했다[9]. 이 과제는 폭에 따른 열화 비용을 원/kWh로 계산해 어디까지 쓰는 것이 이익인지 비교했다.")

H("한계", 1)
H("배터리 자료")
P("EV9 셀 자체의 공개 수명자료를 찾지 못해 종류와 크기가 비슷한 셀로 대신했다. 시험에 쓰인 셀은 초기 용량의 약 94%가 남은 중고 셀이고, 25도에서 시험한 12개 중 400회 안에 용량이 급격히 떨어진 3개는 곡선에서 제외했다. 상태가 나쁜 배터리라면 실제 비용은 더 클 수 있다. 깊이 40%보다 얕은 구간은 시험값이 없어 곡선을 늘려 추정했으며, SoC 위치와 온도·속도의 영향은 다른 종류의 셀에서 가져왔다. 온도와 속도는 3 Ah 원통형 셀의 값이다. 65 Ah 셀의 15도 시험에서는 25도보다 2.1배 빨리 닳아 원통형 셀의 2.0배와 비슷했으나, 141 Ah 셀에서는 차이가 나타나지 않았다. 느린 충전의 이득도 셀마다 크게 달랐다. 세워 둘 때 생기는 열화를 이 자료에서 분리할 수 없어, 기준값에는 V2G와 무관한 열화가 일부 포함되어 있다.")
P("이러한 불확실성을 확인하기 위해 열화 비용을 저·기준·고로 바꿔 계산했다(그림 1). 대상일마다 매번 운영할 때 최적 폭은 각각 25.0%, 21.0%, 14.5%였고, 손익분기 폭은 48.0%, 40.5%, 32.0%였다. 열화 비용을 높게 잡아도 이익이 나는 폭은 남아 있으나, 최적 폭의 연 순편익은 약 3만 1천 원에서 1만 4천 원으로 줄었다.")
d.add_picture(str(R / "docs/그래프4_열화비용_민감도.png"), width=Cm(16)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; d.paragraphs[-1].paragraph_format.keep_with_next = True
c = d.add_paragraph("그림 1. 열화 비용에 따른 SoC 사용 폭별 연 순편익(충전기 비용 제외)"); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.runs[0].font.size = Pt(9.5)
P("네 가지 영향을 곱한 것도 가정이다. 원통형 셀 시험에서 확인한 결과 10도에서는 실제 열화가 곱한 값의 1.0~1.3배였으나, 0도에서는 1.8~2.4배, 40도에서 100%까지 충전한 경우에는 3.1배였다. 따라서 이 식은 봄·가을의 완속 충전에만 쓰고 한겨울이나 한여름에는 적용하지 않는 것이 좋다.")
P("팩은 여러 셀로 이루어져 약한 셀과 온도 차이의 영향을 받는다. 팩 시험과의 차이(1.24배)를 반영하면 열화 비용은 11.6원에서 14.4원/kWh로, 매번 운영할 때의 손익분기 폭은 40.5%에서 37.5%로 바뀐다. 저·고 범위 안의 변화이며, 검증에 쓴 팩은 2014년경의 하이브리드차용이고 팩도 2개뿐이어서 EV9에 그대로 적용하기는 어렵다.")
H("충전기 비용")
P("국내 양방향 완속충전기의 판매 가격을 찾지 못해 영국과 미국 자료를 썼다. 가장 낮은 값(193만 원, 10년)을 적용해도 1년에 약 19만 원이 들어, 1년에 4만 원 안팎인 가격차 이익만으로는 회수하기 어렵다. 위의 최적 폭과 손익분기 폭은 충전기 비용을 제외한 결과이다.")
P("가정을 하나씩 저·고로 바꿔 보면 결론에 가장 큰 영향을 주는 값은 충전기 추가비용이다. 1년 내내 이득이 나는 날만 운영할 때 연 순편익은 충전기 추가비용에 따라 약 138만 원, 충전기 수명에 따라 약 71만 원 달라진다. 열화 비용에 따른 차이는 약 6만 원이다. 벽 충전기 방식에서는 조사한 범위의 가장 유리한 값을 모두 적용해도 1년에 약 2만 원 손해이다.")
P("컨버터를 차에 미리 넣으면 결론이 달라질 수 있다. 전기차에는 완속충전 장치(OBC)가 이미 있어 이를 양방향으로 만드는 차액만 들기 때문이다. 프라운호퍼 연구소는 OBC 비용이 약 10%, 벽 충전기가 100유로 오르고 에너지 관리 장치에 250유로가 든다고 보았다[11]. 여기에 미국 자료의 OBC 가격[12]을 적용하면 추가비용은 약 73만 원(31만~278만 원)으로 추정된다. 이 값을 쓰면 1년 내내 이득이 나는 날만 운영할 때 연 약 4.7만 원의 이익이 나지만, 봄·가을 주말만 운영하면 약 6만 원 손해이다. 이 방식은 이미 상용화 사례가 있다. 르노는 프랑스에서 양방향 충전 장치를 내장한 르노 5 등의 차량을 V2G용 충전기, 요금제와 함께 판매하고 있다[14]. 반면 폭스바겐이 2026년에 발표한 V2G 상품[15]과 EV9용 가정용 양방향 충전기[13]는 벽 충전기에 컨버터를 두는 방식이다. 내보낸 전기는 기존 배전선을 그대로 쓰지만, 양방향 계량기와 정전 시 분리하는 보호 장치, 전력망 연결 인증, 정산 기준이 함께 필요하다. 위 추가비용은 연구진이 가정한 목표 가격이며 이러한 비용은 포함하지 않았다. 따라서 주된 결과에는 714만 원을 적용하고 차량 탑재 방식은 미래 시나리오로만 제시한다.")
P("벽 충전기 1대를 여러 대가 나눠 쓰는 방법도 있다. 전력변환 본체 1대에 디스펜서를 5대까지 잇고 V2G를 지원하는 제품이 이미 발표되었다[16]. 7 kW 충전기 1대를 2대가 차례로 쓰면 1대가 부담하는 추가비용은 357만 원으로 줄지만, 가격차가 작은 시간까지 써야 해 대당 이익도 1년 전체 기준 약 43% 줄어든다. 케이블을 늘리는 값을 빼고도 1년에 약 37만 원 손해여서, 7 kW급 공유만으로는 비용을 회수하기 어렵다.")
H("운영 조건")
P("차량이 낮부터 저녁까지 충전기에 연결되어 있고, 낮에 SoC 30%에서 시작한다고 가정했다. 실제로는 연결되지 않은 차량이 많을 수 있으며, 한국은행 보고서도 제주의 충전이 저녁 19~22시에 가장 많다고 보았다[9]. 시작 SoC가 70%이면 이익이 나는 날만 운영하는 경우에도 연 이익이 약 4만 원에서 3만 1천 원으로 줄었다.")
P("계절에 따른 차이도 컸다. 기준값으로 매번 운영할 때 봄(2년간 60일)의 연 순편익은 약 2만 9천 원이었으나 가을(2년간 42일)은 약 4천 원에 그쳤다. 이익의 대부분이 봄에서 나오므로, 봄의 가격 양상이 달라지면 결론도 달라질 수 있다.")
H("전력 거래 방식")
P("전기를 제주 하루전 SMP로 사고판다고 단순화했으며, 실제 충전 요금과 V2G 정산 기준은 반영하지 못했다. 참여 차량이 늘어 낮 가격이 오르고 저녁 가격이 내려가는 효과도 계산에 넣지 않았다. 따라서 이 결과는 주어진 가정에서의 손익 경계로 해석해야 한다.")

H("참고 자료", 1)
for i, x in enumerate(["UTS 보고서 23쪽(옥토퍼스 Powerloop의 최소 잔량 보장). https://opus.lib.uts.edu.au/rest/bitstreams/955842e9-b47e-4e5d-a327-60a459000345/retrieve",
    "Luh 외, Comprehensive battery aging dataset: capacity and impedance fade measurements of a lithium-ion NMC/C-SiO cell, KIT, 2024. https://doi.org/10.35097/1969",
    "Schram 외, Empirical Evaluation of V2G Round-trip Efficiency, SEST 2020. https://doi.org/10.1109/SEST48500.2020.9203459",
    "BloombergNEF, 2026년 배터리 팩 가격 조사. https://about.bnef.com/insights/clean-transport/battery-pack-prices-rise-5-to-117-per-kilowatt-hour-as-storage-demand-and-policy-changes-push-up-costs-bloombergnef/ 환율은 2026년 1~11월 평균 1,439.4원/달러.",
    "Hosen 외, A Data-Driven Approach to Map the Aging of Two Types of Dismantled Commercial High-Energy NMC Cells, World Electric Vehicle Journal 17(5), 244, 2026. https://doi.org/10.3390/wevj17050244",
    "Wikner, Thiringer, Extending Battery Lifetime by Avoiding High SOC, Applied Sciences 8(10), 1825, 2018. https://doi.org/10.3390/app8101825",
    "Cenex, Project Sciurus Trial Insights, 25쪽, 2021. https://www.cenex.co.uk/app/uploads/2021/05/Sciurus-Trial-Insights.pdf",
    "머니투데이, 2026-09-30. https://www.mt.co.kr/economy/2026/09/30/2026093011031929867",
    "한국은행 보고서 제2025-35호, 16쪽. https://www.bok.or.kr/portal/bbs/P0002353/view.do?nttId=10094617&menuNo=200433",
    "EPRI, Battery Performance Assessment of Vehicle-to-Grid Capable Electric Vehicles: Testing Methodology and Experimental Results, 3002024770, 2023, 21~22쪽. https://www.epri.com/research/products/000000003002024770",
    "Fraunhofer ISE·ISI, Study on the Potential of a full EV-power-system-integration in Europe & how to realise it, 2024, 73·75쪽. https://uploads.transportenvironment.org/production/files/2024_10_Study_V2G_EU-Potential_Final.pdf",
    "Final Report of the Vehicle to Grid Alternating Current Interconnection Subgroup, 캘리포니아 공공요금위원회 제출(R.17-07-007), 2019, 15쪽 표 2. https://docs.cpuc.ca.gov/PublishedDocs/Efile/G000/M325/K636/325636696.PDF",
    "Wallbox, Quasar 2 사전 예약 보도자료(EV9용 직류 양방향 충전기), 2025-03-04. https://wallbox.com/en/newsroom/pre-order-quasar-2-bidirectional-ev-charger",
    "Renault Retail Group, La recharge bidirectionnelle : tout ce qu'il faut savoir. https://www.retail-renault-group.fr/blog/la-recharge-bidirectionnelle-tout-ce-quil-faut-savoir",
    "Volkswagen Group, Volkswagen Group and Elli bring Vehicle-to-Grid offer to the volume market, 2026-06-23. https://www.volkswagen-group.com/en/press-releases/volkswagen-group-and-elli-bring-vehicle-to-grid-offer-to-the-volume-market-20489",
    "Rhombus Energy Solutions Announces the General Availability of its Breakthrough Serial Switching DC Fast Charger Dispenser, 보도자료, 2021-08-26. https://www.prweb.com/releases/rhombus-energy-solutions-announces-the-general-availability-of-its-breakthrough-serial-switching-dc-fast-charger-dispenser-880297174.html"], 1):
    p = d.add_paragraph(f"[{i}] {x}"); p.runs[0].font.size = Pt(9); p.paragraph_format.space_after = Pt(3); p.paragraph_format.line_spacing = 1.2; p.paragraph_format.left_indent = Cm(.7); p.paragraph_format.first_line_indent = Cm(-.7)
d.core_properties.author = ""; d.core_properties.title = "V2G 비용 가정 근거와 한계"
d.save(R / "docs/B_보고서문단_가정근거_한계.docx"); print("saved")
