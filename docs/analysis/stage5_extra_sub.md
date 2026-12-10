# 발표 후 추가 분석 5.4・5.7 (연결 기준 세분화, GCC)

코드 `analysis/stage5_extra_sub.py` → 결과 `analysis/stage5_extra_sub.csv` (5.4), `analysis/stage5_extra_gcc.csv` (5.7). 표 7~10은 `docs/analysis/stage5_extra.md`

- 11/25 결과 동결 뒤 추가한 분석 → 기존 결과 CSV는 하나도 안 바꿈. 새 파일만 추가
- **5.4는 새로 계산하지 않음.** 보고서 5.4절이 "기존 검증을 재검토"라고 썼으므로, 이미 있는 결과 CSV를 한 표로 모은 것. 가짜 세계는 원래 파일 그대로 (1,000개, 시드 42). 보정 안 함 → 한 칸 p에 큰 의미 두지 않고, 탐색적 결과로만 씀
- 5.7은 GCC 도입국 쌍의 연도 차이를 `nodes.csv`에서 직접 계산

## 1. 5.4 연결 기준 세분화 (`stage5_extra_sub.csv`, 83줄)

| kind | 내용 | 원본 |
|---|---|---|
| trade_top3 / top5 / top10 | 무역 상호 상위 3・5・10 | `analysis/validation/conditional_trade3 / trade / trade10.csv` |
| igo_each | 지역기구 개별 | `conditional_igo.csv` |
| subregion_each, border | 소지역, 국경 | `conditional_subregion.csv`, `conditional_border.csv` |
| language_each | 공용어별 | `layers/language/v2_continent_language.csv` |
| colony_each | 종주국별 | `layers/language/v2_continent_colony.csv` |
| colony_variant | 식민 관계 변형 (직접 지배・해외・후계・속령 포함) | `layers/language/summary_language_colony.csv` |
| income_class_each | 소득 등급별 | `conditional_income.csv` |

- 언어・식민 중복 유형(언어만/식민만/둘 다)과 공통 소득 기준연도는 새 분석 → 표 9・10 (`stage5_extra.md`)
- 주요 줄 (basic p / 대륙 안 p): 무역 상위 3 0.403 / 0.461, 상위 5 0.074 / 0.120, 상위 10 0.023 / 0.050 → 상위 10만 basic에서 0.05 아래이고 대륙 안은 0.050 (경계). 상위 3・5는 둘 다 0.05 넘음
- 식민 변형 4개는 basic p 0.001~0.005로 기본(0.003)과 비슷. 대륙 안 p는 이 표에 없음 (`summary_language_colony.csv`에도 기본 줄만)

## 2. 5.7 GCC (`stage5_extra_gcc.csv`)

- GCC 회원 6개국 중 도입국 5개 (UAE・바레인・사우디 2017, 오만・카타르 2019. 쿠웨이트는 미도입)
- 도입국 쌍 10개, 연도 차이 평균 **1.20년** (0년 4쌍, 2년 6쌍) → 보고서 5.7절 숫자와 같음
- 같은 쌍을 지역기구 개별 검정에서 보면 (`conditional_igo.csv`): 전체 섞기 p 0.005, **대륙 안 섞기 p 0.080** (5개국이 모두 아시아라 대륙 안 섞기에서는 약해짐)
- 말할 때: "걸프 도입국의 도입 시기가 공동 소비세 협약(2016년 11월, Mulcahy 등 2022)과 겹쳤다"까지. 협약이 원인이라고 쓰지 않음. 일대일 모방과 구분
