# -*- coding: utf-8 -*-
"""공통 설정: 컬럼 정의, 점수 구간/배점, 지표 방향, 3대 성과축 정의"""

KEY_COLS = ["상호명_가상", "사업단_가상", "조직명_가상"]
GROUP_COL = "그룹분류"
TARGET_GROUP = "1그룹"

# 지표명: (구간 수 = 최대 점수, 방향)  방향 True=높을수록 좋음 / False=낮을수록 좋음(손해율)
INDICATORS = {
    "보장성NCEV_가상":     {"n_bins": 20, "higher_is_better": True},
    "가동5만_가상":        {"n_bins": 5,  "higher_is_better": True},
    "가동20만_가상":       {"n_bins": 5,  "higher_is_better": True},
    "실수금률_가상":       {"n_bins": 5,  "higher_is_better": True},
    "장기위험손해율_가상":  {"n_bins": 10, "higher_is_better": False},
    "장기1차년도손해율_가상": {"n_bins": 10, "higher_is_better": False},
    "장기2차년도손해율_가상": {"n_bins": 10, "higher_is_better": False},
    "유지율_4_가상":       {"n_bins": 10, "higher_is_better": True},
    "유지율_7_가상":       {"n_bins": 9,  "higher_is_better": True},
    "유지율_13_가상":      {"n_bins": 8,  "higher_is_better": True},
    "유지율_25_37_가상":   {"n_bins": 8,  "higher_is_better": True},
}

SCORE_COLS = [f"{c}_점수" for c in INDICATORS]
TOTAL_SCORE_MAX = sum(v["n_bins"] for v in INDICATORS.values())  # 100

# 3대 성과축 = 점수 컬럼 묶음 (보고서 해석/세분화에 사용)
AXES = {
    "외형성장": ["보장성NCEV_가상_점수", "가동5만_가상_점수", "가동20만_가상_점수"],
    "수익성":   ["실수금률_가상_점수", "장기위험손해율_가상_점수", "장기1차년도손해율_가상_점수", "장기2차년도손해율_가상_점수"],
    "고객유지": ["유지율_4_가상_점수", "유지율_7_가상_점수", "유지율_13_가상_점수", "유지율_25_37_가상_점수"],
}
AXIS_MAX = {axis: sum(INDICATORS[c.replace("_점수", "")]["n_bins"] for c in cols) for axis, cols in AXES.items()}
