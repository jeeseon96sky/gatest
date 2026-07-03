# -*- coding: utf-8 -*-
"""데이터 적재 유틸"""
import pandas as pd

from src.config import GROUP_COL, TARGET_GROUP

RAW_PATH_CANDIDATES = ["data/branch_data.csv", "data/branch_data_raw.csv"]


def load_raw(path: str = "data/branch_data.csv") -> pd.DataFrame:
    try:
        return pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="cp949")


def load_group1(path: str = "data/branch_data.csv") -> pd.DataFrame:
    df = load_raw(path)
    df1 = df[df[GROUP_COL] == TARGET_GROUP].reset_index(drop=True)
    return df1
