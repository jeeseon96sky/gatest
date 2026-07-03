# -*- coding: utf-8 -*-
"""1그룹 성과분석 보고서(엑셀) 생성"""
import os

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment

from src import charts
from src.clustering import run_full_classification
from src.config import INDICATORS, KEY_COLS, SCORE_COLS, TOTAL_SCORE_MAX
from src.data_load import load_group1
from src.excel_utils import (autosize_columns, insert_image, set_section, set_subtitle,
                              set_title, write_paragraph, write_table)
from src.scoring import add_scores, score_distribution_check

CHART_DIR = "output/charts"
OUT_PATH = "output/1그룹_성과분석_보고서.xlsx"
TIER_ORDER = ["우수형", "중간형", "부진형"]


def build_dataset():
    df = load_group1()
    df = add_scores(df)
    df = run_full_classification(df)
    return df


def make_charts(df):
    os.makedirs(CHART_DIR, exist_ok=True)
    paths = {
        "total_score_hist": f"{CHART_DIR}/total_score_hist.png",
        "tier_boxplot": f"{CHART_DIR}/tier_boxplot.png",
        "axis_profile": f"{CHART_DIR}/axis_profile.png",
        "middle_subtype": f"{CHART_DIR}/middle_subtype.png",
        "tier_scatter": f"{CHART_DIR}/tier_scatter.png",
        "tier_count": f"{CHART_DIR}/tier_count.png",
    }
    charts.chart_total_score_hist(df, paths["total_score_hist"])
    charts.chart_tier_boxplot(df, paths["tier_boxplot"])
    charts.chart_axis_profile_by_tier(df, paths["axis_profile"])
    charts.chart_middle_subtype_profile(df, paths["middle_subtype"])
    charts.chart_tier_scatter(df, paths["tier_scatter"])
    charts.chart_tier_count_bar(df, paths["tier_count"])
    return paths


def sheet_cover(wb, df):
    ws = wb.active
    ws.title = "표지"
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABCDEFG", [3, 22, 22, 22, 22, 22, 3]):
        ws.column_dimensions[col].width = w

    set_title(ws, "B2", "GA 1그룹 지사 성과분석 보고서")
    set_subtitle(ws, "B3", "성과지표 기반 지사 유형 분류 및 특징 분석")

    n = len(df)
    n_dept = df["사업단_가상"].nunique()
    n_org = df["조직명_가상"].nunique()
    tier_counts = df["성과등급"].value_counts().reindex(TIER_ORDER)

    write_paragraph(ws, "B5", (
        "본 보고서는 그룹분류가 '1그룹'인 지사를 대상으로, 11개 성과지표를 상대 순위 기반으로 "
        "점수화(총 100점)한 뒤 총점 수준에 따라 우수형/중간형/부진형 3개 등급으로 분류하고, "
        "등급 구분이 모호했던 '중간형'은 3대 성과축(외형성장·수익성·고객유지)의 상대적 강약을 "
        "기준으로 세부 유형까지 추가 분류한 결과입니다."
    ))
    ws.merge_cells("B5:F8")
    ws["B5"].alignment = Alignment(wrap_text=True, vertical="top")

    set_section(ws, "B10", "분석 대상 개요")
    overview = pd.DataFrame({
        "구분": ["분석대상 지사 수(상호명)", "사업단 수", "조직 수", "점수 만점", "성과등급 수", "중간형 세부유형 수"],
        "값": [n, n_dept, n_org, TOTAL_SCORE_MAX, len(tier_counts), df.loc[df["성과등급"] == "중간형", "세부유형"].nunique()],
    })
    write_table(ws, overview, start_row=11, start_col=2, col_widths={"구분": 26, "값": 14})

    set_section(ws, "B19", "성과등급별 지사 수")
    tier_tbl = pd.DataFrame({
        "성과등급": tier_counts.index,
        "지사 수": tier_counts.values,
        "비중(%)": (tier_counts.values / n * 100).round(1),
    })
    write_table(ws, tier_tbl, start_row=20, start_col=2, tier_col_name="성과등급",
                col_widths={"성과등급": 14, "지사 수": 12, "비중(%)": 12})

    set_subtitle(ws, "B25", "※ 원본 데이터의 상호명/사업단/조직명/지표값은 모두 가명·가공 처리된 가상 데이터입니다.")


def sheet_scoring_criteria(wb):
    ws = wb.create_sheet("점수산정기준")
    set_title(ws, "B2", "지표별 점수 산정 기준")
    write_paragraph(ws, "B3", (
        "각 지표는 절대값 구간이 아닌 '상대 순위(백분위)' 기준으로 점수를 매깁니다. "
        "지사를 지표값 순으로 정렬해 순위를 매긴 뒤, 점수구간 수만큼 동일한 인원수로 나누어 "
        "1점(하위)~구간수(상위) 점수를 부여합니다. 이 방식은 특정 지표의 값 분포가 한쪽으로 쏠려 "
        "있어도(예: 극단값이 많은 손해율) 점수대별 지사 수가 고르게 분포하도록 보장합니다. "
        "손해율 계열 지표는 낮을수록 좋으므로 방향을 반대로 적용합니다."
    ))
    ws.merge_cells("B3:H5")
    ws["B3"].alignment = Alignment(wrap_text=True, vertical="top")

    rows = []
    for col, spec in INDICATORS.items():
        rows.append({
            "성과지표": col,
            "점수구간 수(=최대점수)": spec["n_bins"],
            "방향": "높을수록 좋음" if spec["higher_is_better"] else "낮을수록 좋음(역방향)",
        })
    crit_df = pd.DataFrame(rows)
    crit_df.loc[len(crit_df)] = ["총점 합계", TOTAL_SCORE_MAX, "-"]
    write_table(ws, crit_df, start_row=7, start_col=2, col_widths={"성과지표": 22, "점수구간 수(=최대점수)": 20, "방향": 20})

    set_section(ws, "B21", "점수구간별 등빈도(균등분포) 검증")
    write_paragraph(ws, "B22", "점수 1~N구간별 지사 수의 최소/최대 편차를 확인해, 특정 점수에 지사가 몰리지 않는지 검증한 표입니다.")
    ws.merge_cells("B22:H22")
    ws["B22"].alignment = Alignment(wrap_text=True)
    return ws


def sheet_tier_summary(wb, df, chart_paths):
    ws = wb.create_sheet("성과등급 분석")
    set_title(ws, "B2", "성과등급별 분석 (우수형 / 중간형 / 부진형)")
    write_paragraph(ws, "B3", (
        "총점(100점 만점)을 기준으로 KMeans 군집분석을 적용해 지사를 3개 등급으로 분류했습니다. "
        "등급은 총점 수준 차이를 의미하며, 등급 간 3대 성과축(외형성장/수익성/고객유지) 프로파일 "
        "차이를 함께 살펴보면 각 등급의 성격을 더 명확히 이해할 수 있습니다."
    ))
    ws.merge_cells("B3:M5")
    ws["B3"].alignment = Alignment(wrap_text=True, vertical="top")

    stat_cols = ["총점"] + [f"{a}_비율" for a in ["외형성장", "수익성", "고객유지"]]
    tier_stats = df.groupby("성과등급")[stat_cols].mean().reindex(TIER_ORDER).round(1).reset_index()
    tier_stats.columns = ["성과등급", "평균총점"] + [f"{a} 평균비율(%)" for a in ["외형성장", "수익성", "고객유지"]]
    row_after = write_table(ws, tier_stats, start_row=7, start_col=2, tier_col_name="성과등급",
                             col_widths={"성과등급": 12, "평균총점": 12})

    insert_image(ws, chart_paths["tier_count"], "B14", target_width_px=420)
    insert_image(ws, chart_paths["total_score_hist"], "J14", target_width_px=420)
    insert_image(ws, chart_paths["tier_boxplot"], "B34", target_width_px=420)
    insert_image(ws, chart_paths["axis_profile"], "J34", target_width_px=420)
    insert_image(ws, chart_paths["tier_scatter"], "B54", target_width_px=420)

    return ws


def sheet_middle_subtype(wb, df, chart_paths):
    ws = wb.create_sheet("중간형 세부유형")
    set_title(ws, "B2", "중간형 세부유형 분석")
    write_paragraph(ws, "B3", (
        "'중간형'은 총점만으로는 성격이 뚜렷하지 않아 해석이 어렵다는 의견을 반영해, 중간형 지사만 "
        "다시 3대 성과축(외형성장/수익성/고객유지) 프로파일 기준으로 세분화했습니다. 각 세부유형명은 "
        "해당 그룹의 중간형 평균 대비 상대적으로 강한 축과 약한 축을 근거로 자동 부여되었습니다."
    ))
    ws.merge_cells("B3:M5")
    ws["B3"].alignment = Alignment(wrap_text=True, vertical="top")

    mid = df[df["성과등급"] == "중간형"]
    stat_cols = ["총점"] + [f"{a}_비율" for a in ["외형성장", "수익성", "고객유지"]]
    sub_stats = mid.groupby("세부유형")[stat_cols].agg(["mean", "count"])
    sub_stats.columns = ["_".join(c) for c in sub_stats.columns]
    sub_stats = sub_stats.reset_index().sort_values("총점_mean", ascending=False)
    sub_stats = sub_stats.rename(columns={
        "총점_mean": "평균총점", "총점_count": "지사수",
        "외형성장_비율_mean": "외형성장 평균비율(%)", "수익성_비율_mean": "수익성 평균비율(%)",
        "고객유지_비율_mean": "고객유지 평균비율(%)",
    })
    keep = ["세부유형", "지사수", "평균총점", "외형성장 평균비율(%)", "수익성 평균비율(%)", "고객유지 평균비율(%)"]
    sub_stats = sub_stats[keep].round(1)
    write_table(ws, sub_stats, start_row=7, start_col=2, col_widths={"세부유형": 34, "지사수": 10, "평균총점": 12})

    insert_image(ws, chart_paths["middle_subtype"], "B15", target_width_px=620)
    return ws


def sheet_branch_detail(wb, df):
    ws = wb.create_sheet("지사별 상세")
    set_title(ws, "A1", "지사별 점수·등급 상세")
    cols = KEY_COLS + list(INDICATORS.keys()) + SCORE_COLS + ["총점", "성과등급", "세부유형"]
    detail = df[cols].copy()
    detail = detail.sort_values("총점", ascending=False)
    num_fmt = {c: "0.0" for c in INDICATORS}
    write_table(ws, detail, start_row=3, tier_col_name="성과등급", number_formats=num_fmt, freeze=True)
    autosize_columns(ws, detail)
    ws.column_dimensions["A"].width = 12
    return ws


def build_report():
    df = build_dataset()
    chart_paths = make_charts(df)

    wb = Workbook()
    sheet_cover(wb, df)
    sheet_scoring_criteria(wb)
    write_table(wb["점수산정기준"], score_distribution_check(df), start_row=23, start_col=2,
                col_widths={"지표": 22, "점수구간수": 12, "최소인원": 10, "최대인원": 10, "표준편차": 10})
    sheet_tier_summary(wb, df, chart_paths)
    sheet_middle_subtype(wb, df, chart_paths)
    sheet_branch_detail(wb, df)

    os.makedirs("output", exist_ok=True)
    wb.save(OUT_PATH)
    return OUT_PATH, df


if __name__ == "__main__":
    path, df = build_report()
    print("saved:", path, df.shape)
