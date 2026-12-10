"""발표 후 추가 분석 5.4・5.7: 연결 기준 세분화 표 + GCC 사례 (수정, 12/10)

실행: python analysis/stage5_extra_sub.py   (1~5번 계층 스크립트와 analysis/validation/conditional_continent.py 다음, 몇 초)
설명 문서: docs/analysis/stage5_extra_sub.md

- 5.4: 새로 계산하지 않음. 이미 있는 결과 CSV를 한 표로 모음 → analysis/stage5_extra_sub.csv
  (무역 상위 3・5・10, 지역기구 개별, 소지역, 국경, 언어별, 종주국별, 식민 관계 변형, 소득 등급별)
  가짜 세계는 원래 파일 그대로(1,000개, 시드 42). 보정은 하지 않음 → 한 칸 p에 큰 의미 두지 않음
- 5.7: GCC 도입국 쌍의 도입 연도 차이 → analysis/stage5_extra_gcc.csv
  GCC 회원(layer_igo_groups.csv) 중 도입국(in_analysis = 1)끼리 모든 쌍
- nodes.csv와 기존 결과 CSV는 바꾸지 않음. 탐색적 결과로만 씀 (11/25 동결 뒤 추가분)
"""
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "analysis" / "validation"
LANG = ROOT / "layers" / "language"
KEEP = ["n_adopters", "n_pairs", "mean_gap_real", "mean_gap_fake_avg_basic", "p_basic",
        "mean_gap_fake_avg_continent", "p_continent"]

# ---------- 5.4: 기존 결과 모으기 ----------
SOURCES = [   # (분류, 파일, 그룹 줄 이름을 바꿀 때만 map)
    ("trade_top3", V / "conditional_trade3.csv"),
    ("trade_top5", V / "conditional_trade.csv"),
    ("trade_top10", V / "conditional_trade10.csv"),
    ("igo_each", V / "conditional_igo.csv"),
    ("subregion_each", V / "conditional_subregion.csv"),
    ("border", V / "conditional_border.csv"),
    ("language_each", LANG / "v2_continent_language.csv"),
    ("colony_each", LANG / "v2_continent_colony.csv"),
    ("income_class_each", V / "conditional_income.csv"),
]
parts = []
for kind, f in SOURCES:
    d = pd.read_csv(f)
    d.insert(0, "kind", kind)
    if kind.startswith("trade") or kind == "border":   # ALL 줄과 같은 값의 중복 줄 뺌
        d = d[d.group == "ALL"]
    d["source"] = str(f.relative_to(ROOT)).replace("\\", "/")
    parts.append(d[["kind", "group"] + KEEP + ["interpret", "source"]])

# 식민 관계 변형 (직접 지배 / 해외 / 후계 / 속령 포함): summary_language_colony.csv ALL 줄
s = pd.read_csv(LANG / "summary_language_colony.csv")
s = s[s.layer.str.startswith("colony")]
parts.append(pd.DataFrame(dict(
    kind="colony_variant", group=s.layer, n_adopters=s.adopters_linked, n_pairs=s.adopter_pairs,
    mean_gap_real=s.gap_real, mean_gap_fake_avg_basic=s.gap_fake, p_basic=s.p,
    mean_gap_fake_avg_continent=s.gap_fake_continent, p_continent=s.p_continent,
    interpret=True, source="layers/language/summary_language_colony.csv")))

sub = pd.concat(parts, ignore_index=True)
sub.to_csv(ROOT / "analysis" / "stage5_extra_sub.csv", index=False)
print(f"5.4: {len(sub)}줄 → analysis/stage5_extra_sub.csv")

# ---------- 5.7: GCC ----------
nodes = pd.read_csv(ROOT / "data" / "processed" / "nodes.csv").set_index("iso3")
members = pd.read_csv(ROOT / "layers" / "region" / "layer_igo_groups.csv")
members = members[members.group == "GCC"].iso3
adopters = [c for c in members if nodes.loc[c, "in_analysis"] == 1]
rows = [dict(a=a, b=b, year_a=int(nodes.loc[a, "year_imp"]), year_b=int(nodes.loc[b, "year_imp"]),
             gap=abs(int(nodes.loc[a, "year_imp"]) - int(nodes.loc[b, "year_imp"])))
        for a, b in combinations(sorted(adopters), 2)]
gcc = pd.DataFrame(rows)
gcc.to_csv(ROOT / "analysis" / "stage5_extra_gcc.csv", index=False)
print(f"5.7: GCC 회원 {len(members)}개국 중 도입국 {len(adopters)}개 {adopters}, 쌍 {len(gcc)}개, "
      f"평균 차이 {gcc.gap.mean():.2f}년 (연도: {sorted(nodes.loc[adopters, 'year_imp'].astype(int).unique())})")
