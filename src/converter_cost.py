"""컨버터를 차에 미리 넣는 교류 방식의 추가비용과 손익. 값 하나하나에 출처를 붙였다."""
EUR, USD, L = 1660.1, 1439.4, 8                       # 2026년 1~11월 평균 환율, 사용 연수
EVSE, EMS = 100, 250                                  # 유로. Fraunhofer ISE·ISI 2024, 표 12: 교류 충전기 1,000→1,100, 에너지 관리 장치 250
OBC = 2580 * .4                                       # 달러. CPUC 보고서 표 2(10 kW 차량 쪽 2,580) × 완성차 대량 구매 40%
OBC_UP = .10                                          # Fraunhofer 73쪽: 양방향으로 만들 때 약 10% 상승
obc = OBC * OBC_UP * USD
COST = {"차 탑재 저": EVSE * EUR + obc, "차 탑재 기준": (EVSE + EMS) * EUR + obc, "차 탑재 고": (OBC + 900) * USD, "벽 충전기(지금)": 7144330}
PROFIT = {"봄·가을 주말·공휴일": 30039, "봄·가을 전체": 80619, "1년 전체": 138308}   # C의 손익 결과, 이득 나는 날만, 2026년
if __name__ == "__main__":
    print(f"OBC 양방향 추가분 {obc:,.0f}원, 벽 충전기 {EVSE*EUR:,.0f}원, 관리 장치 {EMS*EUR:,.0f}원")
    for n, c in COST.items(): print(f"{n}: {c:,.0f}원, 1년 {c/L:,.0f}원 |", {k: f"{p - c/L:+,.0f}" for k, p in PROFIT.items()}, "| 본전에 필요한 연 이익", f"{c/L:,.0f}")
