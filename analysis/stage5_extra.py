"""발표 후 추가 검정 (보고서 5장 표 7~10)

실행: python analysis/stage5_extra.py   (1~5번 계층 스크립트를 다 돌린 뒤)

- 표 7・8: 건강 목적 세금 도입국(health_obj = 1, 59개국)만, 2014년 이후 도입국만(66개국) 남기고
  기존 6개 계층으로 stage1. 전체 섞기(basic)와 대륙 안 섞기(strata="continent")를 나란히
  Bonferroni: 전체 섞기 ×6, 대륙 안 섞기 ×5 (대륙 계층은 대륙 안 섞기 불가)
- 표 9: 언어・식민 연결을 "언어만 / 식민만 / 둘 다"로 나눠 stage1 (114개국)
- 표 10: 건강 목적 표본에서 소득 연결을 2013년・2016년 같은 등급 기준으로 바꿔 stage1
  비교용으로 같은 나라만 남긴 채 기존(도입한 해 등급) 연결도 다시 돌림
- 가짜 세계는 9,999개(시드 42). 1단계 기본(1,000개)과 다르게 둔 것은 p 0.001 아래까지 보려는 것
- 발표 결과를 본 뒤 추가한 검정이므로 탐색적 결과로만 씀 (보고서 5.1절)

결과: analysis/stage5_extra.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import SEED, analysis_countries, groups_to_edges, load_nodes, stage1  # noqa: E402

R_EXTRA = 9999
L = ROOT / "layers"

base = load_nodes()
cont = pd.read_csv(L / "region" / "layer_continent_groups.csv").set_index("iso3").group
base["continent"] = cont.reindex(base.index).astype(str)

EDGES = {
    "continent": L / "region" / "layer_continent_edges.csv",
    "igo": L / "region" / "layer_igo_edges.csv",
    "language": L / "language" / "layer_language_edges.csv",
    "colony": L / "language" / "layer_colony_edges.csv",
    "income": L / "income" / "layer_income_edges.csv",
    "trade": L / "trade" / "layer_trade_edges.csv",
}
EDGES = {k: pd.read_csv(v) for k, v in EDGES.items()}


def keep_only(nd, keep):
    """keep에 없는 나라는 연도 비교에서 뺌"""
    nd = nd.copy()
    nd.loc[~nd.index.isin(list(keep)), "in_analysis"] = 0
    return nd


def run(edges, nd, strata=None):
    r = stage1(edges, nd, by_group=False, r=R_EXTRA, seed=SEED, strata=strata).iloc[0]
    return dict(n_pairs=int(r.n_pairs), mean_gap_real=r.mean_gap_real,
                mean_gap_fake_avg=r.mean_gap_fake_avg, p=r.p)


rows = []
ac = analysis_countries(base)

# ---------- 표 7・8: 정책 목적・시기로 나눈 표본 ----------
SAMPLES = {
    "health_obj": [c for c in ac if base.loc[c, "health_obj"] == 1],
    "since2014": [c for c in ac if base.loc[c, "year_imp"] >= 2014],
}
for ver, keep in SAMPLES.items():
    nd = keep_only(base, keep)
    for lay, e in EDGES.items():
        b = run(e, nd)
        row = dict(table="7_8", sample=ver, link=lay, n_adopters=len(keep), **b,
                   p_bonf=min(1.0, b["p"] * 6))
        if lay != "continent":
            pc = run(e, nd, "continent")["p"]
            row.update(p_continent=pc, p_continent_bonf=min(1.0, pc * 5))
        rows.append(row)

# ---------- 표 9: 언어・식민 중복 유형 ----------
lang = set(map(tuple, EDGES["language"][["src", "dst"]].drop_duplicates().values))
col = set(map(tuple, EDGES["colony"][["src", "dst"]].drop_duplicates().values))
types = {"language_only": lang - col, "colony_only": col - lang, "both": lang & col}
for name, s in types.items():
    e = pd.DataFrame(sorted(s), columns=["src", "dst"]).assign(group=name)
    b = run(e, base)
    pc = run(e, base, "continent")["p"]
    rows.append(dict(table="9", sample="all", link=name, n_adopters=len(ac), **b,
                     p_bonf=min(1.0, b["p"] * 6), p_continent=pc, p_continent_bonf=min(1.0, pc * 6)))

# ---------- 표 10: 소득 기준연도 ----------
iby = pd.read_csv(L / "income" / "income_by_year.csv")
for yr in [2013, 2016]:
    g = iby[(iby.year == yr) & iby.iso3.isin(base.index)][["iso3", "group"]].dropna()
    keep = [c for c in SAMPLES["health_obj"] if c in set(g.iso3)]
    nd = keep_only(base, keep)
    for lab, e in [("income_existing", EDGES["income"]), (f"income_{yr}", groups_to_edges(g, base))]:
        b = run(e, nd)
        pc = run(e, nd, "continent")["p"]
        rows.append(dict(table="10", sample=f"health_obj_has{yr}", link=lab, n_adopters=len(keep), **b,
                         p_bonf=min(1.0, b["p"] * 8), p_continent=pc, p_continent_bonf=min(1.0, pc * 8)))

out = pd.DataFrame(rows).round(4)
out.to_csv(ROOT / "analysis" / "stage5_extra.csv", index=False)
print(out.to_string())
