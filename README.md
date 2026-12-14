# 제주 V2G 열화 비용 계산기

제주의 싼 낮 전기를 전기차에 담았다가 저녁에 내보낼 때, **배터리를 어느 SoC 구간까지 써야 닳는 값보다 버는 돈이 큰지** 계산하는 도구입니다. 팀 과제 가운데 비용 가정(B 파트)을 맡은 저장소입니다.

**웹에서 바로 열기: https://lap1n7.github.io/jeju-v2g-soc-cost/**

## 쓰는 법

1. 위 주소를 엽니다. 인터넷 없이 쓰려면 `tool/V2G_열화비용_계산기.html`을 내려받아 브라우저로 엽니다.
2. 첫 화면에서 차량을 고르면 추천 SoC 창, 충전·방전 시간, 운영할 날의 기준이 나옵니다.
3. 오른쪽 '값을 바꿔 보기'로 팩 가격, 효율, 충전기 출력, 용량, 최소 SoC, 온도를 움직이면 처음 값과 비교됩니다.
4. '자료 넣기' 탭에 CSV를 넣으면 바로 다시 계산됩니다. 양식은 `tool/예시자료/`에 있습니다.

| 입력 CSV | 내용 |
|---|---|
| 1_차량스펙 | 배터리 용량, 충전기 출력, 충전기에 꽂혀 있는 시간 (A 파트 값으로 교체할 것) |
| 2_제주_시간별SMP | 제주 하루전 SMP |
| 3_제주_태양광풍력_발전량 | 낮 잉여 시간을 정하는 데 사용 |
| 4_비용가정 | `docs/B_비용가정표_1214.xlsx`의 '가정표' 시트 |

파일은 브라우저 안에서만 읽습니다.

## 열화 비용 계산식

```
c(원/kWh) = 팩 가격 × [A × 폭^B] ÷ 20% ÷ 폭 × 위치 배수 × 온도 배수 × 속도 배수
```

| 변수 | 값 | 자료 |
|---|---|---|
| 깊이(폭) | A = 7.48×10⁻⁵, B = 2.14. 깊이가 2배면 한 번에 닳는 양은 4.4배 | EV에서 떼어낸 65 Ah 파우치 NMC 셀 (Hosen 2026) |
| SoC 위치 | 10~20% 0.33배, 80~90% 1.95배, 90~100% 5.9배 | Wikner, 양 끝은 KIT |
| 온도 | 25도 1배, 10도 2.8배, 제주 봄·가을 주말 1.62배 | KIT |
| 속도 | 7 kW(약 0.07C) 0.67배 | KIT |

차를 세워 두기만 해도 생기는 열화는 V2G 비용으로 보지 않습니다. 다만 EV 셀 자료에서는 이 몫을 따로 뺄 수 없어 실제보다 조금 많게 잡힌 값입니다.

### 어떤 셀의 자료를 쓰나

EV9은 SK온 NCM 파우치 셀을 씁니다(기아 공개 자료). 이 셀의 수명시험은 공개된 것을 찾지 못해, 종류와 크기가 가장 비슷한 셀을 기본값으로 썼습니다. 화면에서 바꿔 비교할 수 있습니다.

| 셀 | 같은 구간(30→58%) 열화 비용 |
|---|---|
| EV 파우치 65 Ah (기본) | 11.6원/kWh |
| EV 각형 141 Ah | 6.5원/kWh |
| 소형 시험 셀 (Sandia, ISU) | 44.8원/kWh |

## 예시 자료로 계산한 결과

2025~2026년 봄·가을 주말·공휴일 102일(2년치), 7 kW 충전기, 왕복 효율 87% 기준입니다.

| 차량 | 추천 SoC 창 | 운영일(년) | 열화 비용 | 연 이익(대) |
|---|---|---|---|---|
| 공항 주차 EV9 (99.8 kWh) | 30→58% | 25일 | 11.6원/kWh | 40,072원 |
| 렌터카 아이오닉 9 (110.3 kWh) | 30→55.5% | 26일 | 10.1원/kWh | 40,770원 |
| 관공서 EV9 스탠다드 (76.1 kWh) | 30→66.5% | 20일 | 17.7원/kWh | 36,018원 |
| 저녁에 꽂는 가정 EV9 | 쓰지 않음 | 0일 | - | 0원 |

이익에는 충전기 값이 들어 있지 않습니다. 양방향 충전기 추가비용은 1년에 약 89만 원(714만 원, 8년)이어서 전기 가격차만으로는 회수되지 않습니다.

## B 파트 진행 상황과 C에게 넘기는 값

2026-12-14 기준입니다. 항목별 출처와 정한 방법은 [비용 가정표](docs/B_비용가정표_1214.xlsx)에 있습니다.

### 확정한 값

| 항목 | 저 | 기준 | 고 | 단위 |
|---|---|---|---|---|
| 배터리 용량 C_bat | 76.1 | **99.8** | 110.3 | kWh |
| 왕복 효율 η | 79 | **87** | 88 | % |
| 열화 비용 c_deg (SoC 30→58%) | 5.5 | **11.6** | 25.5 | 원/kWh |
| 양방향 충전기 추가비용 C_charger | 193 | **714** | 1,295 | 만 원 |
| 충전기 수명 L | 5 | **8** | 10 | 년 |
| 충전 상한 SoC | 80 | **90** | 100 | % |
| 출발 최소 SoC | 20 | **30** | 40 | % |

기준은 계산에 쓰는 값이고, 저·고는 자료나 조건을 바꿨을 때 나올 수 있는 작은 값과 큰 값입니다.

### 폭별 열화 비용 c_deg(w)

SoC 30%에서 시작, 제주 봄·가을 기온, 7 kW 충전, EV9 롱레인지 기준입니다.

| SoC 사용 폭 | 10% | 20% | 30% | 40% | 50% | 60% |
|---|---|---|---|---|---|---|
| 원/kWh | 2.7 | 7.1 | 12.8 | 19.9 | 29.3 | 41.0 |

폭 10~30%는 시험한 깊이(40% 이상)보다 얕아서 곡선을 늘린 값입니다.

### 손익 모델(C)에서 주의할 점

1. **열화 비용은 `E × c_deg`로 계산합니다.** 위 값은 배터리에 담은 전력량 E를 기준으로 구했습니다. 기획안의 식 `η × E × c_deg`를 그대로 쓰려면 위 값을 0.87로 나눠 넣습니다(11.6 → 13.3원). 나누지 않으면 열화 비용이 13% 적게 나옵니다.
2. **배터리 용량은 99.8 kWh입니다.** 기획안의 70 kWh는 가정값이었고, 제주 실증 차종(EV9, 아이오닉 9) 제원으로 바꿨습니다. 같은 폭이면 전력량이 약 1.4배입니다.
3. **충전기 비용은 넣은 결과와 뺀 결과를 나눠 보여 주는 편이 좋습니다.** 공항 주차 EV9의 이익은 1년에 약 4만 원인데 충전기 추가비용은 1년에 약 89만 원입니다. 충전기 비용까지 빼면 어떤 폭에서도 순편익이 마이너스입니다.
4. **위 '예시 자료로 계산한 결과'는 이익이 나는 날만 골라 운영한 값입니다.** 기획안처럼 대상일(1년 약 51일)마다 운영하면 공항 주차 EV9의 최적 폭은 약 21%, 손익분기 폭은 약 40%입니다(충전기 비용 제외).

### 열화 비용을 저·기준·고로 바꾼 결과

![열화 비용 민감도](docs/그래프4_열화비용_민감도.png)

공항 주차 EV9, 대상일마다 매번 운영, 충전기 비용 제외입니다. 기획안의 ④ 민감도 그래프로 쓸 수 있습니다.

| 열화 비용 | 최적 폭 | 손익분기 폭 | 최적 폭의 연 순편익 |
|---|---|---|---|
| 저 | 25.0% | 48.0% | 35,743원 |
| 기준 | 21.0% | 40.5% | 30,533원 |
| 고 | 14.5% | 32.0% | 14,128원 |

- 계절: 기준값에서 봄(2년간 60일)은 연 29,251원, 가을(42일)은 연 4,293원입니다.
- 폭에 상관없이 단가가 일정하다고 보면, 열화 비용이 약 47원/kWh를 넘을 때 V2G 이익이 사라집니다(배터리에 담은 1 kWh 기준, 매번 운영).

### B 체크리스트

- [x] 가정표 틀, 배터리 용량, 왕복 효율
- [x] 열화 비용 c_deg와 폭별 c_deg(w)
- [x] 양방향 충전기 추가비용과 수명 (해외 값. 국내 가격은 찾지 못함)
- [x] 출발 최소 SoC와 충전 상한
- [x] 한국은행 보고서 확인: 열화를 비용으로 계산한 부분이 없고, 방전 깊이를 70%로 제한했음(16쪽)
- [x] 보고서용 '가정 근거' 문단과 '한계' 문단 초안: [워드 파일](docs/B_보고서문단_가정근거_한계.docx)
- [ ] C에게 확정본 전달 (12월 15일 12시)

근거가 약한 값: 충전 상한의 저(80%, 임시값), 출발 최소 SoC의 고(40%, 예시값), 충전기 추가비용(영국·미국 자료).

## 한계

- 깊이 자료는 EV에서 떼어낸 셀이지만 EV9 셀 자체는 아닙니다. 중고 셀이고, 논문 그림에서 읽은 값이며, 깊이 40%보다 얕은 쪽은 곡선을 늘렸습니다.
- 25도에서 시험한 12개 가운데 3개는 400회 안에 용량이 급격히 떨어져 곡선에서 뺐습니다.
- SoC 위치 배수는 NMC+LMO 26 Ah 셀, 온도·속도 배수는 3 Ah 원통형 셀에서 가져왔습니다.
- 깊이, 위치, 온도, 속도의 영향이 서로 곱해진다고 가정했습니다.
- 7 kW의 속도 배수는 시험 범위(0.33C)보다 느린 쪽으로 곡선을 늘린 값입니다.
- SMP로 전기를 사고판다고 단순화했습니다. 실제 요금과 정산 방식은 다릅니다.
- 차량의 연결 시간과 대수는 예시입니다.

## 폴더

- `tool/`: 계산기, 화면 원본(`template.html`), 예시 CSV
- `docs/`: 비용 가정표(엑셀). 항목마다 저·기준·고를 정한 방법과 출처를 적었고, '계산 과정' 시트에 열화 비용을 단계별로 풀었습니다.
- `src/`: 열화 모델(`aging_model.py`), 추천 조건 계산(`recommend.py`), 가정표 생성(`build_assumption_table.py`), 자료 수집·가공
- `out/`: KIT 원자료에서 사이클 몫을 나눈 중간 결과, Hosen 2026 그림에서 읽은 수명 자료(`ev_cell_soh.csv`)

원자료는 용량이 커서 올리지 않았습니다. SMP를 다시 받으려면 `.env`에 공공데이터포털 키를 `DATA_GO_KR_KEY=`로 넣습니다.

## 사용한 데이터와 출처

### 가격·발전량·기온

| 데이터 | 제공 | 사용한 범위 | 쓴 곳 |
|---|---|---|---|
| [계통한계가격(하루전 SMP), 15131225](https://www.data.go.kr/data/15131225/openapi.do) | 한국전력거래소, 공공데이터포털 | 제주, 2025년 3월~2026년 12월 중 171일. 계산에는 봄·가을 주말·공휴일 102일 | 싼 시간과 비싼 시간, 하루 이익 |
| [지역별 시간별 태양광·풍력 전력거래량, 15065269](https://www.data.go.kr/data/15065269/fileData.do) | 한국전력거래소, 공공데이터포털 | 제주, 2025년 365일 | 낮 충전 시간대(9~16시) 정하기 |
| [과거 시간별 기온](https://open-meteo.com/en/docs/historical-weather-api) | Open-Meteo (재분석 자료) | 제주, 위 102일의 9~23시 | 온도 배수 1.62 |

### 배터리 수명

| 데이터 | 셀 | 쓴 곳 |
|---|---|---|
| Hosen 외, *A Data-Driven Approach to Map the Aging of Two Types of Dismantled Commercial High-Energy NMC Cells*, World Electric Vehicle Journal 17(5), 244, 2026. [10.3390/wevj17050244](https://doi.org/10.3390/wevj17050244) (CC BY 4.0) | EV에서 떼어낸 65 Ah 파우치, 141 Ah 각형 | **깊이 곡선(기본값)**. 그림 2·3에서 값을 읽음 → `out/ev_cell_soh.csv` |
| Wikner, Thiringer, *Extending Battery Lifetime by Avoiding High SOC*, Applied Sciences 8(10), 1825, 2018. [10.3390/app8101825](https://doi.org/10.3390/app8101825) | 26 Ah 파우치(하이브리드차용) | SoC 위치 배수 |
| Luh 외, *Comprehensive battery aging dataset: capacity and impedance fade measurements of a lithium-ion NMC/C-SiO cell*, KIT, 2024. [10.35097/1969](https://doi.org/10.35097/1969) (CC BY 4.0) | 3 Ah 원통형 | 온도·속도 배수, SoC 양 끝 구간, 충전 상한 90% → `out/deg_kit_split.csv` |
| Preger 외(Sandia), *Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions*, J. Electrochem. Soc., 2020. [10.1149/1945-7111/abae37](https://doi.org/10.1149/1945-7111/abae37) | 3 Ah 원통형 | '소형 시험 셀' 비교용 |
| Li 외, *Predicting Battery Lifetime Under Varying Usage Conditions from Early Aging Data*, 2023. [arXiv:2307.08382](https://arxiv.org/abs/2307.08382). 원자료 *ISU-ILCC Battery Aging Dataset* [10.25380/iastate.22582234](https://doi.org/10.25380/iastate.22582234) | 0.25 Ah 파우치 | '소형 시험 셀' 비교용 |

### 비용과 차량

| 항목 | 출처 |
|---|---|
| 배터리 팩 가격 | [BloombergNEF 2026년 조사](https://about.bnef.com/insights/clean-transport/battery-pack-prices-rise-5-to-117-per-kilowatt-hour-as-storage-demand-and-policy-changes-push-up-costs-bloombergnef/) |
| 환율 | [x-rates 2026년 월평균](https://www.x-rates.com/average/?from=USD&to=KRW&amount=1&year=2026) |
| 왕복 효율 | Schram 외, *Empirical Evaluation of V2G Round-trip Efficiency*, SEST 2020. [10.1109/SEST48500.2020.9203459](https://doi.org/10.1109/SEST48500.2020.9203459) |
| 양방향 충전기 추가비용 | [Cenex, Sciurus 실증 보고서 25쪽](https://www.cenex.co.uk/app/uploads/2021/05/Sciurus-Trial-Insights.pdf), [EnergySage(SEPA 2023 인용)](https://www.energysage.com/ev-charging/bidirectional-ev-charging/) |
| 충전기 수명 | [머니투데이 2026](https://www.mt.co.kr/economy/2026/09/30/2026093011031929867), [뉴스핌 2024](https://m.newspim.com/news/view/20240923000319), [Efficiency Vermont 2024](https://www.efficiencyvermont.com/Media/Default/docs/white-papers/2024_residential_bidirectional_charging_V2X_Integration.pdf) |
| 차량 배터리 용량, 셀 종류 | [기아 EV9 제원](https://www.kia.com/kr/vehicles/ev9/specification), [기아 배터리 정보](https://kia.com/content/dam/kwp/kr/ko/vehicles/pdf/battery_info/battery_info.pdf), [현대차그룹 아이오닉 9](https://www.hyundaimotorgroup.com/en/amp/CONT0000000000167118) |
| 출발 최소 SoC | [UTS 보고서 23쪽](https://opus.lib.uts.edu.au/rest/bitstreams/955842e9-b47e-4e5d-a327-60a459000345/retrieve), [파이낸셜뉴스(제주 주행거리)](https://www.fnnews.com/news/202606291005221113) |
| 선행 연구 확인 | [한국은행 제주 출력제한 완화 보고서(제2025-35호)](https://www.bok.or.kr/portal/bbs/P0002353/view.do?nttId=10094617&menuNo=200433) |

차량이 충전기에 꽂혀 있는 시간과 대수는 자료가 아니라 예시값입니다.
