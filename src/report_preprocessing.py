# -*- coding: utf-8 -*-
"""전처리 EDA 6문항 결과 엑셀 보고서 생성 (전체 1~3그룹 데이터 기준)"""
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment

from src import charts, preprocessing_eda as eda
from src.excel_utils import (BODY_FONT, autosize_columns, insert_image, set_section, set_title,
                              write_paragraph, write_table)

CHART_DIR = "output/charts"
OUT_PATH = "output/전처리_EDA_결과.xlsx"


def sheet_summary(wb, r):
    ws = wb.active
    ws.title = "요약"
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABCDE", [3, 30, 60, 3, 3]):
        ws.column_dimensions[col].width = w

    set_title(ws, "B2", "GA 지사 데이터 전처리 / EDA 결과 요약")
    write_paragraph(ws, "B3", "그룹분류(1~3그룹) 전체 데이터를 대상으로 사업단/조직 단위 groupby 집계를 수행한 결과입니다.")
    ws.merge_cells("B3:C4")
    ws["B3"].alignment = Alignment(wrap_text=True, vertical="top")

    qa = [
        ("1) 사업단별·조직별 상호명 개수", "시트 'Q1' 참고 (총 87개 사업단x조직 조합)"),
        ("2) 사업단별 7개 지표 평균", "시트 'Q2' 참고"),
        ("3) 평균 보장성NCEV 최고/최저 사업단",
         f"최고: {r['top_dept']} / 최저: {r['bottom_dept']} / 차이: {r['gap']:.1f}"),
        ("3-1) 최고 사업단의 조직수/상호명수", f"조직 {r['top_dept_org_count']}개 / 상호명 {r['top_dept_shop_count']}개"),
        ("3-2) 최고 사업단 내 보장성NCEV TOP10", "시트 'Q3' 참고"),
        ("4) 그룹별 사업단 평균 보장성NCEV 분포(hist)", "시트 'Q4' 참고"),
        ("5) 그룹별 사업단 평균 가동5만/20만 분포(box)", "시트 'Q5' 참고"),
        ("6) 손해율(1차→2차) 증가폭이 가장 적은 사업단", f"{r['min_gap_dept']}"),
        ("6-1) 해당 사업단 내 증가폭 최소 TOP10", "시트 'Q6' 참고"),
        ("6-2) 해당 사업단 내 증가폭 최대 TOP10", "시트 'Q6' 참고"),
    ]
    row = 6
    set_section(ws, f"B{row}", "문항별 핵심 결과")
    row += 1
    for q, a in qa:
        ws.cell(row=row, column=2, value=q).font = BODY_FONT
        ws.cell(row=row, column=3, value=a).font = BODY_FONT
        ws.cell(row=row, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=row, column=3).alignment = Alignment(wrap_text=True, vertical="top")
        row += 1


def sheet_q1(wb, r):
    ws = wb.create_sheet("Q1_사업단조직별상호명수")
    set_title(ws, "A1", "Q1. 사업단별·조직별 상호명 개수")
    write_table(ws, r["q1"], start_row=3, freeze=True)
    autosize_columns(ws, r["q1"])


def sheet_q2(wb, r):
    ws = wb.create_sheet("Q2_사업단평균지표")
    set_title(ws, "A1", "Q2. 사업단별 성과지표 평균 (7개 지표)")
    q2 = r["q2"].round(2)
    write_table(ws, q2, start_row=3)
    autosize_columns(ws, q2)


def sheet_q3(wb, r):
    ws = wb.create_sheet("Q3_보장성NCEV비교")
    set_title(ws, "A1", "Q3. 사업단별 평균 보장성NCEV 비교")
    write_paragraph(ws, "A2", (
        f"평균 보장성NCEV가 가장 높은 사업단은 '{r['top_dept']}'이며, 가장 낮은 사업단은 '{r['bottom_dept']}'"
        f"입니다. 두 사업단의 평균 보장성NCEV 차이는 {r['gap']:.1f}입니다. "
        f"'{r['top_dept']}'에는 조직 {r['top_dept_org_count']}개, 상호명 {r['top_dept_shop_count']}개가 속해 있습니다."
    ))
    ws.merge_cells("A2:F3")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")

    q3 = r["q3_table"].round(1)
    next_row = write_table(ws, q3, start_row=5)

    set_section(ws, f"A{next_row + 1}", f"3-2) '{r['top_dept']}' 내 보장성NCEV TOP10 상호명")
    top10 = r["q3_2_top10"].round(1)
    write_table(ws, top10, start_row=next_row + 2)
    autosize_columns(ws, q3)


def sheet_q4(wb, r, chart_path):
    ws = wb.create_sheet("Q4_그룹별사업단NCEV")
    set_title(ws, "A1", "Q4. 그룹별 사업단 평균 보장성NCEV 분포")
    q4 = r["q4"].round(1)
    next_row = write_table(ws, q4, start_row=3)
    autosize_columns(ws, q4)
    insert_image(ws, chart_path, f"F3", target_width_px=760)


def sheet_q5(wb, r, chart_path):
    ws = wb.create_sheet("Q5_그룹별가동지표")
    set_title(ws, "A1", "Q5. 그룹별 사업단 평균 가동5만 / 가동20만 분포")
    q5 = r["q5"].round(2)
    write_table(ws, q5, start_row=3)
    autosize_columns(ws, q5)
    insert_image(ws, chart_path, "F3", target_width_px=680)


def sheet_q6(wb, r, chart_paths):
    ws = wb.create_sheet("Q6_손해율증가폭")
    set_title(ws, "A1", "Q6. 사업단별 장기1차→2차년도 손해율 증가폭")
    write_paragraph(ws, "A2", f"증가폭(2차-1차 평균)이 가장 적은 사업단은 '{r['min_gap_dept']}'입니다.")
    ws.merge_cells("A2:F2")

    q6 = r["q6_table"].round(2)
    next_row = write_table(ws, q6, start_row=4)
    autosize_columns(ws, q6)

    set_section(ws, f"A{next_row + 1}", f"6-1) '{r['min_gap_dept']}' 내 증가폭 최소 TOP10 (손해율 개선)")
    t1 = r["q6_1_top10_min_increase"].round(1)
    row2 = write_table(ws, t1, start_row=next_row + 2)

    set_section(ws, f"A{row2 + 1}", f"6-2) '{r['min_gap_dept']}' 내 증가폭 최대 TOP10 (손해율 악화)")
    t2 = r["q6_2_top10_max_increase"].round(1)
    row3 = write_table(ws, t2, start_row=row2 + 2)

    insert_image(ws, chart_paths["min"], f"I4", target_width_px=480)
    insert_image(ws, chart_paths["max"], f"I26", target_width_px=480)


def build_report():
    os.makedirs(CHART_DIR, exist_ok=True)
    r = eda.run_all()

    ncev_hist_path = f"{CHART_DIR}/eda_ncev_hist.png"
    activity_box_path = f"{CHART_DIR}/eda_activity_box.png"
    gap_min_path = f"{CHART_DIR}/eda_gap_min.png"
    gap_max_path = f"{CHART_DIR}/eda_gap_max.png"

    charts.chart_ncev_hist_by_group(r["q4"], ncev_hist_path)
    charts.chart_activity_box_by_group(r["q5"], activity_box_path)
    charts.chart_loss_ratio_gap_top(r["min_gap_dept"], r["q6_1_top10_min_increase"].set_index("상호명_가상"),
                                     gap_min_path, ascending=True, title_suffix="증가폭 최소")
    charts.chart_loss_ratio_gap_top(r["min_gap_dept"], r["q6_2_top10_max_increase"].set_index("상호명_가상"),
                                     gap_max_path, ascending=False, title_suffix="증가폭 최대")

    wb = Workbook()
    sheet_summary(wb, r)
    sheet_q1(wb, r)
    sheet_q2(wb, r)
    sheet_q3(wb, r)
    sheet_q4(wb, r, ncev_hist_path)
    sheet_q5(wb, r, activity_box_path)
    sheet_q6(wb, r, {"min": gap_min_path, "max": gap_max_path})

    os.makedirs("output", exist_ok=True)
    wb.save(OUT_PATH)
    return OUT_PATH


if __name__ == "__main__":
    path = build_report()
    print("saved:", path)
