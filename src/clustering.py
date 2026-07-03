# -*- coding: utf-8 -*-
"""성과지표 기반 그룹화

1단계: 3대 성과축(외형성장/수익성/고객유지) 점수를 표준화해 KMeans(k=3)로
       우수형/중간형/부진형으로 분류(총점 평균 기준으로 라벨링).
2단계: '중간형'이 뭉뚱그려져 애매하다는 피드백을 반영해, 중간형 내부만
       다시 KMeans로 세분화하고, 각 세부군의 중간형 평균 대비 3대 축
       편차(z-score)를 근거로 특징을 자동 라벨링한다.
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src.config import AXES, AXIS_MAX

RANDOM_STATE = 42
TIER_ORDER = ["우수형", "중간형", "부진형"]
MID_TIER_NAME = "중간형"
SUB_K = 4  # 중간형 세분화 군집 수
Z_THRESHOLD = 0.35  # 축 강점/약점 판단 임계 z-score


def add_axis_scores(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for axis, cols in AXES.items():
        df[f"{axis}_점수"] = df[cols].sum(axis=1)
        df[f"{axis}_비율"] = df[f"{axis}_점수"] / AXIS_MAX[axis] * 100
    return df


def classify_tiers(df: pd.DataFrame, n_clusters: int = 3, random_state: int = RANDOM_STATE) -> pd.DataFrame:
    """총점(전반적 수준) 기준 1차원 KMeans로 우수/중간/부진 3개 등급을 나눈다.
    등급은 '전반적 성과 수준' 차이를 의미해야 하므로 총점만 사용하고,
    성과 프로파일(축별 강약)은 2단계 세분화에서 반영한다."""
    df = add_axis_scores(df)
    X = df[["총점"]].to_numpy()

    km = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    raw_labels = km.fit_predict(X)
    df["_raw_cluster"] = raw_labels

    # 클러스터별 총점 평균으로 순위를 매겨 우수형/중간형/부진형 이름 부여
    order = df.groupby("_raw_cluster")["총점"].mean().sort_values(ascending=False).index.tolist()
    label_map = {cluster_id: TIER_ORDER[rank] for rank, cluster_id in enumerate(order)}
    df["성과등급"] = df["_raw_cluster"].map(label_map)
    df.drop(columns=["_raw_cluster"], inplace=True)
    return df


def _label_subcluster(centroid_z: pd.Series, threshold: float = Z_THRESHOLD) -> str:
    strengths = [axis for axis, z in centroid_z.items() if z >= threshold]
    weaknesses = [axis for axis, z in centroid_z.items() if z <= -threshold]

    if not strengths and not weaknesses:
        return "균형중간형"
    parts = []
    if strengths:
        parts.append(f"{'·'.join(strengths)}우수")
    if weaknesses:
        parts.append(f"{'·'.join(weaknesses)}부진")
    return "-".join(parts) + "형"


def subdivide_middle_tier(df: pd.DataFrame, k: int = SUB_K, random_state: int = RANDOM_STATE) -> pd.DataFrame:
    df = df.copy()
    df["세부유형"] = df["성과등급"]  # 우수형/부진형은 그대로, 중간형만 아래서 덮어씀

    mid = df[df["성과등급"] == MID_TIER_NAME]
    if len(mid) < k * 5:  # 표본이 너무 적으면 세분화하지 않음
        return df

    axis_ratio_cols = [f"{axis}_비율" for axis in AXES]
    scaler = StandardScaler()
    Z = scaler.fit_transform(mid[axis_ratio_cols])  # 중간형 내부 기준 z-score

    km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
    sub_labels = km.fit_predict(Z)

    z_df = pd.DataFrame(Z, columns=list(AXES.keys()), index=mid.index)
    z_df["_sub"] = sub_labels

    # 각 세부군을 총점 평균 내림차순으로 정렬해 번호를 붙이고, 축 편차로 이름 생성
    mid_scored = mid.copy()
    mid_scored["_sub"] = sub_labels
    order = mid_scored.groupby("_sub")["총점"].mean().sort_values(ascending=False).index.tolist()

    name_used = {}
    sub_name_map = {}
    for rank, sub_id in enumerate(order, start=1):
        centroid_z = z_df[z_df["_sub"] == sub_id][list(AXES.keys())].mean()
        base_name = _label_subcluster(centroid_z)
        # 이름 중복 시 순번을 붙여 구분
        if base_name in name_used:
            name_used[base_name] += 1
            base_name = f"{base_name}{name_used[base_name]}"
        else:
            name_used[base_name] = 1
        sub_name_map[sub_id] = f"중간형-{base_name}"

    df.loc[mid.index, "세부유형"] = pd.Series(sub_labels, index=mid.index).map(sub_name_map)
    return df


def run_full_classification(df: pd.DataFrame) -> pd.DataFrame:
    df = classify_tiers(df)
    df = subdivide_middle_tier(df)
    return df
