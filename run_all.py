# -*- coding: utf-8 -*-
"""전체 파이프라인 실행: 메인 성과분석 보고서 + 전처리 EDA 보고서를 output/에 생성"""
from src.report_main import build_report as build_main_report
from src.report_preprocessing import build_report as build_preprocessing_report

if __name__ == "__main__":
    main_path, df = build_main_report()
    print("메인 보고서 저장:", main_path, df.shape)

    eda_path = build_preprocessing_report()
    print("전처리 EDA 보고서 저장:", eda_path)
