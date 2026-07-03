# -*- coding: utf-8 -*-
"""지표별 상대(백분위) 점수화

요구사항: 절대값 구간이 아니라, 각 지표의 점수 1~N 구간별 지사 개수가
거의 동일하게 분포하도록(등빈도, equal-frequency) 점수를 매긴다.
동점(=동일 수치)이 있어도 rank(method='first')로 순위를 1..n으로 유일하게
매긴 뒤 percentile 위치에 따라 1~n_bins 구간으로 나눈다.
손해율처럼 낮을수록 좋은 지표는 방향을 반대로 적용한다.
"""
import numpy as np
import pandas as pd

from src.config import INDICATORS, SCORE_COLS


def score_column(series: pd.Series, n_bins: int, higher_is_better: bool) -> pd.Series:
    n = len(series)
    ranks = series.rank(method="first", ascending=higher_is_better)  # 1..n, 좋을수록 큰 rank
    pct = ranks / n
    bins = np.ceil(pct * n_bins).astype(int).clip(1, n_bins)
    return bins


def add_scores(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col, spec in INDICATORS.items():
        df[f"{col}_점수"] = score_column(df[col], spec["n_bins"], spec["higher_is_better"])
    df["총점"] = df[SCORE_COLS].sum(axis=1)
    return df


def score_distribution_check(df: pd.DataFrame) -> pd.DataFrame:
    """각 지표 점수별 지사 개수 분포 확인용(등빈도 검증)"""
    rows = []
    for col in INDICATORS:
        score_col = f"{col}_점수"
        counts = df[score_col].value_counts().sort_index()
        rows.append({
            "지표": col,
            "점수구간수": INDICATORS[col]["n_bins"],
            "최소인원": counts.min(),
            "최대인원": counts.max(),
            "표준편차": round(counts.std(), 2),
        })
    return pd.DataFrame(rows)
