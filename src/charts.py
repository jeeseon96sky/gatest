# -*- coding: utf-8 -*-
"""보고서용 matplotlib 차트 생성 (엑셀에 이미지로 삽입)"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import AXES
from src.palette import (AXIS_COLOR, BASELINE, GRIDLINE, GROUP_COLOR, INK_MUTED, INK_PRIMARY,
                          INK_SECONDARY, SEQUENTIAL_BLUE, SUBTYPE_PALETTE, SURFACE, TIER_COLOR)

FONT_PATH = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
FONT_PATH_BOLD = "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
if os.path.exists(FONT_PATH):
    fm.fontManager.addfont(FONT_PATH)
    fm.fontManager.addfont(FONT_PATH_BOLD)
    plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = SURFACE
plt.rcParams["axes.facecolor"] = SURFACE
plt.rcParams["axes.edgecolor"] = BASELINE
plt.rcParams["axes.labelcolor"] = INK_SECONDARY
plt.rcParams["text.color"] = INK_PRIMARY
plt.rcParams["xtick.color"] = INK_MUTED
plt.rcParams["ytick.color"] = INK_MUTED
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.color"] = GRIDLINE
plt.rcParams["grid.linewidth"] = 0.6
plt.rcParams["savefig.facecolor"] = SURFACE

TIER_ORDER = ["우수형", "중간형", "부진형"]


def _clean_axes(ax):
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(BASELINE)
    ax.spines["bottom"].set_color(BASELINE)
    ax.grid(axis="y", zorder=0)
    ax.set_axisbelow(True)


def chart_total_score_hist(df: pd.DataFrame, out_path: str):
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax.hist(df["총점"], bins=20, color=SEQUENTIAL_BLUE[3], edgecolor=SURFACE, linewidth=0.8, zorder=3)
    means = df.groupby("성과등급")["총점"].mean()
    for tier in TIER_ORDER:
        if tier in means.index:
            ax.axvline(means[tier], color=TIER_COLOR[tier], linewidth=1.6, linestyle="--", zorder=4)
            ax.text(means[tier], ax.get_ylim()[1] * 0.96, f" {tier} 평균 {means[tier]:.1f}",
                    color=TIER_COLOR[tier], fontsize=9, va="top")
    ax.set_title("1그룹 지사 총점 분포 (100점 만점)", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.set_xlabel("총점")
    ax.set_ylabel("지사 수")
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def chart_tier_boxplot(df: pd.DataFrame, out_path: str):
    fig, ax = plt.subplots(figsize=(6.5, 4.5), dpi=150)
    data = [df.loc[df["성과등급"] == t, "총점"].values for t in TIER_ORDER]
    bp = ax.boxplot(data, tick_labels=TIER_ORDER, patch_artist=True, widths=0.5,
                     medianprops=dict(color=INK_PRIMARY, linewidth=1.5),
                     whiskerprops=dict(color=INK_MUTED), capprops=dict(color=INK_MUTED),
                     flierprops=dict(markerfacecolor=INK_MUTED, markeredgecolor="none", markersize=4, alpha=0.6))
    for patch, tier in zip(bp["boxes"], TIER_ORDER):
        patch.set_facecolor(TIER_COLOR[tier])
        patch.set_alpha(0.85)
        patch.set_edgecolor(SURFACE)
    ax.set_title("성과등급별 총점 분포", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.set_ylabel("총점")
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def chart_axis_profile_by_tier(df: pd.DataFrame, out_path: str):
    axes_names = list(AXES.keys())
    means = df.groupby("성과등급")[[f"{a}_비율" for a in axes_names]].mean().reindex(TIER_ORDER)

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    x = np.arange(len(axes_names))
    width = 0.25
    for i, tier in enumerate(TIER_ORDER):
        vals = means.loc[tier].values
        bars = ax.bar(x + (i - 1) * width, vals, width, label=tier, color=TIER_COLOR[tier], zorder=3)
        ax.bar_label(bars, fmt="%.0f", padding=2, fontsize=8, color=INK_SECONDARY)
    ax.set_xticks(x)
    ax.set_xticklabels(axes_names)
    ax.set_ylabel("축 점수 비율(%)")
    ax.set_title("성과등급별 3대 성과축 평균 비교", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def chart_middle_subtype_profile(df: pd.DataFrame, out_path: str):
    axes_names = list(AXES.keys())
    mid = df[df["성과등급"] == "중간형"]
    subtypes = sorted(mid["세부유형"].unique())
    means = mid.groupby("세부유형")[[f"{a}_비율" for a in axes_names]].mean().loc[subtypes]

    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    x = np.arange(len(axes_names))
    n = len(subtypes)
    width = 0.8 / n
    for i, sub in enumerate(subtypes):
        vals = means.loc[sub].values
        color = SUBTYPE_PALETTE[i % len(SUBTYPE_PALETTE)]
        offset = (i - (n - 1) / 2) * width
        bars = ax.bar(x + offset, vals, width, label=sub, color=color, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(axes_names)
    ax.set_ylabel("축 점수 비율(%)")
    ax.set_title("중간형 세부유형별 3대 성과축 프로파일", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def chart_tier_scatter(df: pd.DataFrame, out_path: str):
    fig, ax = plt.subplots(figsize=(6.5, 5.5), dpi=150)
    for tier in TIER_ORDER:
        sub = df[df["성과등급"] == tier]
        ax.scatter(sub["외형성장_비율"], sub["고객유지_비율"], s=22, alpha=0.75,
                   color=TIER_COLOR[tier], label=tier, edgecolor=SURFACE, linewidth=0.4, zorder=3)
    ax.set_xlabel("외형성장 축 점수 비율(%)")
    ax.set_ylabel("고객유지 축 점수 비율(%)")
    ax.set_title("외형성장 x 고객유지 분포(색=성과등급)", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.legend(frameon=False, loc="upper left")
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def chart_tier_count_bar(df: pd.DataFrame, out_path: str):
    counts = df["성과등급"].value_counts().reindex(TIER_ORDER)
    fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
    bars = ax.bar(counts.index, counts.values, color=[TIER_COLOR[t] for t in counts.index], width=0.55, zorder=3)
    ax.bar_label(bars, fmt="%d개", padding=3, fontsize=10, color=INK_PRIMARY)
    ax.set_title("성과등급별 지사 수", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    ax.set_ylabel("지사 수")
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


# ---------------- 전처리 EDA 전용 차트 ----------------

def chart_ncev_hist_by_group(dept_means: pd.DataFrame, out_path: str):
    """dept_means: index=사업단, columns=['그룹분류','보장성NCEV_가상'] (사업단별 평균)"""
    groups = ["1그룹", "2그룹", "3그룹"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), dpi=150, sharey=True)
    for ax, g in zip(axes, groups):
        vals = dept_means.loc[dept_means["그룹분류"] == g, "보장성NCEV_가상"]
        ax.hist(vals, bins=10, color=GROUP_COLOR[g], edgecolor=SURFACE, linewidth=0.8, zorder=3)
        ax.set_title(g, fontsize=11, color=INK_PRIMARY, loc="left", weight="bold")
        ax.set_xlabel("사업단 평균 보장성NCEV")
        _clean_axes(ax)
    axes[0].set_ylabel("사업단 수")
    fig.suptitle("그룹별 사업단 평균 보장성NCEV 분포", fontsize=13, color=INK_PRIMARY, weight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path)
    plt.close(fig)


def chart_activity_box_by_group(dept_means: pd.DataFrame, out_path: str):
    groups = ["1그룹", "2그룹", "3그룹"]
    metrics = ["가동5만_가상", "가동20만_가상"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), dpi=150)
    for ax, metric in zip(axes, metrics):
        data = [dept_means.loc[dept_means["그룹분류"] == g, metric].values for g in groups]
        bp = ax.boxplot(data, tick_labels=groups, patch_artist=True, widths=0.5,
                         medianprops=dict(color=INK_PRIMARY, linewidth=1.5),
                         whiskerprops=dict(color=INK_MUTED), capprops=dict(color=INK_MUTED),
                         flierprops=dict(markerfacecolor=INK_MUTED, markeredgecolor="none", markersize=4, alpha=0.6))
        for patch, g in zip(bp["boxes"], groups):
            patch.set_facecolor(GROUP_COLOR[g])
            patch.set_alpha(0.85)
            patch.set_edgecolor(SURFACE)
        ax.set_title(f"사업단 평균 {metric}", fontsize=11, color=INK_PRIMARY, loc="left", weight="bold")
        _clean_axes(ax)
    fig.suptitle("그룹별 사업단 평균 가동5만/가동20만 분포", fontsize=13, color=INK_PRIMARY, weight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_path)
    plt.close(fig)


def chart_loss_ratio_gap_top(dept_name: str, sub: pd.DataFrame, out_path: str, ascending: bool, title_suffix: str):
    """sub: index=상호명, columns=['장기1차년도손해율_가상','장기2차년도손해율_가상','증가폭'] top10"""
    sub = sub.sort_values("증가폭", ascending=ascending).head(10)
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    y = np.arange(len(sub))
    ax.barh(y, sub["증가폭"], color=SEQUENTIAL_BLUE[3], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(sub.index, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("손해율 증가폭(2차-1차, %p)")
    ax.set_title(f"{dept_name} - {title_suffix} TOP10", fontsize=12, color=INK_PRIMARY, loc="left", weight="bold")
    _clean_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
