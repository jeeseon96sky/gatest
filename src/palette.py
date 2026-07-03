# -*- coding: utf-8 -*-
"""dataviz 스킬의 검증된 라이트모드 팔레트(카테고리/시퀀셜/상태)"""

CATEGORICAL = {
    "blue": "#2a78d6",
    "aqua": "#1baf7a",
    "yellow": "#eda100",
    "green": "#008300",
    "violet": "#4a3aa7",
    "red": "#e34948",
    "magenta": "#e87ba4",
    "orange": "#eb6834",
}

STATUS = {
    "good": "#0ca30c",
    "warning": "#fab219",
    "serious": "#ec835a",
    "critical": "#d03b3b",
}

SEQUENTIAL_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

INK_PRIMARY = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"
SURFACE = "#fcfcfb"

TIER_COLOR = {"우수형": STATUS["good"], "중간형": STATUS["warning"], "부진형": STATUS["critical"]}
GROUP_COLOR = {"1그룹": CATEGORICAL["blue"], "2그룹": CATEGORICAL["aqua"], "3그룹": CATEGORICAL["orange"]}
SUBTYPE_PALETTE = [CATEGORICAL["blue"], CATEGORICAL["yellow"], CATEGORICAL["violet"], CATEGORICAL["orange"],
                   CATEGORICAL["aqua"], CATEGORICAL["magenta"]]
AXIS_COLOR = {"외형성장": CATEGORICAL["blue"], "수익성": CATEGORICAL["aqua"], "고객유지": CATEGORICAL["violet"]}
