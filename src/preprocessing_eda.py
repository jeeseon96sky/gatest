# -*- coding: utf-8 -*-
"""전처리/EDA 6문항 답변 계산 (전체 데이터, 1~3그룹 모두 사용)"""
import pandas as pd

from src.data_load import load_raw

METRIC_COLS_7 = ["보장성NCEV_가상", "가동5만_가상", "가동20만_가상", "실수금률_가상",
                  "장기위험손해율_가상", "장기1차년도손해율_가상", "장기2차년도손해율_가상"]


def q1_count_by_dept_org(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby(["사업단_가상", "조직명_가상"])["상호명_가상"]
            .nunique().reset_index(name="상호명_개수")
            .sort_values(["사업단_가상", "상호명_개수"], ascending=[True, False]))


def q2_mean_by_dept(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("사업단_가상")[METRIC_COLS_7].mean().reset_index()


def q3_ncev_compare(df: pd.DataFrame):
    ncev = df.groupby("사업단_가상")["보장성NCEV_가상"].mean().sort_values(ascending=False)
    top_dept, bottom_dept = ncev.index[0], ncev.index[-1]
    gap = ncev.iloc[0] - ncev.iloc[-1]
    ncev_table = ncev.reset_index()
    ncev_table.columns = ["사업단_가상", "평균보장성NCEV"]
    return ncev_table, top_dept, bottom_dept, gap


def q3_1_top_dept_org_shop_count(df: pd.DataFrame, top_dept: str):
    sub = df[df["사업단_가상"] == top_dept]
    return sub["조직명_가상"].nunique(), sub["상호명_가상"].nunique()


def q3_2_top10_shops_in_top_dept(df: pd.DataFrame, top_dept: str) -> pd.DataFrame:
    sub = df[df["사업단_가상"] == top_dept]
    return (sub.sort_values("보장성NCEV_가상", ascending=False)
            .head(10)[["상호명_가상", "조직명_가상", "보장성NCEV_가상"]]
            .reset_index(drop=True))


def q4_dept_mean_ncev_by_group(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby(["그룹분류", "사업단_가상"])["보장성NCEV_가상"]
            .mean().reset_index())


def q5_dept_mean_activity_by_group(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby(["그룹분류", "사업단_가상"])[["가동5만_가상", "가동20만_가상"]]
            .mean().reset_index())


def q6_loss_ratio_gap_by_dept(df: pd.DataFrame):
    dept_loss = df.groupby("사업단_가상")[["장기1차년도손해율_가상", "장기2차년도손해율_가상"]].mean()
    dept_loss["증가폭"] = dept_loss["장기2차년도손해율_가상"] - dept_loss["장기1차년도손해율_가상"]
    dept_loss = dept_loss.sort_values("증가폭").reset_index()
    min_gap_dept = dept_loss.iloc[0]["사업단_가상"]
    return dept_loss, min_gap_dept


def q6_shop_gap_top10(df: pd.DataFrame, dept: str, ascending: bool) -> pd.DataFrame:
    sub = df[df["사업단_가상"] == dept].copy()
    sub["증가폭"] = sub["장기2차년도손해율_가상"] - sub["장기1차년도손해율_가상"]
    cols = ["상호명_가상", "조직명_가상", "장기1차년도손해율_가상", "장기2차년도손해율_가상", "증가폭"]
    return sub.sort_values("증가폭", ascending=ascending).head(10)[cols].reset_index(drop=True)


def run_all():
    df = load_raw()
    result = {}
    result["df"] = df
    result["q1"] = q1_count_by_dept_org(df)
    result["q2"] = q2_mean_by_dept(df)
    ncev_table, top_dept, bottom_dept, gap = q3_ncev_compare(df)
    result.update(q3_table=ncev_table, top_dept=top_dept, bottom_dept=bottom_dept, gap=gap)
    n_org, n_shop = q3_1_top_dept_org_shop_count(df, top_dept)
    result.update(top_dept_org_count=n_org, top_dept_shop_count=n_shop)
    result["q3_2_top10"] = q3_2_top10_shops_in_top_dept(df, top_dept)
    result["q4"] = q4_dept_mean_ncev_by_group(df)
    result["q5"] = q5_dept_mean_activity_by_group(df)
    dept_loss, min_gap_dept = q6_loss_ratio_gap_by_dept(df)
    result.update(q6_table=dept_loss, min_gap_dept=min_gap_dept)
    result["q6_1_top10_min_increase"] = q6_shop_gap_top10(df, min_gap_dept, ascending=True)
    result["q6_2_top10_max_increase"] = q6_shop_gap_top10(df, min_gap_dept, ascending=False)
    return result


if __name__ == "__main__":
    r = run_all()
    print("최고 사업단:", r["top_dept"], "최저 사업단:", r["bottom_dept"], "차이:", round(r["gap"], 1))
    print("최고 사업단 조직수:", r["top_dept_org_count"], "상호명수:", r["top_dept_shop_count"])
    print("증가폭 최소 사업단:", r["min_gap_dept"])
