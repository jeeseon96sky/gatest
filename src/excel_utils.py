# -*- coding: utf-8 -*-
"""엑셀 서식 공통 유틸(openpyxl)"""
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

NAVY = "1F2A44"
HEADER_FILL = PatternFill("solid", fgColor=NAVY)
HEADER_FONT = Font(color="FFFFFF", bold=True, name="맑은 고딕", size=10)
TITLE_FONT = Font(bold=True, name="맑은 고딕", size=16, color=NAVY)
SUBTITLE_FONT = Font(name="맑은 고딕", size=10, color="666666")
SECTION_FONT = Font(bold=True, name="맑은 고딕", size=12, color=NAVY)
BODY_FONT = Font(name="맑은 고딕", size=10)
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

TIER_FILL = {
    "우수형": PatternFill("solid", fgColor="C6EFCE"),
    "중간형": PatternFill("solid", fgColor="FFEB9C"),
    "부진형": PatternFill("solid", fgColor="FFC7CE"),
}
TIER_FONT_COLOR = {
    "우수형": Font(name="맑은 고딕", size=10, color="006100"),
    "중간형": Font(name="맑은 고딕", size=10, color="9C6500"),
    "부진형": Font(name="맑은 고딕", size=10, color="9C0006"),
}


def set_title(ws: Worksheet, cell: str, text: str):
    ws[cell] = text
    ws[cell].font = TITLE_FONT


def set_subtitle(ws: Worksheet, cell: str, text: str):
    ws[cell] = text
    ws[cell].font = SUBTITLE_FONT


def set_section(ws: Worksheet, cell: str, text: str):
    ws[cell] = text
    ws[cell].font = SECTION_FONT


def write_paragraph(ws: Worksheet, cell: str, text: str, width_chars: int = 110):
    ws[cell] = text
    ws[cell].font = BODY_FONT
    ws[cell].alignment = Alignment(wrap_text=True, vertical="top")


def write_table(ws: Worksheet, df, start_row: int, start_col: int = 1, tier_col_name: str = None,
                 number_formats: dict = None, col_widths: dict = None, freeze: bool = False):
    """DataFrame을 헤더+데이터로 기록. tier_col_name이 있으면 해당 컬럼 값(우수형/중간형/부진형)에 따라
    행 전체를 색칠. number_formats: {col_name: '0.0'} 형태."""
    number_formats = number_formats or {}
    n_rows, n_cols = df.shape
    cols = list(df.columns)

    for j, col in enumerate(cols):
        c = ws.cell(row=start_row, column=start_col + j, value=col)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER

    tier_idx = cols.index(tier_col_name) if tier_col_name and tier_col_name in cols else None

    for i in range(n_rows):
        row_tier = df.iloc[i, tier_idx] if tier_idx is not None else None
        for j, col in enumerate(cols):
            val = df.iloc[i, j]
            c = ws.cell(row=start_row + 1 + i, column=start_col + j, value=val)
            c.border = BORDER
            c.font = BODY_FONT
            if col in number_formats:
                c.number_format = number_formats[col]
            if row_tier in TIER_FILL:
                c.fill = TIER_FILL[row_tier]
                c.font = TIER_FONT_COLOR[row_tier]

    if col_widths:
        for j, col in enumerate(cols):
            letter = get_column_letter(start_col + j)
            ws.column_dimensions[letter].width = col_widths.get(col, 14)

    if freeze:
        ws.freeze_panes = ws.cell(row=start_row + 1, column=start_col).coordinate

    return start_row + n_rows + 1  # 다음에 쓸 수 있는 행 번호


def autosize_columns(ws: Worksheet, df, start_col: int = 1, min_width: int = 8, max_width: int = 40):
    for j, col in enumerate(df.columns):
        letter = get_column_letter(start_col + j)
        longest = max([len(str(col))] + [len(str(v)) for v in df[col].astype(str).values[:200]])
        ws.column_dimensions[letter].width = max(min_width, min(max_width, longest + 2))


def insert_image(ws: Worksheet, img_path: str, anchor: str, target_width_px: int = 420):
    """이미지를 target_width_px 폭에 맞춰 종횡비를 유지한 채 축소 삽입한다.
    scale 대신 절대 픽셀 폭을 쓰는 이유: 원본 차트마다 figsize/dpi가 달라
    동일한 scale 값으로는 열 폭 기준 배치가 맞지 않아 나란히 놓은 이미지가
    서로 겹치는 문제가 있었음."""
    from openpyxl.drawing.image import Image as XLImage
    img = XLImage(img_path)
    ratio = target_width_px / img.width
    img.width = target_width_px
    img.height = img.height * ratio
    ws.add_image(img, anchor)
    return img.width, img.height
