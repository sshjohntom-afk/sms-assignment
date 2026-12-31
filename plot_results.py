"""PPT용 그래프 (Claude 작성): results의 csv를 읽어 figures에 저장한다."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.ticker import MultipleLocator

FIGURES = Path("figures")
DATA = "jobs_10_seed20.csv"
BEFORE, AFTER = "#5c5b84", "#e5482a"
INK, MUTED, GRID = "#1f1f29", "#5f5f6b", "#dcdce3"
WHITE_BOX = {"facecolor": "white", "edgecolor": "none", "pad": 2}
FONTS = ["Pretendard", "Apple SD Gothic Neo", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"]


def set_style():
    names = {font.name for font in font_manager.fontManager.ttflist}
    plt.rcParams.update({
        "font.family": [next((name for name in FONTS if name in names), "sans-serif")],
        "axes.unicode_minus": False,
        "font.size": 18,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.titlesize": 22,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 18,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "savefig.dpi": 120,
        "legend.frameon": False,
        "legend.fontsize": 20,
        "figure.constrained_layout.h_pad": 0.15,
        "figure.constrained_layout.w_pad": 0.15,
    })


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / name, facecolor="white")
    plt.close(fig)
    print("저장:", FIGURES / name)


def plot_steps():
    steps = [("baseline", "처음"), ("insertion", "+ 끼워\n넣기"),
             ("insertion_seq", "+ 순서\n기준"), ("seq_mut10", "+ 변이\n확률 1.0")]
    metrics = ["Total Flowtime", "Total Tardiness", "Total Weighted Tardiness"]
    runs = pd.read_csv("results/ga_runs.csv")
    runs = runs[(runs["data"] == DATA) & (runs["seed"] < 100)]
    found = runs.groupby(["metric", "condition"])["found_optimal"].sum()

    fig, axes = plt.subplots(1, 3, figsize=(16, 7), sharey=True, layout="constrained")
    for ax, metric in zip(axes, metrics):
        values = [found[metric, condition] for condition, _ in steps]
        colors = [BEFORE] * (len(steps) - 1) + [AFTER]
        ax.bar(range(len(steps)), values, width=0.5, color=colors)
        for x, value in enumerate(values):
            ax.text(x, value + 1.5, f"{value}", ha="center", va="bottom", fontsize=20, fontweight="bold",
                    bbox=WHITE_BOX)
        ax.set_title(metric)
        ax.set_xticks(range(len(steps)), [label for _, label in steps])
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("최적을 찾은 횟수 (100번 중)")
    save(fig, "ga_steps.png")


def plot_convergence():
    metrics = ["Total Tardiness", "Total Weighted Tardiness"]
    logs = pd.read_csv("results/ga_logs.csv")
    logs = logs[(logs["data"] == DATA) & (logs["seed"] < 100)]
    mean = logs.groupby(["metric", "condition", "generation"])["cost"].mean()
    optimal = pd.read_csv("results/enumeration.csv")
    optimal = optimal[optimal["data"] == DATA].set_index("metric")["best_value"]

    fig, axes = plt.subplots(1, 2, figsize=(16, 7), layout="constrained")
    for ax, metric in zip(axes, metrics):
        for condition, label, color in [("baseline", "처음 GA", BEFORE), ("seq_mut10", "최종 GA", AFTER)]:
            line = mean[metric, condition]
            ax.plot(line.index, line.values, color=color, linewidth=3, label=label)
        best = optimal[metric]
        ax.axhline(best, color=MUTED, linewidth=1.8, linestyle=(0, (6, 4)), zorder=1)
        ax.annotate(f"최적값 {best:.0f}", (100, best), xytext=(0, -8), textcoords="offset points",
                    ha="right", va="top", bbox=WHITE_BOX)
        top = mean[metric].max()
        ax.set_ylim(best - (top - best) * 0.14, top + (top - best) * 0.05)
        ax.set_title(metric)
        ax.set_xlabel("세대")
        ax.set_xlim(0, 100)
        ax.yaxis.set_major_locator(MultipleLocator(5 if best < 200 else 10))
    axes[0].set_ylabel("1등 값의 평균 (seed 100개)")
    axes[1].legend()
    save(fig, "ga_convergence.png")


def plot_difficulty():
    metrics = ["Total Tardiness", "Total Weighted Tardiness"]
    df = pd.read_csv("results/difficulty.csv")
    df["percent"] = df["found"] / df["runs"] * 100
    mean = df.groupby(["metric", "condition", "slack"])["percent"].mean()

    fig, axes = plt.subplots(1, 2, figsize=(16, 7), sharey=True, layout="constrained")
    for ax, metric in zip(axes, metrics):
        for condition, label, color in [("baseline", "처음 GA", BEFORE), ("final", "최종 GA", AFTER)]:
            line = mean[metric, condition]
            ax.plot(line.index, line.values, color=color, linewidth=3, marker="o", markersize=12,
                    markeredgecolor="white", markeredgewidth=2, label=label, clip_on=False)
            ax.annotate(f"{line.min():.0f}%", (line.idxmin(), line.min()), xytext=(0, -16),
                        textcoords="offset points", ha="center", va="top", fontsize=20, fontweight="bold",
                        bbox=WHITE_BOX)
        ax.set_title(metric)
        ax.set_xlabel("여유시간 범위 (0이면 여유 없음)")
        ax.set_xticks(line.index)
        ax.set_ylim(0, 105)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("최적을 찾은 비율 (%)")
    axes[1].legend(loc="lower right")
    save(fig, "difficulty.png")


def main():
    set_style()
    plot_steps()
    plot_convergence()
    plot_difficulty()


if __name__ == "__main__":
    main()
